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

    def test_installation_archives_include_license(self):
        import tempfile
        from unittest.mock import patch
        from zipfile import ZipFile
        expected = (ROOT / "LICENSE").read_bytes()
        self.assertIn(b"MIT License", expected)
        with tempfile.TemporaryDirectory() as directory, patch.object(PACKAGE, "DIST", Path(directory)):
            PACKAGE.build()
            for name in ("dynamics-demo-skill.zip", "dynamics-demo-plugin.zip"):
                with ZipFile(Path(directory) / name) as z:
                    prefix = "skills/dynamics-demo/" if name == "dynamics-demo-plugin.zip" else ""
                    self.assertEqual(z.read(prefix + "LICENSE.txt"), expected)
                    self.assertNotIn(prefix + "LICENSE", z.namelist())
                    for entry in z.infolist():
                        if not entry.is_dir() and entry.filename.startswith(prefix):
                            self.assertIn(Path(entry.filename).suffix.lower(), PACKAGE.SKILL_EXTENSIONS)

    def test_extensionless_skill_resources_rejected(self):
        import tempfile
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as directory, patch.object(PACKAGE, "DIST", Path(directory)):
            with patch.object(PACKAGE, "PACKAGE_FILES", PACKAGE.PACKAGE_FILES + ("LICENSE",)):
                with self.assertRaisesRegex(ValueError, "Unsupported Copilot skill file extension"):
                    PACKAGE.build()
            self.assertFalse((Path(directory) / "dynamics-demo-plugin.zip").exists())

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

    def test_openai_package(self):
        import tempfile
        from unittest.mock import patch
        from zipfile import ZipFile
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            for name in ("first", "second"):
                with patch.object(PACKAGE, "DIST", base / name):
                    PACKAGE.build("0.9.42")
            name = "dynamics-demo-openai-plugin.zip"
            self.assertEqual((base / "first" / name).read_bytes(), (base / "second" / name).read_bytes())
            with ZipFile(base / "first" / name) as z:
                self.assertIsNone(z.testzip())
                manifest = json.loads(z.read("plugin.json"))
                self.assertEqual(manifest["$schema"], "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json")
                self.assertEqual(manifest["name"], "dynamics-demo-studio")
                self.assertEqual(manifest["version"], "0.9.42")
                prefix = "skills/dynamics-demo/"
                skill = z.read(prefix + "SKILL.md").decode()
                self.assertIn("Dynamics Demo Studio — 0.9.42", skill)
                self.assertIn("offline preparation only", skill)
                self.assertNotIn("@VERSION@", skill)
                self.assertEqual(set(z.namelist()), {"plugin.json", prefix + "LICENSE.txt"} |
                                 {prefix + item for item in PACKAGE.PACKAGE_FILES})
                self.assertNotIn("mcp.json", z.namelist())

    def test_canonical_repository_references(self):
        import subprocess
        canonical = "https://github.com/ganfer/dynamics-demo-studio"
        manifest = json.loads((ROOT / "packaging/manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["id"], "8fe366a0-0811-53bf-be65-618e35da8206")
        self.assertEqual(manifest["developer"]["websiteUrl"], canonical)
        self.assertEqual(manifest["developer"]["privacyUrl"], canonical + "/blob/main/docs/PRIVACY.md")
        self.assertEqual(manifest["developer"]["termsOfUseUrl"], canonical + "/blob/main/docs/TERMS.md")
        # Check tracked text only; never scan generated packages, binary assets or Git history.
        tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode("utf-8").split("\0")
        retired = "dynamics-demo-" + "harness"
        for name in tracked:
            if not name:
                continue
            path = ROOT / name
            if path.suffix.lower() in {".png", ".webp", ".jpg", ".jpeg", ".gif", ".zip"}:
                continue
            with self.subTest(path=name):
                self.assertNotIn(retired, path.read_text(encoding="utf-8").lower())
