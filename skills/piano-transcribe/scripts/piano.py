"""Inspect two-hand MIDI and optionally build a DirectWave FLP from a verified template."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from, Struct
import mido

DIGEST = "9a1f0bb341337ed4003fc3f4d088c5d7368f00cfe087a57aef264b8854b6f9d0"
NOTE = Struct("<IHHIHH8B")
PPQ = 96


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_midi(path):
    song = mido.MidiFile(path)
    require(song.type == 1 and song.ticks_per_beat > 0, "Use type 1 MIDI with separate hands")
    hands, meters, tempos, marks, other = [], {}, set(), {}, set()
    end = 0
    for track in song.tracks:
        now, opened, notes = 0, {}, []
        for msg in track:
            now += msg.time
            t = round(now * PPQ / song.ticks_per_beat)
            end = max(t, end)
            if msg.type == "set_tempo":
                tempos.add(msg.tempo)
            elif msg.type == "time_signature":
                meters[t] = (msg.numerator, msg.denominator)
            elif msg.type == "marker":
                marks[t] = msg.text
            elif msg.type in ("note_on", "note_off"):
                key = msg.channel, msg.note
                if msg.type == "note_on" and msg.velocity:
                    require(key not in opened, f"Overlapping pitch {msg.note} at {t}")
                    opened[key] = (t, msg.velocity)
                else:
                    require(key in opened, f"Orphan note-off at {t}")
                    start, vel = opened.pop(key)
                    require(start < t, f"Note too short at {start} for 96 PPQ")
                    notes.append((start, msg.note, t - start, len(hands), vel))
            elif not msg.is_meta and msg.type != "program_change":
                other.add(msg.type)
        require(not opened, "Unclosed notes")
        if notes:
            hands.append(sorted(notes))
    require(len(hands) == 2, "Expected two note tracks in RH, LH order")
    events = sorted(hands[0] + hands[1])
    require(all(21 <= e[1] <= 108 for e in events), "Pitch outside the 88-key range")
    if other:
        print("Review extra MIDI messages, excluded from note checks:", sorted(other))
    return events, end, tempos, meters, marks, other


def repeated_lh_chords(events):
    """Yield tick, repeated pitch and chord for close LH single-to-chord attacks."""
    attacks = defaultdict(list)
    for start, key, duration, hand, _ in events:
        if hand == 1:
            attacks[start].append((key, start + duration))
    previous = None
    for tick, group in sorted(attacks.items()):
        if len(group) == 1:
            previous = group[0]
            continue
        if previous is not None:
            key, release = previous
            # Allow a short articulation gap. A held tone has no new attack.
            chord = tuple(sorted(pitch for pitch, _ in group))
            if key in chord and 0 <= tick - release <= PPQ // 8:
                yield tick, key, chord
        previous = None


def audit(events, *, show_all=False):
    changes = defaultdict(list)
    for t, key, dur, hand, _ in events:
        changes[t].append((1, hand, key))
        changes[t + dur].append((0, hand, key))
    active = [set(), set()]
    spans, jumps, last, warnings = [0, 0], [0, 0], [None, None], []
    for t, changes_at_t in sorted(changes.items()):
        attacks = [[], []]
        for on, hand, key in sorted(changes_at_t):
            if on:
                require(key not in active[hand], f"Overlapping key {key} at {t}")
                active[hand].add(key)
                attacks[hand].append(key)
            else:
                active[hand].remove(key)
        for hand, keys in enumerate(active):
            if not keys:
                continue
            width = max(keys) - min(keys)
            spans[hand] = max(spans[hand], width)
            if width > 12:
                warnings.append((t, "span", hand, width))
            if attacks[hand]:
                top = max(attacks[hand])
                if last[hand] is not None:
                    step = abs(top - last[hand])
                    jumps[hand] = max(jumps[hand], step)
                    if step > 12:
                        warnings.append((t, "jump", hand, step))
                last[hand] = top
        if all(active) and min(active[0]) <= max(active[1]):
            warnings.append((t, "hands overlap"))
    print(f"{len(events)} attacks, RH/LH max spans {spans}, top-note leaps {jumps}")
    repeats = list(repeated_lh_chords(events))
    if show_all and not repeats:
        print("No close LH single-to-chord repetitions detected.")
    for label, items in (("Span, jump or overlap", warnings),
                         ("LH single repeated in chord (tick, key, chord)", repeats)):
        if items:
            sample = items if show_all else items[:12]
            print(f"{label} at {PPQ} PPQ, showing {len(sample)} of {len(items)}", sample)


def word(n):
    return pack("<H", n)


def uint(n):
    return pack("<I", n)


def label(text):
    return (text + "\0").encode("utf-16-le")


def decode(raw):
    require(raw[:4] == b"FLhd" and raw[14:18] == b"FLdt", "Invalid FLP header")
    require(unpack_from("<I", raw, 18)[0] == len(raw) - 22, "FLP length mismatch")
    pos, events = 22, []
    while pos < len(raw):
        tag = raw[pos]
        pos += 1
        length = 1 << (tag // 64)
        if tag >= 192:
            length = shift = 0
            while True:
                part = raw[pos]
                pos += 1
                length |= (part & 127) << shift
                if part < 128:
                    break
                shift += 7
        events.append((tag, raw[pos:pos + length]))
        pos += length
    require(pos == len(raw), "Truncated event")
    return events


def encode(tag, data):
    header = bytearray([tag])
    size = len(data)
    if tag >= 192:
        while size >= 128:
            header.append(128 | (size & 127))
            size >>= 7
        header.append(size)
    else:
        require(size == 1 << (tag // 64), "Bad event size")
    return bytes(header) + data


def build(args, notes, end, tempos, meters, marks, other):
    require(len(tempos) <= 1, "Preserve tempo changes using a different export path")
    require(not other, "FLP helper accepts note-only MIDI. Preserve controllers separately")
    require(args.output.suffix.lower() == ".flp", "Use an .flp output filename")
    bpm = round(mido.tempo2bpm(next(iter(tempos), 500000)) * 1000)
    require(10000 <= bpm <= 522000, "Unsupported BPM")
    require(
        args.template is not None and args.template.is_file(),
        "Supply a compatible --template file or import the MIDI in FL Studio",
    )
    raw = args.template.read_bytes()
    require(sha256(raw).hexdigest() == DIGEST, "Unrecognized template. No output written")
    e = decode(raw)
    # Only this exact template has the event layout below. Keep its grand piano and mixer.
    pad = round(PPQ * args.lead)
    require(pad >= 0, "Lead must be nonnegative")
    meters.setdefault(0, (4, 4))
    if pad:
        pickup = next((t for t in sorted(meters) if t > 0), None)
        if (pickup and pickup + pad == PPQ * 4 and meters[pickup] == (4, 4)
                and meters[0][1] == 4 and meters[0][0] * PPQ == pickup):
            meters.pop(pickup)
            meters[0] = (4, 4)
    require(meters[0] == (4, 4), "Template starts in 4/4. Check pickup and --lead")
    require(all(d == 4 and 1 <= n <= 16 for n, d in meters.values()), "Use quarter-based meters")
    notes = [(t + pad, k, d, h, v) for t, k, d, h, v in notes]
    end += pad
    marks = {t + pad: name for t, name in marks.items() if t + pad < end}
    if pad and marks and min(marks) <= PPQ * 4 and 0 not in marks:
        marks[0] = marks.pop(min(marks))
    marks.setdefault(0, "Piano")
    # A held note must finish in its pattern. Retain markers even where a split is unsafe.
    cuts = [0]
    for t in sorted(marks):
        if t and any(cuts[-1] <= a < t for a, *_ in notes) and not any(a < t < a+d for a, _, d, *_ in notes):
            if any(a >= t for a, *_ in notes):
                cuts.append(t)
    cuts.append(end)
    out = [(i, uint(bpm) if i == 156 else label(args.title or args.midi.stem) if i == 194 else d)
           for i, d in e[:28]]
    labels, playlist = [], bytearray()
    for pid, (lo, hi) in enumerate(zip(cuts, cuts[1:]), 1):
        data = b"".join(NOTE.pack(t-lo, 16384, 0, d, k, 0, 120, 0, 64, h, 64, v, 128, 128)
                        for t, k, d, h, v in notes if lo <= t < hi)
        out.extend([(65, word(pid)), (224, data)])
        labels.extend([(65, word(pid)), (193, label(marks[lo])), e[206], *e[207:210]])
        clip = bytearray(dict(e)[233][:80])
        clip[:12] = pack("<IHHI", lo, 20480, 20480+pid, hi-lo)
        clip[24:36] = pack("<III", 0, hi-lo, 100+pid)
        playlist += clip
    out.extend((i, uint(6400)+uint(11800)+d[8:] if i == 219 else d) for i, d in e[156:204])
    out.extend(labels + e[588:591] + [(233, bytes(playlist))])
    changes = {t + pad: meter for t, meter in meters.items() if t}
    meter = (4, 4)
    for t in sorted(set(marks) | set(changes)):
        meter = changes.get(t, meter)
        out.extend([(148, uint(t | (0x8000000 if t in changes else 0))),
                    (33, bytes([meter[0]])), (34, bytes([meter[1]])),
                    (205, label(marks.get(t, f"{meter[0]}/{meter[1]}")))])
    out.extend((i, d) for i, d in e[656:] if i not in (204, 239) or d == label("Piano"))
    body = b"".join(encode(i, d) for i, d in out)
    result = raw[:18] + uint(len(body)) + body
    parsed = decode(result)
    require(parsed == out, "Event round trip failed")
    clips = dict(parsed)[233]
    starts = {}
    for offset in range(0, len(clips), 80):
        start, base, number, size = unpack_from("<IHHI", clips, offset)
        require(unpack_from("<II", clips, offset+24) == (0, size), "Invalid clip trim")
        starts[number-base] = (start, size)
    restored = []
    for tag, data in parsed:
        if tag == 65:
            pattern = int.from_bytes(data, "little")
        elif tag == 224:
            start, length = starts[pattern]
            for t, _, channel, dur, k, _, _, _, _, hand, _, vel, _, _ in NOTE.iter_unpack(data):
                require(channel == 0 and t + dur <= length, "Clipped note")
                restored.append((start+t, k, dur, hand, vel))
    require(sorted(restored) == notes, "Note readback mismatch")
    with args.output.open("xb") as f:
        f.write(result)
    print(f"Verified {len(starts)} patterns, {bpm/1000:g} BPM. Render in FL Studio to check sound.")


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("midi", type=Path)
    cli.add_argument("--all", action="store_true", help="Show all audit positions at 96 PPQ")
    cli.add_argument("--output", type=Path, help="New .flp path, omit for audit only")
    cli.add_argument("--template", type=Path, help="Compatible DirectWave FLP for --output")
    cli.add_argument("--title")
    cli.add_argument("--lead", type=float, default=0, help="Silent quarter beats before MIDI tick zero")
    args = cli.parse_args()
    try:
        info = read_midi(args.midi)
        audit(info[0], show_all=args.all)
        if args.output:
            build(args, *info)
    except (ValueError, OSError, EOFError) as err:
        cli.error(str(err))

