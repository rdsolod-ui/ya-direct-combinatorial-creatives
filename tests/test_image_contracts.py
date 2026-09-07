import importlib.util
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "ya-direct-combinatorial-creatives" / "scripts"


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


inspect = load("inspect_images")
crops = load("render_crop_previews")


class ImageContractTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def image(self, name: str, size: tuple[int, int], mode: str = "RGB") -> Path:
        path = self.root / name
        color = (30, 80, 140, 255) if mode == "RGBA" else (30, 80, 140)
        Image.new(mode, size, color).save(path)
        return path

    def test_standard_and_wide_images_pass_hard_checks(self):
        standard = inspect.inspect_image(self.image("standard.jpg", (1200, 900)))
        wide = inspect.inspect_image(self.image("wide.jpg", (1920, 1080)))
        self.assertEqual([], standard["errors"])
        self.assertEqual([], wide["errors"])
        self.assertEqual("4:3", standard["ratio_label"])
        self.assertEqual("16:9", wide["ratio_label"])

    def test_small_standard_image_is_blocked(self):
        result = inspect.inspect_image(self.image("small.png", (400, 400)))
        self.assertIn("IMG-DIM-001", {item["rule_id"] for item in result["errors"]})

    def test_transparency_is_blocked(self):
        path = self.root / "alpha.png"
        image = Image.new("RGBA", (800, 800), (30, 80, 140, 255))
        image.putpixel((0, 0), (30, 80, 140, 0))
        image.save(path)
        result = inspect.inspect_image(path)
        self.assertIn("MOD-ALPHA-001", {item["rule_id"] for item in result["errors"]})

    def test_carousel_count_is_enforced(self):
        report = inspect.inspect_bundle([self.image("one.jpg", (800, 800))], "carousel")
        self.assertIn("CAR-COUNT-001", {item["rule_id"] for item in report["errors"]})

    def test_crop_preview_set_and_contact_sheet(self):
        source = self.image("master.jpg", (1600, 1200))
        report = crops.render(source, self.root / "previews", 0.6, 0.4)
        self.assertEqual(4, len(report["crops"]))
        self.assertTrue(Path(report["contact_sheet"]).is_file())
        for record in report["crops"]:
            self.assertTrue(Path(record["path"]).is_file())


if __name__ == "__main__":
    unittest.main()
