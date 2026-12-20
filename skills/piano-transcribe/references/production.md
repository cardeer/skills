# Piano production on this PC

Use paths relative to the active song folder for outputs. Resolve skill scripts relative to SKILL.md. Confirm the installed tools and file locations first. Avoid modifying earlier songs when arranging a new track.

## Source and shared timeline

- Listen to an accessible recording with FFmpeg excerpts. For local slow listening, use `ffmpeg -ss 00:00:01 -t 8 -i input.wav -af atempo=0.7 -map_metadata -1 -map_chapters -1 loop.wav`. Compare with normal speed. Analyze split vocals, bass and other stems only if the mix masks the melody. Stem artifacts and reverb tails are not reliable attacks.
- Store bar, offset, written duration, pitch, hand, tie and harmony separately from performance onset, gate and velocity. Calculate bar offsets by summing actual measure lengths. A pickup and an isolated short bar must not shift later section starts. Keep track of source time, score time and FL lead-in separately.
- Export type 1 MIDI with tempo, meter and section markers, then right and left note tracks in that order. Use one note-on for a tied chain. Keep the top line clear even when the quieter inner notes fall on stronger beats. Listen for harsh velocities, muddy low thirds, clipped releases and octave jumps masquerading as new melody.
- Local reference implementation, if available, lives in `E:/projects/piano-transcribe/expressive-work`. Read the applicable parts of `music.py`, `phrasing.py`, `engraving.py`, `score.py`, `native.py` and `outputs.py` when adapting the workflow. They contain song-specific sections, paths, transpositions and file writes. Never run these unchanged for a different piece. The previous intro comparison in `Intro - Before and After.mp3` illustrates the player's preference for a sustained lead over a new passing note.

## FL Studio

The bundled Python helper uses Python 3.11+ and `mido`. Run it with the interpreter in the working environment or use `uv run --with mido` when available. The audit works without an FL template. It checks simultaneous spans through note-offs, hand overlap and consecutive upper pitches at 96 PPQ. Review warnings in context. It cannot assess phrasing, fingering or pedaling by itself.

```powershell
$helper = Join-Path $HOME '.codex\skills\piano-transcribe\scripts\piano.py'
uv run --with mido $helper '.\Piano.mid'
uv run --with mido $helper '.\Piano.mid' --title 'Song title' --output '.\Piano.flp'
```

- For this user's working DirectWave Close Grand setup, the optional writer reads the local template `E:/projects/piano-transcribe/hanabie-ressha/score-work/Solo96.flp`. It checks the precise template hash, replaces the song data and checks the serialized clips. If relocated, pass `--template` and the identical file. No music, samples or FL project is bundled with the skill. If unavailable or incompatible, use FL Studio's native MIDI import and save workflow if available.
- Input contract for writing is two note-bearing piano tracks, a constant tempo, initial 4/4 and later quarter-denominator meters. Default tempo for absent tempo metadata is 120 BPM, so author it explicitly. Use simple note MIDI without controller data. Preserve expressive CC, tempo maps and other unsupported features via the native workflow. Avoid silently stripping them. Use simple marker labels compatible with MIDI text. The writer uses one piano with two hand colors, keeping sustained notes together at section boundaries. It refuses to overwrite files.
- For expressive MIDI on separate hand channels, send balanced CC64 down/up pairs on both channels. Check pedal release before a rest, at the end and through key changes. If reproducing sustain with DirectWave note lengths, work from a separate performance copy. Extend selected notes only to the pedal lift or just before the same key repeats. Keep fast melody notes clear, and check overlapping hands and pattern boundaries after extension. Keep the original MIDI pedal data and explain which implementation the FLP uses.
- Use `--lead 3` only for a one-quarter pickup to leave three silent beats at the start of a 4/4 playlist. For other pickups compute the remaining beats. If the MIDI encodes a pickup meter, restore 4/4 on its downbeat. Do not add lead-in twice.
- Render to a fresh working folder with FL Studio, then check that both channels sound, the piano loads, the first attack and final release align, every section plays, and no clipping occurs. A successful process exit alone is insufficient. On this PC the tested executable is `C:\Program Files\Image-Line\FL Studio 2026\FL64.exe` with arguments `/R /Ewav /O"<absolute output directory>" "<absolute project path>"`. Use hidden processes for command-line renders. Check a measured loudness/peak before changing preview gain.

## MuseScore

### Engraving and duration

