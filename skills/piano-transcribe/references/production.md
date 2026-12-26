# Piano production

Use paths relative to the active song folder for outputs. Resolve skill scripts relative to SKILL.md. Confirm the installed tools and file locations first. Avoid modifying earlier songs when arranging a new track.

## Source and shared timeline

- Listen to an accessible recording with FFmpeg excerpts. For local slow listening, use `ffmpeg -ss 00:00:01 -t 8 -i input.wav -af atempo=0.7 -map_metadata -1 -map_chapters -1 loop.wav`. Compare with normal speed. Analyze split vocals, bass and other stems only if the mix masks the melody. Stem artifacts and reverb tails are not reliable attacks.
- Store bar, offset, written duration, pitch, hand, tie and harmony separately from performance onset, gate and velocity. Calculate bar offsets by summing actual measure lengths. A pickup and an isolated short bar must not shift later section starts. Keep track of source time, score time and FL lead-in separately.
- Export type 1 MIDI with tempo, meter and section markers, then right and left note tracks in that order. Use one note-on for a tied chain. Keep the top line clear even when the quieter inner notes fall on stronger beats. Listen for harsh velocities, muddy low thirds, clipped releases and octave jumps masquerading as new melody.
- Start with a fresh song workspace. No previous project, PDF collection or template is needed to arrange, engrave or audit MIDI. Resolve the absolute path of each helper from the active skill folder. The examples below use that folder as the working directory and absolute song file paths supplied by the caller. Use a local piano render when available. If an application is unavailable, finish the supported files and report any missing or unverified formats.

### Optional glissando

