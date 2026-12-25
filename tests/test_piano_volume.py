"""Run with uv run --with mido --with numpy --with soundfile python -m unittest discover -s tests."""
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import mido
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/piano-transcribe/scripts"))
from check_musescore import held_drops, midi_timeline, weak_attacks


class VolumeChecks(unittest.TestCase):
    def test_weak_attack_and_sustained_step_in_louder_phrase(self):
        # The soft part of the track makes an overall median alone insufficient.
        for count in (1, 6):
            with self.subTest(quiet_attacks=count):
                levels = [-40] * 12 + [-20] * 5 + [-40] * count + [-20] * 4
                flags = list(weak_attacks([(v, i / 2, 69) for i, v in enumerate(levels)]))
                self.assertEqual(flags[0][:2], (8.5, 69))

    def test_gentle_decrescendo_and_new_phrase_after_rest(self):
        levels = [(-18 - 2*i, i / 2, 69) for i in range(9)]
        levels += [(-54, 8 + i / 2, 69) for i in range(6)]
        self.assertEqual(list(weak_attacks(levels)), [])

    def test_mix_drop_requires_a_held_key_and_honors_offset(self):
        # Opposite polarity stereo must not cancel out during the level check.
        x = np.tile([0.2, -0.2], (2400, 1))
        x[1200:1400] *= .01
        self.assertEqual(list(held_drops(x, 1000, [(0, 1), (1.4, 2)], 0)), [])
        drops = list(held_drops(x, 1000, [(0, 1)], .6))
        self.assertEqual(len(drops), 1)
        self.assertAlmostEqual(drops[0][0], 1.2, delta=.04)
        self.assertAlmostEqual(drops[0][1], 40, delta=.1)

    def test_melody_track_and_both_hands_follow_conductor_tempo(self):
        midi = mido.MidiFile(type=1, ticks_per_beat=480)
        midi.add_track().append(mido.MetaMessage("set_tempo", tempo=1000000, time=480))
        left, right = midi.add_track(), midi.add_track()
        left.append(mido.Message("note_on", note=48))
        left.append(mido.Message("note_on", note=48, velocity=0, time=960))
        right.append(mido.Message("note_on", note=60, time=480))
        right.append(mido.Message("note_on", note=69))
        for pitch in (60, 69):
            right.append(mido.Message("note_off", note=pitch, time=240))
        with TemporaryDirectory() as folder:
            path = Path(folder) / "timing.mid"
            midi.save(path)
            attacks, holds = midi_timeline(path, 2)
        self.assertEqual(attacks, [(.5, 69)])
        self.assertCountEqual(holds, [(0, 1.5), (.5, 1), (.5, 1.5)])
