import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCANNER = ROOT / "skills/arma3-dialogue-voiceover/scripts/scan_dialogue.py"
SPEC = importlib.util.spec_from_file_location("scan_dialogue", SCANNER)
scan_dialogue = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(scan_dialogue)


class ScannerTests(unittest.TestCase):
    def test_fictional_example(self):
        result = scan_dialogue.scan(ROOT / "examples/radio-check.Altis/radio_check.sqf")
        self.assertEqual(result["skipped"], [])
        self.assertEqual([cue["speaker"] for cue in result["cues"]], ["fieldTech", "stationTech"])

    def test_native_example_preserves_both_cue_calls(self):
        scene = ROOT / "examples/radio-check.Altis"
        result = scan_dialogue.scan(scene / "native_check.sqf")
        self.assertEqual([cue["command"] for cue in result["cues"]], ["kbtell", "kbtell"])
        self.assertTrue(all(cue["speaker"] == "stationTech" for cue in result["cues"]))
        definitions = scan_dialogue.scan(scene / "native_check.bikb")["cues"]
        self.assertEqual(len(definitions), 1)
        self.assertEqual(definitions[0]["sentence"], "Check")
        self.assertEqual(definitions[0]["text"], "Loud and clear. Your signal is steady.")
        self.assertEqual(definitions[0]["audio"], [r"\voice\station_reply.ogg"])

    def test_eden_trigger_quoting_and_original_action(self):
        with TemporaryDirectory() as folder:
            mission = Path(folder) / "mission.sqm"
            mission.write_text(
                'class Scenario {\n'
                '  onActivation = "guide sideChat ""He said """"ready"""".""; stage = 2;";\n'
                '};\n',
                encoding="utf-8",
            )
            result = scan_dialogue.scan(Path(folder))
        self.assertEqual(len(result["cues"]), 1)
        cue = result["cues"][0]
        self.assertEqual(cue["file"], "mission.sqm")
        self.assertEqual(cue["line"], 2)
        self.assertEqual(cue["text"], 'He said "ready".')

    def test_localized_expression_and_comments(self):
        source = '// ignored sideChat "test"\nmedic groupChat (localize "STR_READY");'
        cues = list(scan_dialogue.sqf_cues(source, 1))
        self.assertEqual(len(cues), 1)
        self.assertIsNone(cues[0]["text"])
        self.assertIn('localize "STR_READY"', cues[0]["source_excerpt"])

    def test_unreadable_binary_sqm_is_reported(self):
        with TemporaryDirectory() as folder:
            mission = Path(folder) / "mission.sqm"
            mission.write_bytes(b"\x00\x01")
            result = scan_dialogue.scan(Path(folder))
        self.assertEqual(result["cues"], [])
        self.assertEqual(result["skipped"][0]["file"], "mission.sqm")
