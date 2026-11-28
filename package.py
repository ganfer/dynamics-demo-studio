"""Build portable skill and plugin archives from an explicit reviewed file list."""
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

def build():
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
