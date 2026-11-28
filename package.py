"""Build portable skill and plugin archives from an explicit reviewed file list."""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
SKILL = ROOT / ".github/skills/dynamics-demo"
DIST = ROOT / "dist"
PACKAGE_FILES = (
    "SKILL.md",
    "references/administrator-guide.md",
    "references/branding.md",
    "references/campaign-config-example.json",
    "references/campaigns.md",
    "references/config-example.json",
    "references/context-example.json",
    "references/discovery.md",
    "references/email-config-example.json",
    "references/environment.md",
    "references/native-deployment.md",
    "references/native-plan-example.json",
    "references/onboarding.md",
    "references/permissions.md",
    "references/preflight-example.json",
    "references/provisioning.md",
    "references/rollback.md",
    "references/scenarios.md",
    "references/setup-customer-insights.md",
    "references/setup-dataverse.md",
    "references/troubleshooting.md",
    "scripts/build_demo.py",
    "scripts/generate.py",
    "scripts/native_plan.py",
    "scripts/preflight.py",
    "scripts/provisioning.py",
    "scripts/render_campaign.py",
    "scripts/render_emails.py",
    "scripts/rollback_plan.py",
    "scripts/validate.py",
)

def build(version=None):
    manifest = json.loads((ROOT / 'packaging/manifest.json').read_text(encoding='utf-8'))
    version = manifest['version'] if version is None else version
    if not re.fullmatch(r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)', version):
        raise ValueError('Expected MAJOR.MINOR.PATCH')
    manifest['version'] = version
    skill_text, count = re.subn(r'(?m)^# Dynamics Demo Studio — [0-9]+\.[0-9]+\.[0-9]+
    DIST.mkdir(exist_ok=True)
    for name in PACKAGE_FILES:
        if not (SKILL / name).is_file() or (SKILL / name).is_symlink():
            raise ValueError(f"Missing or unsafe package file: {name}")
    with ZipFile(DIST / "dynamics-demo-skill.zip", "w", ZIP_DEFLATED) as z:
        for name in PACKAGE_FILES:
            add_skill(z, name)
    with ZipFile(DIST / "dynamics-demo-plugin.zip", "w", ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
        for name in ("color.png", "outline.png"):
            z.write(ROOT / "packaging" / name, name)
        for name in PACKAGE_FILES:
            add_skill(z, name, "skills/dynamics-demo/")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", help="Override the development baseline for a release build")
    build(parser.parse_args().version)
, '# Dynamics Demo Studio — ' + version, (SKILL / 'SKILL.md').read_text(encoding='utf-8'))
    if count != 1:
        raise ValueError('Expected one versioned skill heading')
    def add_skill(z, name, prefix=''):
        if name == 'SKILL.md':
            z.writestr(prefix + name, skill_text)
        else:
            z.write(SKILL / name, prefix + name)
    DIST.mkdir(exist_ok=True)
    for name in PACKAGE_FILES:
        if not (SKILL / name).is_file() or (SKILL / name).is_symlink():
            raise ValueError(f"Missing or unsafe package file: {name}")
    with ZipFile(DIST / "dynamics-demo-skill.zip", "w", ZIP_DEFLATED) as z:
        for name in PACKAGE_FILES:
            z.write(SKILL / name, name)
    with ZipFile(DIST / "dynamics-demo-plugin.zip", "w", ZIP_DEFLATED) as z:
        for name in ("manifest.json", "color.png", "outline.png"):
            z.write(ROOT / "packaging" / name, name)
        for name in PACKAGE_FILES:
            z.write(SKILL / name, "skills/dynamics-demo/" + name)

if __name__ == "__main__":
    build()
