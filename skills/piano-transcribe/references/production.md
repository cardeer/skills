# Piano production

Use paths relative to the active song folder for outputs. Resolve skill scripts relative to SKILL.md. Confirm the installed tools and file locations first. Avoid modifying earlier songs when arranging a new track.

## Source and shared timeline

- Listen to an accessible recording with FFmpeg excerpts. For local slow listening, use `ffmpeg -ss 00:00:01 -t 8 -i input.wav -af atempo=0.7 -map_metadata -1 -map_chapters -1 loop.wav`. Compare with normal speed. Analyze split vocals, bass and other stems only if the mix masks the melody. Stem artifacts and reverb tails are not reliable attacks.
- Store bar, offset, written duration, pitch, hand, tie and harmony separately from performance onset, gate and velocity. Calculate bar offsets by summing actual measure lengths. A pickup and an isolated short bar must not shift later section starts. Keep track of source time, score time and FL lead-in separately.
- Export type 1 MIDI with tempo, meter and section markers, then right and left note tracks in that order. Use one note-on for a tied chain. Keep the top line clear even when the quieter inner notes fall on stronger beats. Listen for harsh velocities, muddy low thirds, clipped releases and octave jumps masquerading as new melody.
- Start with a fresh song workspace. No previous project, PDF collection or template is needed to arrange, engrave or audit MIDI. Resolve the absolute path of each helper from the active skill folder. The examples below use that folder as the working directory and absolute song file paths supplied by the caller. Use a local piano render when available. If an application is unavailable, finish the supported files and report any missing or unverified formats.

## FL Studio

The bundled Python helper uses Python 3.11+ and `mido`. Run it with the interpreter in the working environment or use `uv run --with mido` when available. The audit works without an FL template. It checks simultaneous spans through note-offs, hand overlap and consecutive upper pitches at 96 PPQ. Review warnings in context. It cannot assess phrasing, fingering or pedaling by itself.

```text
python scripts/piano.py "<song>/Piano.mid"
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

### Optional read-only check

`scripts/check_musescore.py` reads an MSCZ or MSCX using the Python standard library. With matching MuseScore MIDI and audio it screens the highest note at each attack on the selected note-bearing track. Use the same score version, key, tempo and untrimmed timeline. Measure the audio delay relative to MIDI time zero using several clear attacks, preserving any initial rests. A missing pickup can make the first audible attack misleading. Replace the example delay below with the measured value.

```text
python scripts/check_musescore.py "<song>/Piano.mscz"
uv run --with mido --with numpy --with soundfile scripts/check_musescore.py "<song>/Piano.mscz" --midi "<song>/check.mid" --audio "<song>/check.mp3" --track 1 --offset 0.052 --all
```

The helper reports structural counts, velocity overrides, skipped windows and unusually weak spectral peaks. Use `--all` to list every flagged audio time and skipped MIDI time. Match each suspect pitch and beat to its own velocity settings in the saved score. Compare similar attacks that sound normal. Counts alone cannot validate endpoints. The screen can miss masked notes, mid-note cutoffs, rolled chords and inner melodies. Inspect the note lengths and listen to those separately.

## Handoff

Give the user one clearly named current project. Where requested, refresh every key and practice copy, previews, PDF and ZIP together. Check archive integrity and avoid including reference tracks or private sheets. Keep before/after excerpts at matching tempo and gain, trimming the same phrase and lead-in for each. Describe timings in the linked clip. Remove only known disposable files made for the current job.
