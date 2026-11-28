"""Prevent common documentation drift and accidental skill packaging changes."""
import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".github/skills/dynamics-demo"
SPEC = importlib.util.spec_from_file_location("demo_package", ROOT / "package.py")
PACKAGE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PACKAGE)

class RepositoryTests(unittest.TestCase):
    def test_version_agreement(self):
        version = json.loads((ROOT / "packaging/manifest.json").read_text())["version"]
        self.assertIn("Dynamics Demo Studio — " + version, (SKILL / "SKILL.md").read_text())
        self.assertIn("## [" + version + "]", (ROOT / "CHANGELOG.md").read_text())
    def test_local_adapters_are_outside_skill(self):
        for name in ("dataverse.py", "ci_drafts.py"):
            self.assertTrue((ROOT / "tools/local" / name).is_file())
            self.assertFalse((SKILL / "scripts" / name).exists())
    def test_allowlist_covers_reviewed_skill_source(self):
        actual = {p.relative_to(SKILL).as_posix() for p in SKILL.rglob("*")
                  if p.is_file() and p.suffix in (".md", ".json", ".py")
                  and "__pycache__" not in p.parts}
        self.assertEqual(actual, set(PACKAGE.PACKAGE_FILES))
    def test_relative_markdown_links(self):
        docs = list(ROOT.glob("*.md")) + list((ROOT / "docs").rglob("*.md"))
        docs += list(SKILL.rglob("*.md")) + list((ROOT / "tools/local").glob("*.md"))
        for doc in docs:
            for target in re.findall(r"\]\(([^)\s]+)\)", doc.read_text(encoding="utf-8")):
                if "://" in target or target.startswith(("#", "mailto:")):
                    continue
                relative = target.split("#", 1)[0]
                if relative:
                    with self.subTest(doc=doc.relative_to(ROOT), target=target):
                        self.assertTrue((doc.parent / relative).exists())

    def test_release_package_version_override(self):
        import tempfile
        from unittest.mock import patch
        from zipfile import ZipFile
        source_manifest = (ROOT / "packaging/manifest.json").read_bytes()
        source_skill = (SKILL / "SKILL.md").read_bytes()
        with tempfile.TemporaryDirectory() as directory, patch.object(PACKAGE, "DIST", Path(directory)):
            PACKAGE.build("0.9.42")
            with ZipFile(Path(directory) / "dynamics-demo-plugin.zip") as z:
                manifest = json.loads(z.read("manifest.json"))
                self.assertEqual(manifest["version"], "0.9.42")
                self.assertEqual(manifest["id"], json.loads(source_manifest)["id"])
                self.assertIn("Dynamics Demo Studio — 0.9.42", z.read("skills/dynamics-demo/SKILL.md").decode())
            with ZipFile(Path(directory) / "dynamics-demo-skill.zip") as z:
                self.assertIn("Dynamics Demo Studio — 0.9.42", z.read("SKILL.md").decode())
        self.assertEqual((ROOT / "packaging/manifest.json").read_bytes(), source_manifest)
        self.assertEqual((SKILL / "SKILL.md").read_bytes(), source_skill)

    def test_installation_archives_reproducible(self):
        import tempfile
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            with patch.object(PACKAGE, "DIST", base/"first"):
                PACKAGE.build("0.8.2")
            with patch.object(PACKAGE, "DIST", base/"second"):
                PACKAGE.build("0.8.2")
            for name in ("dynamics-demo-skill.zip", "dynamics-demo-plugin.zip"):
                self.assertEqual((base/"first"/name).read_bytes(), (base/"second"/name).read_bytes())