- Write one piano part with two staves and explicit voices in MusicXML. Back up by the actual measure duration between staves. Mark incomplete pickups, meter and key changes, clefs and sections. Mute playback of chord symbols if they duplicate the accompaniment.
- A slur groups articulated notes. A tie continues one pitch without a new attack. For every tied pitch, use both `tie` for playback and `notations/tied` for engraving. Check both endpoints on the same voice, pitch and spelling, including individual chord tones and middle links in a chain. Match the total duration and a single attack after reopening. Preserve ties across barlines and where they clarify beats. When one longer or dotted value reads clearly within the bar, use it in a notation copy and verify that the sounding timeline stays identical.
- Inspect the final pages at readable scale in every key. Look for tiny pickup slurs resembling ties, one-note hooks across systems, slurs meeting ties, fingerings under a curve and cramped final chords. Adjust slur side, endpoints, fingering placement or spacing locally. Keep meaningful cross-system phrases. Check ledger lines, clefs, stretched systems, page turns, pedal changes and hairpins. Refresh stale score thumbnails from the matching first page, especially in slower practice copies.

### Playback and diagnosis

1. On this PC use `C:\Program Files\MuseScore 4\bin\MuseScore4.exe` with `-j jobs.json` and absolute paths in a UTF-8 job array. For a new score, convert MusicXML with `[{"in":"C:/work/Piano.musicxml","out":["C:/work/Piano.mscz"]}]`. Reopen each saved MSCZ with a fresh job such as `[{"in":"C:/work/Piano.mscz","out":["C:/work/check.pdf","C:/work/check.mid"]}]`. Render audio separately with `[{"in":"C:/work/Piano.mscz","out":["C:/work/check.mp3"]}]`. A combined MIDI and audio job has crashed locally. Use hidden processes and fresh output paths, wait for completion and check actual files.
2. Compare pitches, hand assignments, note-on and note-off times, pedal lifts and dynamics with the intended performance. Allow for rolls, staccato, fermatas and slight release gaps. For a tie, look for a single attack continuing past the join. If the MIDI is right but the melody sounds cut off, listen to the actual MuseScore render. Check the first pickup, strong beats versus offbeats, held notes at barlines, repeated sections and ending. A backing chord can hide a missing melody note.
3. In a saved copy, isolate per-note velocity overrides before changing pitches or ties. On this PC MuseScore 4.7.8 exported correct MIDI while small signed `veloType=offset` settings made some melody attacks almost silent in audio. Test the same passage with the affected note-level `veloType` and `velocity` removed. Preserve instrument settings. Prefer dynamic markings and hairpins for the lead. If needed, set explicit accompaniment and inner-note velocities in 1–127 following the dynamic curve. Check the result by ear and compare matched renders. Preserve existing custom settings where they work.
4. After an edit, export again from the saved score. Verify every affected key and practice tempo. Compare a short before/after excerpt from the same playback engine with comparable loudness and identical musical boundaries. Keep the prior version recoverable and leave unrelated FLP, MIDI and audio files unchanged for a MuseScore-only repair.

### Optional read-only check

`scripts/check_musescore.py` reads an MSCZ or MSCX using the Python standard library. With matching MuseScore MIDI and audio it screens the highest note at each attack on the selected note-bearing track. Use the same score version, key, tempo and untrimmed timeline. Measure the audio delay relative to MIDI time zero using several clear attacks, preserving any initial rests. A missing pickup can make the first audible attack misleading. Set `$skillRoot` to the directory containing the active SKILL.md and replace the example delay with the measured value.

```powershell
$skillRoot = Join-Path $HOME '.codex\skills\piano-transcribe'
$check = Join-Path $skillRoot 'scripts\check_musescore.py'
$delaySeconds = 0.052  # Example only
python $check '.\Piano.mscz'
uv run --with mido --with numpy --with soundfile $check '.\Piano.mscz' --midi '.\check.mid' --audio '.\check.mp3' --track 1 --offset $delaySeconds --all
```

The helper reports structural counts, velocity overrides, skipped windows and unusually weak spectral peaks. Use `--all` to list every flagged audio time and skipped MIDI time. Match each suspect pitch and beat to its own velocity settings in the saved score. Compare similar attacks that sound normal. Counts alone cannot validate endpoints. The screen can miss masked notes, mid-note cutoffs, rolled chords and inner melodies. Inspect the note lengths and listen to those separately.

## Handoff

Give the user one clearly named current project. Where requested, refresh every key and practice copy, previews, PDF and ZIP together. Check archive integrity and avoid including reference tracks or private sheets. Keep before/after excerpts at matching tempo and gain, trimming the same phrase and lead-in for each. Describe timings in the linked clip. Remove only known disposable files made for the current job.
