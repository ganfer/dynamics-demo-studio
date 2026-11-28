import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from release_assets import generate, sha256

class ReleaseAssetsTests(unittest.TestCase):
    def test_metadata_and_inventory(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for name in ("dynamics-demo-plugin", "dynamics-demo-skill", "demo-studio-example"):
                (root / (name+"-v0.8.2.zip")).write_bytes(name.encode())
            result = generate(root, "0.8.2", "example/repo", "abc", "123", "1",
                              True, "v0.8.1", "abc fix: example", "2026-11-28T00:00:00Z")
            self.assertEqual(result["version"], "0.8.2")
            self.assertEqual(len(result["archives"]), 3)
            for a in result["archives"]:
                self.assertEqual(a["sha256"], sha256(root/a["name"]))
            spdx = json.loads((root/"sbom.spdx.json").read_text())
            self.assertEqual(len(spdx["packages"]), 3)
            self.assertEqual([p["licenseDeclared"] for p in spdx["packages"]],
                             ["MIT", "MIT", "NOASSERTION"])
            self.assertIn("abc fix: example", (root/"CHANGELOG.md").read_text())
    def test_missing_assets_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                generate(d, "0.8.2", "example/repo", "abc", "123", "1", True, "", "")