- Mark the hand, start, landing and time available. Check that the hand is free and a single sweep across adjacent white or black keys fits the harmony and register in each key. Shorten or omit it if it steals the pickup, blurs the lead or makes the landing awkward.
- In MusicXML, pair [`notations/glissando`](https://www.w3.org/2021/06/musicxml40/musicxml-reference/elements/glissando/) start and stop on the endpoint notes with the same number. Check the line after import. Playback can default to chromatic. In [MuseScore](https://handbook.musescore.org/notation/expressive-markings/arpeggios-and-glissandos), select the line and set Properties → Playback → Style to White keys or Black keys to match the gesture.
- For MIDI and FL Studio, use short, lighter notes for the intervening keys on the same hand track. If the exported MIDI already contains the sweep, check its pitches and timing before editing so it plays only once. Verify a single on-time landing and a clean pedal release by ear.

## Two-hand MIDI audit

Run the read-only audit with Python 3.11+ and `mido` on a type 1 MIDI with separate right and left hand tracks in that order. Use `--all` to see every position. The default lists up to 12 per category.

```text
python scripts/piano.py "<song>/Piano.mid" --all
```

- Check simultaneous spans through note-offs, hand overlap and consecutive upper pitches. Positions use 96 ticks per quarter note. Map them back through the actual pickup, meter changes and short bars.
- The left-hand check flags a single attack followed by a chord that strikes the same MIDI key again within 12 ticks of release. It follows the left hand across barlines and intervening right-hand notes. A tie with no new attack and a direct bass-to-dyad reply on different keys stay clear.
- Listen to the lead-in and the release of each flagged chord. Compare a lighter voicing with the original accent, especially at a new downbeat. Check staggered chords, short gates and long gaps by ear as these can escape the scan. Rerun on the saved score’s MIDI after editing.

## FL Studio

For piano solo or piano and violin only, skip FL Studio unless the user explicitly requests an FL Studio project. Render previews and comparisons from the saved MuseScore score or MIDI.

```text
python scripts/piano.py "<song>/Piano.mid" --template "<path>/Solo96.flp" --title "Song title" --output "<song>/Piano.flp"
```

- Prefer native FL Studio MIDI import and Save As when there is no compatible template. Set up one available piano, preserve hand separation and verify playback. The optional writer needs the exact compatible DirectWave Close Grand template supplied via `--template`. It validates its hash and serialized clips. Never substitute an unrelated FLP or disable validation. No FLP or samples are included.
- Input contract for writing is two note-bearing piano tracks, a constant tempo, initial 4/4 and later quarter-denominator meters. Default tempo for absent tempo metadata is 120 BPM, so author it explicitly. Use simple note MIDI without controller data. Preserve expressive CC, tempo maps and other unsupported features via the native workflow. Avoid silently stripping them. Use simple marker labels compatible with MIDI text. The writer uses one piano with two hand colors, keeping sustained notes together at section boundaries. It refuses to overwrite files.
- For expressive MIDI on separate hand channels, send balanced CC64 down/up pairs on both channels. Check pedal release before a rest, at the end and through key changes. If reproducing sustain with DirectWave note lengths, work from a separate performance copy. Extend selected notes only to the pedal lift or just before the same key repeats. Keep fast melody notes clear, and check overlapping hands and pattern boundaries after extension. Keep the original MIDI pedal data and explain which implementation the FLP uses.
- Use `--lead 3` only for a one-quarter pickup to leave three silent beats at the start of a 4/4 playlist. For other pickups compute the remaining beats. If the MIDI encodes a pickup meter, restore 4/4 on its downbeat. Do not add lead-in twice.
- Render to a fresh working folder with FL Studio, then check that both channels sound, the piano loads, the first attack and final release align, every section plays, and no clipping occurs. A successful process exit alone is insufficient. On Windows, locate FL64.exe and use `/R /Ewav /O"<absolute output directory>" "<absolute project path>"` if supported. On macOS or when the command only opens the project, use File → Export → Wave file, Full song, Leave remainder. Check a measured loudness/peak before changing preview gain.

## MuseScore

### Engraving and duration

- Write one piano part with two staves and explicit voices in MusicXML. Back up by the actual measure duration between staves. Mark incomplete pickups, meter and key changes, clefs and sections. Mute playback of chord symbols if they duplicate the accompaniment.
- A slur groups articulated notes. A tie continues one pitch without a new attack. For every tied pitch, use both `tie` for playback and `notations/tied` for engraving. Check both endpoints on the same voice, pitch and spelling, including individual chord tones and middle links in a chain. Match the total duration and a single attack after reopening. Preserve ties across barlines and where they clarify beats. When one longer or dotted value reads clearly within the bar, use it in a notation copy and verify that the sounding timeline stays identical.
- Inspect the final pages at readable scale in every key. Look for tiny pickup slurs resembling ties, one-note hooks across systems, slurs meeting ties, fingerings under a curve and cramped final chords. Adjust slur side, endpoints, fingering placement or spacing locally. Keep meaningful cross-system phrases. Check ledger lines, clefs, stretched systems, page turns, pedal changes and hairpins. Refresh stale score thumbnails from the matching first page, especially in slower practice copies.

### Playback and diagnosis

1. Locate the installed MuseScore executable (for example `MuseScore4.exe` on Windows or `MuseScore 4.app/Contents/MacOS/mscore` on macOS). Use `"<executable>" -o "<song>/Piano.mscz" "<song>/Piano.musicxml"`. Reopen the saved MSCZ as input in separate calls with `-o` for PDF, MIDI and audio. For batch jobs use `-j jobs.json` with absolute paths in a UTF-8 job array. Keep audio separate from MIDI because a combined job has crashed in testing. Wait for completion and check actual outputs.
2. Compare pitches, hand assignments, note-on and note-off times, pedal lifts and dynamics with the intended performance. Allow for rolls, staccato, fermatas and slight release gaps. For a tie, look for a single attack continuing past the join. If the MIDI is right but the melody sounds cut off, listen to the actual MuseScore render. Check the first pickup, strong beats versus offbeats, held notes at barlines, repeated sections and ending. A backing chord can hide a missing melody note.
3. In a saved copy, isolate per-note velocity overrides before changing pitches or ties. In one test MuseScore 4.7.8 exported correct MIDI while small signed `veloType=offset` settings made some melody attacks almost silent in audio. Test the same passage with the affected note-level `veloType` and `velocity` removed. Preserve instrument settings. Prefer dynamic markings and hairpins for the lead. If needed, set explicit accompaniment and inner-note velocities in 1–127 following the dynamic curve. Check the result by ear and compare matched renders. Preserve existing custom settings where they work.
4. After an edit, export again from the saved score. Verify every affected key and practice tempo. Compare a short before/after excerpt from the same playback engine with comparable loudness and identical musical boundaries. Keep the prior version recoverable and leave unrelated FLP, MIDI and audio files unchanged for a MuseScore-only repair.

## Volume checks

Listen through each delivered render at fixed gain. Check the lead against the backing and the level of the entire piano through section and pattern changes. Loop any abrupt dip with a few beats on both sides. Compare the same phrase elsewhere and check the intended dynamics, releases and rests before editing.

When matched MIDI and audio are available, run `scripts/check_musescore.py` on the full performance. Select the track carrying the melody and repeat for hand changes. Use the same version, key, tempo and untrimmed timeline. Measure the delay from MIDI to audio using several clear attacks, including any FL lead-in and preserving initial rests. Replace the sample offset below. The optional MSCZ or MSCX argument also checks the score itself using the Python standard library.

```text
python scripts/check_musescore.py "<song>/Piano.mscz"
uv run --with mido --with numpy --with soundfile scripts/check_musescore.py "<song>/Piano.mscz" --midi "<song>/check.mid" --audio "<song>/check.mp3" --track 1 --offset 0.052 --all
uv run --with mido --with numpy --with soundfile scripts/check_musescore.py --midi "<song>/Piano.mid" --audio "<song>/FL.wav" --track 1 --offset 0.052 --all
```

Use `--all` to review every flag at its audio time and every skipped window at its MIDI time. The helper flags top-note peaks over 16 dB below nearby attacks or 24 dB below the track median, and abrupt mix losses over 18 dB within a held MIDI note. Treat flags as listening cues. A deliberate shift to a softer section can also trigger one. Very fast glissando notes, inner melodies and tones masked by accompaniment can escape the check. Listen to those separately, including the landing.

If only the melody fades, isolate that hand and check note lengths, velocity overrides, dynamics and voicing. If both hands drop, check CC7/CC11, mixer and master automation, pattern boundaries and export settings. Compare the saved project's render with the final encoded preview. Correct the smallest confirmed cause, preserve the intended dynamic range and repeat the check. Raising global gain or compressing the whole song can hide the problem.

## Handoff

Keep one current delivery folder. Refresh the requested keys, practice copies, previews and PDFs together. If a ZIP is requested, verify its contents against the current files and exclude reference tracks and private sheets. Match the tempo, playback engine, loudness, phrase and lead-in of each comparison pair. Give the start times in the linked clip.

Clean up temporary files created for this job. For a user-requested cleanup of older work, limit the inventory to the requested song or project. Check for newer user edits and dependencies before recycling superseded exports, test renders, page previews, caches or ZIPs. Preserve current links, editable sources, stems, scripts, required backups and installed environments. Check archives for unique project files or samples. Extract and verify any needed files together without overwriting edits before recycling the archive. Verify the retained files after cleanup.
