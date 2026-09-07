import importlib.util
import re
import unittest
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "ya-direct-combinatorial-creatives"
CHECKER = SKILL / "scripts" / "check_official_docs.py"
SPEC = importlib.util.spec_from_file_location("check_official_docs", CHECKER)
CHECKER_MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(CHECKER_MODULE)


class PackageTests(unittest.TestCase):
    def test_official_urls_are_unique_https_and_yandex_owned(self):
        self.assertEqual(9, len(CHECKER_MODULE.URLS))
        self.assertEqual(len(CHECKER_MODULE.URLS), len(set(CHECKER_MODULE.URLS)))
        allowed_hosts = {"yandex.ru", "www.yandex.ru", "b2b.yandex.ru"}
        for url in CHECKER_MODULE.URLS:
            parsed = urlparse(url)
            self.assertEqual("https", parsed.scheme)
            self.assertIn(parsed.netloc, allowed_hosts)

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
        for name in ("inspect_images.py", "render_crop_previews.py", "build_manifest.py", "validate_asset_bundle.py", "plan_action.py", "check_official_docs.py"):
            self.assertTrue((SKILL / "scripts" / name).is_file())

    def test_hypothesis_routes_and_shared_handoff_are_explicit(self):
        body = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("$ya-direct-hypothesis-planning", body)
        self.assertIn("$ya-direct-create-new-hypothesis", body)
        schema = __import__("json").loads(
            (SKILL / "assets" / "hypothesis-handoff.schema.json").read_text(encoding="utf-8")
        )
        self.assertEqual("1.0", schema["properties"]["schema_version"]["const"])
        self.assertEqual(
            {"ya-direct-hypothesis-planning", "ya-direct-create-new-hypothesis"},
            set(schema["properties"]["source_skill"]["enum"]),
        )

    def test_release_scaffolding_exists(self):
        for relative in (
            "CHANGELOG.md",
            "CONTRIBUTING.md",
            "LICENSE",
            "SECURITY.md",
            "skills.sh.json",
            ".github/workflows/validate.yml",
            "tools/package_release.py",
            "tools/validate_skill.py",
        ):
            self.assertTrue((ROOT / relative).is_file(), relative)


if __name__ == "__main__":
    unittest.main()
