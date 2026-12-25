"""Inspect a MuseScore 4 score or screen matched piano MIDI/audio for sudden volume losses."""
import argparse
from collections import Counter
from math import isfinite
from pathlib import Path
from statistics import median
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
          f"{len(score.findall('.//Tie'))} ties, {len(score.findall('.//Pedal'))} pedal spans. "
          f"Written glissandi: {len(score.findall('.//Glissando'))}.")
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


def midi_timeline(path, track):
    import mido
    midi = mido.MidiFile(path)
    if midi.type == 2 or midi.ticks_per_beat <= 0:
        raise ValueError("Use a synchronized MIDI export with ticks per beat")
    event_tracks = [i for i, tr in enumerate(midi.tracks)
                    if any(m.type == "note_on" and m.velocity for m in tr)]
    if not 1 <= track <= len(event_tracks):
        raise ValueError(f"Select a note track from 1 to {len(event_tracks)}")
    # Preserve the conductor tempo map, including tempo changes in other tracks.
    events = []
    for index, tr in enumerate(midi.tracks):
        tick = 0
        for msg in tr:
            tick += msg.time
            if msg.type in ("set_tempo", "note_on", "note_off"):
                events.append((tick, index, msg))
    last, tempo, seconds = 0, 500000, 0.0
    attacks, down, holds = {}, {}, []
    for tick, index, msg in sorted(events, key=lambda e: e[0]):
        seconds += mido.tick2second(tick - last, midi.ticks_per_beat, tempo)
        last = tick
        if msg.type == "set_tempo":
            tempo = msg.tempo
            continue
        key = index, msg.channel, msg.note
        if msg.type == "note_on" and msg.velocity:
            down[key] = seconds
            if index == event_tracks[track - 1]:
                attacks[seconds] = max(attacks.get(seconds, -1), msg.note)
        elif key in down:
            holds.append((down.pop(key), seconds))
    return list(attacks.items()), holds


def weak_attacks(levels):
    """Compare spectral peaks with the piece and the immediately surrounding phrase."""
    overall = median(v for v, _, _ in levels)
    for i, (level, t, note) in enumerate(levels):
        before = [v for v, when, _ in levels[max(0, i-3):i] if t - when <= 3]
        after = [v for v, when, _ in levels[i+1:i+4] if when - t <= 3]
        local = median(before + after) if before or after else level
        reasons = []
        if level < overall - 24:
            reasons.append(f"{level-overall:.1f} dB vs track median")
        if level < local - 16:
            reasons.append(f"{level-local:.1f} dB vs nearby attacks")
        # A sustained change can pull down the local median. Check the transition itself.
        elif len(before) >= 2 and level < min(before[-2:]) - 16:
            reasons.append(f"{level-min(before[-2:]):.1f} dB vs previous two attacks (check dynamics)")
        if reasons:
            yield t, note, ", ".join(reasons)


def held_drops(x, sr, holds, offset):
    """Find abrupt mix losses during a key hold, excluding rests and note releases."""
    import numpy as np
    hop = max(1, round(.04 * sr))
    frames = x[:len(x) // hop * hop].reshape(-1, hop, x.shape[1])
    # Average power across channels. Allow one transition frame between two stable sides.
    power = np.einsum("ijk,ijk->i", frames, frames) / (hop * x.shape[1])
    db = 10 * np.log10(np.maximum(power, 1e-8))
    loss = np.minimum(db[:-4], db[1:-3]) - np.maximum(db[3:-1], db[4:])
    last = -5
    for i in np.flatnonzero(loss > 18):
        start, end = i * hop / sr - offset, (i + 5) * hop / sr - offset
        if i - last >= 5 and any(a <= start and end <= b for a, b in holds):
            yield (i + 2.5) * hop / sr, loss[i]
            last = i


def screen_audio(midi, audio, track, offset, show_all=False):
    import numpy as np
    import soundfile as sf
    attacks, holds = midi_timeline(midi, track)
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
    # Triage only. Soft passages, fast rolls and shared partials can mislead this test.
    weak = list(weak_attacks(levels))
    drops = list(held_drops(x, sr, holds, offset))
    print(f"Screened {len(levels)}/{len(attacks)} top-note onsets. "
          f"Weak attacks: {len(weak)}. Sudden mix drops during holds: {len(drops)}.")
    if skipped:
        times = skipped if show_all else skipped[:4]
        print(f"Skipped {len(skipped)} short or out-of-bounds windows. MIDI times (s)",
              [round(t, 3) for t in times])
    if not show_all and (len(weak) > 12 or len(drops) > 12 or len(skipped) > 4):
        print("Showing a sample. Use --all for every flagged and skipped time.")
    for t, note, reason in (weak if show_all else weak[:12]):
        print(f"  {t:.3f}s  MIDI {note}  {reason}")
    for t, loss in (drops if show_all else drops[:12]):
        print(f"  ~{t:.3f}s  mix fell {loss:.1f} dB during a held note")
    print("Check the pickup, releases and flagged passages by ear. Pedal or chord tones can mask a loss.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("score", type=Path, nargs="?", help="Optional MSCZ or MSCX for score checks")
    cli.add_argument("--midi", type=Path, help="MIDI matching the rendered performance")
    cli.add_argument("--audio", type=Path, help="Untrimmed render from the same performance")
    cli.add_argument("--track", type=int, default=1, help="1-based note-bearing track, default RH first")
    cli.add_argument("--offset", type=float, default=0, help="Seconds to add to MIDI times to align audio")
    cli.add_argument("--all", action="store_true", help="List every flag and skipped onset")
    args = cli.parse_args()
    if not isfinite(args.offset):
        cli.error("Use a finite number of seconds for --offset")
    if bool(args.midi) != bool(args.audio):
        cli.error("Supply both --midi and --audio for the optional listening screen")
    if not args.score and not args.midi:
        cli.error("Supply a score or a matching --midi and --audio pair")
    try:
        if args.score:
            inspect_score(args.score)
        if args.audio:
            screen_audio(args.midi, args.audio, args.track, args.offset, args.all)
    except (ET.ParseError, zipfile.BadZipFile, OSError, ValueError, ImportError, RuntimeError, EOFError) as exc:
        cli.error(str(exc))
