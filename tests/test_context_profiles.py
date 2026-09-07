import importlib.util
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "ya-direct-combinatorial-creatives" / "scripts" / "inspect_images.py"
spec = importlib.util.spec_from_file_location("inspect_images_context", SCRIPT)
inspect = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(inspect)


class ContextProfileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "image.jpg"
        Image.new("RGB", (1200, 900), (245, 245, 245)).save(self.path)

    def tearDown(self):
        self.temp.cleanup()

    def test_product_gallery_requires_content_review(self):
        result = inspect.inspect_image(self.path, "product_gallery")
        self.assertIn("PG-CONTENT-001", {item["rule_id"] for item in result["manual_review"]})

    def test_mobile_app_fails_closed_on_unverified_profile(self):
        result = inspect.inspect_image(self.path, "mobile_app")
        self.assertIn("APP-PROFILE-001", {item["rule_id"] for item in result["manual_review"]})

    def test_unknown_context_is_blocked(self):
        result = inspect.inspect_image(self.path, "not-a-context")
        self.assertIn("CTX-001", {item["rule_id"] for item in result["errors"]})


if __name__ == "__main__":
    unittest.main()
