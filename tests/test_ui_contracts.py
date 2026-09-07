import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "tests" / "fixtures" / "ui_contracts.json"


class UIContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(CONTRACT.read_text(encoding="utf-8"))

    def test_image_sources_and_ratios_are_complete(self):
        self.assertEqual(4, len(self.data["image_sources"]))
        self.assertEqual({"16:9", "4:3", "1:1", "3:4"}, set(self.data["smart_center_ratios"]))

    def test_mutating_controls_are_gated(self):
        required = {"upload_image", "ai_generate", "save_smart_center", "save_ad", "launch_campaign"}
        self.assertTrue(required.issubset(self.data["mutation_gates"]))

    def test_contract_contains_no_account_coordinates(self):
        raw = CONTRACT.read_text(encoding="utf-8")
        markers = (
            "u" + "login=",
            "groups" + "-ids=",
            "campaigns" + "-ids=",
            "ad" + "groups/",
            "campaign" + "Id",
        )
        for marker in markers:
            self.assertNotIn(marker, raw)


if __name__ == "__main__":
    unittest.main()
