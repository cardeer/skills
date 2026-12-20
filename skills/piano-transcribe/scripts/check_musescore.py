"""Read a MuseScore 4 piano score and optionally screen its own MIDI/audio render for weak notes."""
import argparse
from collections import Counter
from math import isfinite
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile


def inspect_score(path):
    if path.suffix.lower() == ".mscx":
        root = ET.parse(path).getroot()
    else:
        with zipfile.ZipFile(path) as archive:
            main = [n for n in archive.namelist() if "/" not in n and n.lower().endswith(".mscx")]
            if len(main) != 1:
                raise ValueError("Expected one root .mscx in the score archive")
            root = ET.fromstring(archive.read(main[0]))
    score = root.find("Score")
    if score is None:
        raise ValueError("Cannot locate the MuseScore score")
    notes = score.findall("./Staff/Measure/voice/Chord/Note")
    if not notes:
        raise ValueError("No piano notes found")
    print(f"{len(notes)} written notes, {len(score.findall('.//Slur'))} slurs, "
          f"{len(score.findall('.//Tie'))} ties, {len(score.findall('.//Pedal'))} pedal spans")
    modes = Counter()
    for note in notes:
        value = note.findtext("velocity")
        if value is None:
            continue
        if note.findtext("veloType") == "offset":
            modes["offset"] += 1
        elif not 1 <= int(value) <= 127:
            modes["out of range"] += 1
        else:
            modes["explicit"] += 1
    print("Note velocity overrides", dict(modes))
    if modes["offset"]:
        print("Review relative offsets in a rendered A/B test, especially small positive values.")
    if modes["out of range"]:
        print("Review explicit velocities outside 1..127.")


def melody_onsets(path, track):
    import mido
    midi = mido.MidiFile(path)
    if midi.type == 2 or midi.ticks_per_beat <= 0:
        raise ValueError("Use a synchronized MIDI export with ticks per beat")
    event_tracks = [t for t in midi.tracks if any(m.type == "note_on" and m.velocity for m in t)]
    if not 1 <= track <= len(event_tracks):
        raise ValueError(f"Select a note track from 1 to {len(event_tracks)}")
    # Preserve the conductor tempo map, including tempo changes in other tracks.
    events = []
    for tr in midi.tracks:
        tick = 0
        for msg in tr:
            tick += msg.time
            if msg.type == "set_tempo":
                events.append((tick, 0, msg.tempo))
            elif tr is event_tracks[track - 1] and msg.type == "note_on" and msg.velocity:
                events.append((tick, 1, msg.note))
    last, tempo, seconds = 0, 500000, 0.0
    attacks = {}
    for tick, kind, value in sorted(events, key=lambda e: e[:2]):
        seconds += mido.tick2second(tick - last, midi.ticks_per_beat, tempo)
        last = tick
        if kind:
            attacks[seconds] = max(attacks.get(seconds, -1), value)
        else:
            tempo = value
    return list(attacks.items())


def screen_audio(midi, audio, track, offset, show_all=False):
    import numpy as np
    import soundfile as sf
    attacks = melody_onsets(midi, track)
    x, sr = sf.read(audio, dtype="float32", always_2d=True)
    if not len(x) or not np.all(np.isfinite(x)):
        raise ValueError("Empty or invalid recording")
    peak = float(np.abs(x).max())
    if peak == 0:
        raise ValueError("Silent recording")
    # Use the stronger channel at each frequency to avoid phase cancellation.
    levels, skipped = [], []
    for i, (t, note) in enumerate(attacks):
        nxt = attacks[i + 1][0] if i + 1 < len(attacks) else t + .16
        width = min(.115, .80 * (nxt - t))
        start = round((t + offset + min(.02, width / 6)) * sr)
        n = round(width * sr)
        if width < .035 or start < 0 or start + n > len(x):
            skipped.append(t)
            continue
        freq = 440 * 2 ** ((note - 69) / 12)
        fft_size = 1 << (2 * n - 1).bit_length()
        mag = abs(np.fft.rfft(x[start:start+n] * np.hanning(n)[:, None], fft_size, axis=0))
        bins = [round(freq * h * fft_size / sr) for h in (1, 2, 3) if freq * h < sr / 2]
        if not bins:
            skipped.append(t)
            continue
        level = float(20 * np.log10(max(1e-10, mag[bins].max() / n)))
        levels.append((level, t + offset, note))
    if not levels:
        raise ValueError("No usable windows. Check render alignment, duration and track")
    median = float(np.median([v for v, _, _ in levels]))
    # Triage only. Soft passages, fast rolls and shared partials can mislead this test.
    weak = sorted(item for item in levels if item[0] < median - 24)
    print(f"Screened {len(levels)}/{len(attacks)} top-note onsets. "
          f"Review {len(weak)} more than 24 dB below the median.")
    if skipped:
        times = skipped if show_all else skipped[:4]
        print(f"Skipped {len(skipped)} short or out-of-bounds windows. MIDI times (s)",
              [round(t, 3) for t in times])
    if not show_all and (len(weak) > 12 or len(skipped) > 4):
        print("Showing a sample. Use --all for every flagged and skipped time.")
    for v, t, note in (weak if show_all else weak[:12]):
        print(f"  {t:.3f}s  MIDI {note}  {v-median:.1f} dB relative to median")
    print("Check the pickup, releases and flagged passages by ear. Pedal or chord tones can mask a loss.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("score", type=Path)
    cli.add_argument("--midi", type=Path, help="MIDI exported from this saved MuseScore file")
    cli.add_argument("--audio", type=Path, help="Untrimmed render from the same file")
    cli.add_argument("--track", type=int, default=1, help="1-based note-bearing track, default RH first")
    cli.add_argument("--offset", type=float, default=0, help="Seconds to add to MIDI times to align audio")
    cli.add_argument("--all", action="store_true", help="List every weak and skipped onset")
    args = cli.parse_args()
    if not isfinite(args.offset):
        cli.error("Use a finite number of seconds for --offset")
    if bool(args.midi) != bool(args.audio):
        cli.error("Supply both --midi and --audio for the optional listening screen")
    try:
        inspect_score(args.score)
        if args.audio:
            screen_audio(args.midi, args.audio, args.track, args.offset, args.all)
    except (ET.ParseError, zipfile.BadZipFile, OSError, ValueError, ImportError, RuntimeError, EOFError) as exc:
        cli.error(str(exc))
