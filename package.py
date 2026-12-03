"""Build portable skill and plugin archives from an explicit reviewed file list."""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
SKILL = ROOT / ".github/skills/dynamics-demo"
DIST = ROOT / "dist"
# Deliberately restrict shipped skill resources to our reviewed subset of
# Microsoft 365 Copilot-supported extensions. Extensionless LICENSE is rejected.
SKILL_EXTENSIONS = {".md", ".json", ".py", ".txt"}
LICENSE_NAME = "LICENSE.txt"
PACKAGE_FILES = (
    "SKILL.md",
    "schemas/data-v2.schema.json",
    "schemas/context-v1.schema.json",
    "schemas/campaign-v2.schema.json",
    "references/administrator-guide.md",
    "references/branding.md",
    "references/campaign-config-example.json",
    "references/campaigns.md",
    "references/config-example.json",
    "references/context-example.json",
    "references/discovery.md",
    "references/demo-session.md",
    "references/journeys-pilot.md",
    "references/native-emails.md",
    "references/native-first.md",
    "references/ci-data-adoption.md",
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
    "scripts/demo_guide.py",
    "scripts/demo_extensions.py",
    "scripts/demo_session.py",
    "scripts/deployment_journal.py",
    "scripts/input_checks.py",
    "scripts/generate.py",
    "scripts/native_plan.py",
    "scripts/journeys_pilot.py",
    "scripts/email_deployment.py",
    "scripts/native_first.py",
    "scripts/ci_data_adoption.py",
    "scripts/preflight.py",
    "scripts/provisioning.py",
    "scripts/render_campaign.py",
    "scripts/render_emails.py",
    "scripts/rollback_plan.py",
    "scripts/validate.py",
)

def build(version=None):
    manifest = json.loads((ROOT / "packaging/manifest.json").read_text(encoding="utf-8"))
    version = manifest["version"] if version is None else version
    if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", version):
        raise ValueError("Expected MAJOR.MINOR.PATCH")
    manifest["version"] = version
    skill_text, count = re.subn(
        r"(?m)^# Dynamics Demo Studio — [0-9]+\.[0-9]+\.[0-9]+$",
        "# Dynamics Demo Studio — " + version,
        (SKILL / "SKILL.md").read_text(encoding="utf-8"),
    )
    if count != 1:
        raise ValueError("Expected one versioned skill heading")

    def add_bytes(z, name, content):
        # Fixed ZIP metadata: no checkout mtime, owner or platform-specific permissions.
        info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
        info.create_system = 3
        info.external_attr = 0o100644 << 16
        z.writestr(info, content, compress_type=ZIP_DEFLATED, compresslevel=9)

    def add_resource(z, name, content, prefix=""):
        if Path(name).suffix.lower() not in SKILL_EXTENSIONS:
            raise ValueError(f"Unsupported Copilot skill file extension: {name}")
        add_bytes(z, prefix + name, content)

    def add_skill(z, name, prefix=""):
        if name == "SKILL.md":
            add_resource(z, name, skill_text.encode("utf-8"), prefix)
        else:
            add_resource(z, name, (SKILL / name).read_bytes(), prefix)

    license_path = ROOT / "LICENSE"
    if not license_path.is_file() or license_path.is_symlink():
        raise ValueError("Missing or unsafe LICENSE")
    license_bytes = license_path.read_bytes()
    DIST.mkdir(exist_ok=True)
    for name in PACKAGE_FILES:
        if Path(name).suffix.lower() not in SKILL_EXTENSIONS:
            raise ValueError(f"Unsupported Copilot skill file extension: {name}")
        if not (SKILL / name).is_file() or (SKILL / name).is_symlink():
            raise ValueError(f"Missing or unsafe package file: {name}")
    with ZipFile(DIST / "dynamics-demo-skill.zip", "w", ZIP_DEFLATED) as z:
        add_resource(z, LICENSE_NAME, license_bytes)
        for name in PACKAGE_FILES:
            add_skill(z, name)
    with ZipFile(DIST / "dynamics-demo-plugin.zip", "w", ZIP_DEFLATED) as z:
        add_resource(z, LICENSE_NAME, license_bytes, "skills/dynamics-demo/")
        add_bytes(z, "manifest.json", (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        for name in ("color.png", "outline.png"):
            add_bytes(z, name, (ROOT / "packaging" / name).read_bytes())
        for name in PACKAGE_FILES:
            add_skill(z, name, "skills/dynamics-demo/")

    # Separate OpenAI package: retain the reviewed resources, but use an
    # explicitly offline-only host entry point. Never bundle MCP credentials.
    openai_manifest = {
        "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
        "name": "dynamics-demo-studio",
        "version": version,
        "description": "Prepare customer-specific Dynamics 365 demos with synthetic data and branded marketing drafts.",
    }
    openai_skill = (ROOT / "packaging/openai/SKILL.md").read_text(encoding="utf-8")
    if openai_skill.count("@VERSION@") != 1:
        raise ValueError("Expected one OpenAI skill version placeholder")
    prefix = "skills/dynamics-demo/"
    with ZipFile(DIST / "dynamics-demo-openai-plugin.zip", "w", ZIP_DEFLATED) as z:
        add_bytes(z, "plugin.json", (json.dumps(openai_manifest, indent=2) + "\n").encode("utf-8"))
        add_resource(z, LICENSE_NAME, license_bytes, prefix)
        for name in PACKAGE_FILES:
            if name == "SKILL.md":
                add_resource(z, name, openai_skill.replace("@VERSION@", version).encode("utf-8"), prefix)
            else:
                add_skill(z, name, prefix)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", help="Override the development baseline for a release build")
    build(parser.parse_args().version)
