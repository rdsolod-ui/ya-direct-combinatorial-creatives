import csv
import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "ya-direct-combinatorial-creatives" / "scripts"
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location("validate_asset_bundle", SCRIPTS / "validate_asset_bundle.py")
validator = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(validator)


class CompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.image = self.root / "asset.jpg"
        Image.new("RGB", (1200, 900), (20, 100, 160)).save(self.image)
        digest = hashlib.sha256(self.image.read_bytes()).hexdigest()
        self.manifest = self.root / "manifest.json"
        self.manifest.write_text(
            json.dumps(
                {
                    "schema_version": "1.0",
                    "campaign_context": "general_epc",
                    "rights_status": "confirmed",
                    "legal_category": None,
                    "legal_review_status": "confirmed",
                    "manual_review_status": "confirmed",
                    "assets": [
                        {
                            "asset_id": "asset-001",
                            "path": str(self.image),
                            "sha256": digest,
                            "concept_id": "concept-001",
                            "rights_status": "confirmed",
                        }
                    ],
                    "copy_sets": {
                        "headline_ids": ["h-001"],
                        "text_ids": ["t-001"],
                        "cta_ids": ["c-001"],
                        "landing_ids": ["l-001"],
                    },
                }
            ),
            encoding="utf-8",
        )

    def tearDown(self):
        self.temp.cleanup()

    def write_matrix(self, status: str, evidence: str = "reviewed against landing") -> Path:
        path = self.root / "compatibility.csv"
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=sorted(validator.MATRIX_COLUMNS))
            writer.writeheader()
            writer.writerow(
                {
                    "asset_id": "asset-001",
                    "headline_id": "h-001",
                    "text_id": "t-001",
                    "cta_id": "c-001",
                    "landing_id": "l-001",
                    "status": status,
                    "evidence": evidence,
                }
            )
        return path

    def test_complete_compatible_matrix_reaches_approval(self):
        report = validator.validate(self.manifest, self.write_matrix("compatible"), False)
        self.assertEqual([], report["errors"])
        self.assertEqual("READY_FOR_APPROVAL", report["status"])

    def test_action_approval_advances_status_only_after_local_pass(self):
        report = validator.validate(self.manifest, self.write_matrix("compatible"), True)
        self.assertEqual("READY_FOR_UPLOAD", report["status"])

    def test_unknown_compatibility_blocks_readiness(self):
        report = validator.validate(self.manifest, self.write_matrix("unknown"), True)
        self.assertNotEqual("READY_FOR_UPLOAD", report["status"])
        self.assertIn("COMP-BLOCK-001", {item["rule_id"] for item in report["errors"]})


if __name__ == "__main__":
    unittest.main()
