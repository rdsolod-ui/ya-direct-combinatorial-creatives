import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "ya-direct-combinatorial-creatives" / "scripts" / "plan_action.py"
spec = importlib.util.spec_from_file_location("plan_action", SCRIPT)
module = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(module)


class ActionGateTests(unittest.TestCase):
    def test_read_only_is_allowed_without_approval(self):
        self.assertTrue(module.plan("view_preview")["allowed"])

    def test_upload_requires_exact_approval_and_scope(self):
        denied = module.plan("upload_image")
        self.assertFalse(denied["allowed"])
        allowed = module.plan("upload_image", True, "account/campaign/group", "asset sha256 and image slot")
        self.assertTrue(allowed["allowed"])
        self.assertTrue(allowed["readback_required"])

    def test_unknown_action_fails_closed(self):
        self.assertFalse(module.plan("surprise_action", True, "x", "y")["allowed"])


if __name__ == "__main__":
    unittest.main()
