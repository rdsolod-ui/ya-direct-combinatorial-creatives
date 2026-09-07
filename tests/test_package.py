import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "ya-direct-combinatorial-creatives"


class PackageTests(unittest.TestCase):
    def test_skill_references_resolve(self):
        body = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        links = re.findall(r"\]\((references/[^)]+)\)", body)
        self.assertGreaterEqual(len(links), 8)
        for link in links:
            self.assertTrue((SKILL / link).is_file(), link)

    def test_public_source_has_no_account_coordinates(self):
        markers = (
            "u" + "login=",
            "groups" + "-ids=",
            "campaigns" + "-ids=",
            "access" + "_token",
            "client" + "_secret",
        )
        for path in ROOT.rglob("*"):
            if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            for marker in markers:
                self.assertNotIn(marker, text, f"{marker} in {path}")

    def test_expected_scripts_exist(self):
        for name in ("inspect_images.py", "render_crop_previews.py", "build_manifest.py", "validate_asset_bundle.py", "plan_action.py"):
            self.assertTrue((SKILL / "scripts" / name).is_file())


if __name__ == "__main__":
    unittest.main()
