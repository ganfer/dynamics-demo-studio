"""Generate release metadata, changelog and SPDX artifact inventory."""
import argparse
import hashlib
import json
import platform
import subprocess
import zlib
from datetime import datetime, timezone
from pathlib import Path

from release_version import parse


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generate(directory, version, repository, commit, run_id, attempt,
             prerelease, previous_tag, changes, created=None):
    parse(version)
    directory = Path(directory)
    names = [f"dynamics-demo-plugin-v{version}.zip",
             f"dynamics-demo-skill-v{version}.zip",
             f"demo-studio-example-v{version}.zip"]
    if sorted(p.name for p in directory.iterdir()) != sorted(names):
        raise ValueError("Expected exactly three release archives")
    created = created or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    hashes = {n: sha256(directory / n) for n in names}
    run_url = f"https://github.com/{repository}/actions/runs/{run_id}"
    metadata = {
        "schema_version": 1, "version": version, "tag": "v" + version,
        "repository": repository, "commit": commit,
        "workflow_run": run_url, "run_attempt": attempt,
        "created_utc": created, "prerelease": prerelease,
        "previous_tag": previous_tag or None,
        "toolchain": {"python": platform.python_version(),
                      "zlib": zlib.ZLIB_RUNTIME_VERSION},
        "archives": [{"name": n, "sha256": hashes[n], "bytes": (directory/n).stat().st_size}
                     for n in names],
        "runtime_third_party_python_dependencies": [],
        "reproducibility": "Installation ZIPs are deterministic with the same source, version and Python/zlib. The example contains a fresh synthetic batch ID.",
    }
    spdx = {
        "spdxVersion": "SPDX-2.3", "dataLicense": "CC0-1.0",
        "SPDXID": "SPDXRef-DOCUMENT", "name": "Dynamics Demo Studio " + version,
        "documentNamespace": f"https://github.com/{repository}/sbom/{version}/{commit}/{run_id}/{attempt}",
        "creationInfo": {"created": created, "creators": ["Tool: dynamics-demo-release-assets"]},
        "packages": [
            {"SPDXID": f"SPDXRef-Archive-{i}", "name": n, "versionInfo": version,
             "downloadLocation": "NOASSERTION", "filesAnalyzed": False,
             "licenseConcluded": "NOASSERTION",
             "licenseDeclared": "MIT" if n.startswith("dynamics-demo-") else "NOASSERTION",
             "copyrightText": "NOASSERTION", "checksums": [{"algorithm": "SHA256", "checksumValue": hashes[n]}]}
            for i, n in enumerate(names, 1)],
        "relationships": [
            {"spdxElementId": "SPDXRef-DOCUMENT", "relationshipType": "DESCRIBES",
             "relatedSpdxElement": f"SPDXRef-Archive-{i}"} for i in range(1, len(names)+1)],
        "documentComment": "Artifact-level inventory only; no third-party Python runtime requirements. Not a transitive build-tool SBOM or signed attestation.",
    }
    for name, obj in (("release-metadata.json", metadata), ("sbom.spdx.json", spdx)):
        (directory / name).write_text(json.dumps(obj, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    (directory / "CHANGELOG.md").write_text(
        f"# Dynamics Demo Studio v{version}\n\nSource: {commit}\n\n"
        f"Previous release: {previous_tag or 'none'}\n\n## Commits\n\n"
        + ("\n".join("- "+line for line in changes.splitlines()) or "- No new source commits.")+"\n",
        encoding="utf-8")
    return metadata


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("directory", "version", "repository", "commit", "run-id", "attempt"):
        p.add_argument("--"+key, required=True)
    p.add_argument("--previous-tag", default="")
    p.add_argument("--prerelease", choices=("true", "false"), required=True)
    a = p.parse_args()
    revision = f"{a.previous_tag}..{a.commit}" if a.previous_tag else a.commit
    changes = subprocess.run(["git", "log", "--format=%h %s", revision, "--"],
                             check=True, capture_output=True, text=True).stdout
    generate(a.directory, a.version, a.repository, a.commit, a.run_id,
             a.attempt, a.prerelease=="true", a.previous_tag, changes)

if __name__ == "__main__":
    main()
