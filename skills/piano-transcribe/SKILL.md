---
name: piano-transcribe
description: Transcribe a recording or YouTube song into an expressive, playable two-hand piano solo, or refine a piano arrangement from a timestamp, circled score, MIDI or listening feedback. Use for ถอดเพลงเปียโน, แกะโน้ต, เรียบเรียง piano solo, แก้ลูกเติม, เสียงเปียโนขาด, or fixing piano melody, accompaniment, dynamics, pedal, slurs and ties in MuseScore and FL Studio.
---

# Piano Transcribe

Use the user's language. Treat the following as this pianist's defaults. Follow the current request when it changes the level, style or output.

## Listen before transcribing

- For a transcription, identify the exact recording and version. Work from audio the user supplies or that is accessible for analysis. If you cannot hear the source, request the recording or a short excerpt. State which parts are inferred. Never present a title-based guess as a transcription.
- Map the first pickup, downbeat, tempo, meter, key changes, sections and ending against timestamps. Separate any non-musical MV scenes. Check suspected short bars and half-time/double-time ambiguities by following the bass and phrase endings across several measures.
- Listen in short loops. For each phrase identify what a listener would hum, the bass movement and the most recognizable response. A piano, bell, string or guitar line can take over from the singer. Track melody rhythm, repeated attacks, holds, rests and the next pickup before adding harmony.
- Use stem separation or spectral peaks to resolve uncertain details when helpful. Confirm against the full mix at regular and reduced speed. A strong overtone, backing vocal or sustained inner pitch can look like an extra melody note.

## Arrange for this player

Aim for an expressive intermediate solo. Preserve the original key and tempo as the primary version. Translate the standout sounds into piano registers, voicing, touch and sustain. Keep a single piano unless the user requests other instruments.

- Give the left hand a recognizable pulse. Introduce one comfortable pattern per section, such as bass and a chord reply in the verse, 1–5–8–5 for motion, and 1–5–(3+8)–5 for a fuller chorus. Adapt it to the recording, inversions and hand travel. Thin out under a fast solo. Check low thirds and a held melody against the next chord.
- Shape the dynamics and pedal as part of the arrangement. Let the lead rise and relax with the phrase. Align hairpins with the dynamic they approach, clear the pedal on harmony changes and leave space for breaths and short attacks.
- Keep the lead audible. Try the tune alone, then bass, then sparse inner thirds or sixths. Favor singable lines, alternating bass and broken chords, occasional offbeat replies and purposeful changes of register in repeated choruses.
- Give each added figure a job. Echo an audible hook or bridge a genuine rest. Prefer holding the melody or leaving space when a run changes the perceived tune, fills a breath or obscures the next syllable. Compare with the plain version and remove any weaker addition.
- Use short, comfortable groups for fast solos. Simplify the opposite hand during runs. Aim for simultaneous spans of an octave or less, avoid repeated octaves, rapid long jumps, collisions and unnecessary hand crossings. Check the *sounding* notes through holds. Keep useful pedal changes and practical fingerings at tricky entries.
- If more calibration is needed on this PC, sample a quiet and a busy system from the user's scores in `~/Documents/music-sheets/general`. Gauge hand travel, density and textures. The hardest passage in that collection is not a difficulty target. Keep the reference PDFs unchanged and out of the delivery.

## Revise a passage

For playback or notation issues, start with the user's saved project. A source recording is needed only if the musical content itself is in question. For missing notes, เสียงโดนตัด, odd ties or slurs, follow the [MuseScore playback and engraving checks](references/production.md#musescore). Verify the affected app's own render even when MIDI looks correct.

1. Locate the marked beats by melody, chord and neighboring notes. Count the pickup, project lead-in and score numbering separately. A screenshot can disambiguate a spoken bar number. Ask for a timestamp only when useful.
2. For musical edits, loop the source and current piano with the same lead-in. Diagnose wrong pitch, wrong attack, inner voice too loud, register jump or excessive decoration. Change the smallest relevant phrase. Keep unrelated material stable. For repeated problems, check the entire arrangement, including analogous passages and each variant. Compare repeated verses independently for syllables, holds and pickup differences.
3. When a note seems extra or missing, compare the bare lead with the full piano. A repeated attack can belong to a new syllable, while a sustained syllable may need a tie. Verify the timing before adding a fill or removing a note.
4. Protect existing edits. Keep a recoverable prior version before replacing files. Update affected outputs from the same note data. For an audible revision supply a short matched before/after clip in that order, with a brief gap, or show the corrected measure for a notation-only edit.

## Build and verify

Read [Production on this PC](references/production.md) when preparing or checking files. For the usual full arrangement provide editable FL Studio and MuseScore projects, split-hand MIDI, a readable PDF and a piano preview. Respect requests for fewer formats. Offer a slower practice copy or a simpler key when useful. Label every transposition and BPM. Never assume a particular tempo, pickup or transposition from a previous song.

Maintain one note source for both hands. Verify the score, real playback and the exported projects. Listen to the intro, verse, chorus, busiest transition and ending as well as every revised passage. Identify the current version and link its files directly. Distinguish the arrangement from an exact transcription and disclose any unverified exports. Keep temporary stems, raw recordings, old versions and tooling out of the user-facing package.
