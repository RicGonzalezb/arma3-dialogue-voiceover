import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


PATH = Path(__file__).resolve().parents[1] / "skills/arma3-dialogue-voiceover/scripts/audit_delivery.py"
SPEC = importlib.util.spec_from_file_location("audit_delivery", PATH)
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)


class DeliveryTests(unittest.TestCase):
    def test_reports_deliberate_caption_and_missing_asset_separately(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "ready.ogg").write_bytes(b"OggS")
            (root / "ready.lip").write_text("0.000, 0\n0.520, -1\n")
            report = audit.report_delivery(root, [
                {"id": "one", "status": "voiced", "audio": "ready.ogg"},
                {"id": "two", "status": "caption-only", "reason": "Rejected take"},
                {"id": "three", "status": "voiced", "audio": "absent.ogg"},
                {"id": "four", "status": "excluded", "reason": "Disabled duplicate"},
            ], require_lips=True)
            self.assertEqual([x["id"] for x in report["voiced"]], ["one"])
            self.assertEqual([x["id"] for x in report["caption_only"]], ["two"])
            self.assertEqual([x["id"] for x in report["excluded"]], ["four"])
            self.assertIn("missing OGG", report["errors"][0]["error"])

    def test_rejects_unexplained_caption_and_out_of_scope_path(self):
        with TemporaryDirectory() as folder:
            report = audit.report_delivery(Path(folder), [
                {"id": "one", "status": "caption-only"},
                {"id": "two", "status": "voiced", "audio": "../outside.ogg"},
            ])
            self.assertEqual(len(report["errors"]), 2)

    def test_rejected_take_blocks_delivery_even_if_ogg_exists(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "bad.ogg").write_bytes(b"OggS")
            report = audit.report_delivery(root, [
                {"id": "one", "status": "needs-repair", "audio": "bad.ogg", "reason": "Wrong words"},
            ])
            self.assertEqual(report["voiced"], [])
            self.assertEqual(report["caption_only"], [])
            self.assertEqual(report["errors"][0]["error"], "replacement or repair required: Wrong words")

    def test_reports_the_spoken_adaptation_separately_from_the_caption(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "guide.ogg").write_bytes(b"OggS")
            report = audit.report_delivery(root, [
                {"id": "one", "status": "voiced", "audio": "guide.ogg",
                 "text": "Keep this route clear until the others arrive.", "spoken_text": "Keep this route clear."},
                {"id": "two", "status": "voiced", "audio": "guide.ogg", "spoken_text": " "},
                {"id": "three", "status": "voiced", "audio": "guide.ogg",
                 "original_text": "We should take a break here.", "text": "Let's rest here.", "spoken_text": "Let's rest here."},
            ])
            self.assertEqual(report["voiced"][0]["text"], "Keep this route clear until the others arrive.")
            self.assertEqual(report["voiced"][0]["spoken_text"], "Keep this route clear.")
            self.assertEqual(report["voiced"][1]["original_text"], "We should take a break here.")
            self.assertEqual(report["voiced"][1]["text"], report["voiced"][1]["spoken_text"])
            self.assertEqual(report["errors"][0]["error"], "spoken_text must be a non-empty string")
