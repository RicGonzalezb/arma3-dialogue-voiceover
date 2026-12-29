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

    def test_subtitle_and_system_chat_in_sqf(self):
        source = (
            'systemChat "Connected.";\n'
            '_handle = (["Controller",\n'
            '  "He said ""ready""; go."]) spawn BIS_fnc_showSubtitle;\n'
            '[name guide, format ["%1, ready?", name player]] call BIS_fnc_showSubtitle;\n'
            '["Guide", localize "STR_READY"] spawn bis_fnc_showSubtitle;\n'
            '_subtitle spawn BIS_fnc_showSubtitle;'
        )
        cues = list(scan_dialogue.sqf_cues(source, 1))
        self.assertEqual(
            [(cue["line"], cue["speaker"], cue["text"]) for cue in cues],
            [(1, None, "Connected."), (3, "Controller", 'He said "ready"; go.'),
             (4, None, None), (5, "Guide", None), (6, None, None)],
        )
        self.assertEqual(cues[0]["command"], "systemchat")
        self.assertIn('["Controller",\n', cues[1]["source_excerpt"])
        self.assertIn('localize "STR_READY"', cues[3]["source_excerpt"])

    def test_subtitle_in_eden_trigger(self):
        with TemporaryDirectory() as folder:
            mission = Path(folder) / "mission.sqm"
            mission.write_text(
                'class Scenario {\n'
                '  onActivation = "[ ""Guide"", ""Ready?"" ] spawn BIS_fnc_showSubtitle; stage = 2;";\n'
                '};\n',
                encoding="utf-8",
            )
            cues = scan_dialogue.scan(mission)["cues"]
        self.assertEqual(
            [(cue["line"], cue["command"], cue["speaker"], cue["text"]) for cue in cues],
            [(2, "bis_fnc_showsubtitle", "Guide", "Ready?")],
        )

    def test_unreadable_binary_sqm_is_reported(self):
        with TemporaryDirectory() as folder:
            mission = Path(folder) / "mission.sqm"
            mission.write_bytes(b"\x00\x01")
            result = scan_dialogue.scan(Path(folder))
        self.assertEqual(result["cues"], [])
        self.assertEqual(result["skipped"][0]["file"], "mission.sqm")
