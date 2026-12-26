import importlib.util
from pathlib import Path
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/arma3-dialogue-voiceover/scripts/make_lips.py"
SPEC = importlib.util.spec_from_file_location("make_lips", SCRIPT)
make_lips = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(make_lips)


class LipTests(unittest.TestCase):
    def test_native_timeline_preserves_neutral_and_exact_end(self):
        cues = [
            {"start": 0, "value": "X"},
            {"start": 0.19, "value": "A"},
            {"start": 0.32, "value": "D"},
            {"start": 0.45, "value": "G"},
            {"start": 0.53, "value": "X"},
        ]
        self.assertEqual(
            make_lips.to_lip(cues, 617),
            "frame = 0.040\n0.000, 0\n0.200, 4\n0.320, 1\n0.440, 6\n0.520, 0\n0.617, -1\n",
        )

    def test_silence_cannot_pass_as_lip_sync(self):
        with self.assertRaisesRegex(ValueError, "no mouth movement"):
            make_lips.to_lip([{"start": 0, "value": "X"}], 500)
