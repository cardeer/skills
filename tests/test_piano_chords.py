"""Regression checks for the left-hand chord review in piano.py."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/piano-transcribe/scripts"))
from piano import PPQ, repeated_lh_chords


def note(tick, pitch, duration=44, hand=1):
    return tick, pitch, duration, hand, 64


class LeftHandChords(unittest.TestCase):
    def test_fifth_replayed_before_rest(self):
        events = [note(0, 36), note(48, 43), note(96, 48), note(96, 43)]
        self.assertEqual(list(repeated_lh_chords(events)), [(96, 43, (43, 48))])

    def test_cross_barline_with_other_hand_and_three_note_landing(self):
        bar = 4 * PPQ
        events = [note(bar - PPQ, 48, PPQ), note(bar - 24, 72, hand=0),
                  note(bar, 36), note(bar, 43), note(bar, 48)]
        self.assertEqual(list(repeated_lh_chords(events)), [(bar, 48, (36, 43, 48))])

    def test_articulation_gap_boundary(self):
        for gap, count in ((12, 1), (13, 0)):
            with self.subTest(gap=gap):
                events = [note(0, 43, 48 - gap), note(48, 43), note(48, 48)]
                self.assertEqual(len(list(repeated_lh_chords(events))), count)

    def test_bass_reply_and_broken_chord_are_clear(self):
        events = [note(0, 36), note(48, 43), note(48, 48),
                  note(96, 36), note(144, 43), note(192, 48), note(240, 43)]
        self.assertEqual(list(repeated_lh_chords(events)), [])

    def test_held_pitch_rest_and_right_hand_are_clear(self):
        cases = [
            [note(0, 43, 96), note(48, 48)],
            [note(0, 43), note(96, 43), note(96, 48)],
            [note(0, 60, hand=0), note(48, 60, hand=0), note(48, 64, hand=0)],
            [note(0, 43), note(48, 55), note(48, 60)],
            [note(0, 43), note(48, 36), note(48, 48), note(96, 43), note(96, 48)],
        ]
        for events in cases:
            with self.subTest(events=events):
                self.assertEqual(list(repeated_lh_chords(events)), [])
