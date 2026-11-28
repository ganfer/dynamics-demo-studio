"""Build only reviewed static website files; resolve actual published release assets offline."""
import argparse
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/ganfer/dynamics-demo-studio"
TAG = re.compile(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
FILES = ("styles.css", "app.js")
ASSETS = {
    "SKILL": "dynamics-demo-skill",
    "PLUGIN": "dynamics-demo-plugin",
    "EXAMPLE": "demo-studio-example",
}


def release_context(releases):
    if not isinstance(releases, list):
        raise ValueError("Expected GitHub releases list")
    candidates = []
    for row in releases:
        if not isinstance(row, dict) or row.get("draft") is not False:
            continue
        tag = row.get("tag_name", "")
        match = TAG.fullmatch(tag) if isinstance(tag, str) else None
        if not match or not isinstance(row.get("prerelease"), bool):
            continue
        assets = {a.get("name") for a in row.get("assets", []) if isinstance(a, dict)
                  and a.get("state") == "uploaded" and type(a.get("size")) is int and a["size"] > 0}
        required = {f"{prefix}-{tag}.zip" for prefix in ASSETS.values()} | {"SHA256SUMS.txt"}
        if required <= assets:
            candidates.append((tuple(map(int, match.groups())), row))
    if not candidates:
        return {"VERSION": "Version unavailable", "CHANNEL": "Release listing",
                "RELEASE_NOTE": "Open GitHub Releases to select an available package.",
                "RELEASE_URL": REPO + "/releases",
                **{k + suffix: REPO + "/releases" if suffix == "_URL" else "Browse releases"
                   for k in ASSETS for suffix in ("_URL", "_LABEL")}}
    _, row = max(candidates, key=lambda pair: pair[0])
    tag = row["tag_name"]
    context = {"VERSION": tag, "CHANNEL": "Pre-release / pilot" if row["prerelease"] else "Stable release",
               "RELEASE_NOTE": "The newest complete published release is shown here, including pre-releases.",
               "RELEASE_URL": REPO + "/releases/tag/" + quote(tag)}
    for key, prefix in ASSETS.items():
        name = f"{prefix}-{tag}.zip"
        # Construct canonical URLs; do not trust arbitrary asset URLs from API responses.
        context[key + "_URL"] = REPO + "/releases/download/" + quote(tag) + "/" + quote(name)
        context[key + "_LABEL"] = "Download " + tag
    return context


def load_pages(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list) or any(not isinstance(p, list) for p in data):
        raise ValueError("Expected paginated GitHub API arrays")
    return [row for page in data for row in page]


def build(out, releases):
    out = Path(out)
    context = release_context(releases)
    template = (ROOT / "site/index.html").read_text(encoding="utf-8")
    placeholders = set(re.findall(r"@@([A-Z_]+)@@", template))
    if placeholders != set(context):
        raise ValueError("Unexpected or missing site template placeholders")
    rendered = re.sub(r"@@([A-Z_]+)@@", lambda m: html.escape(context[m[1]], quote=True), template)
    out.mkdir(parents=True, exist_ok=False)
    (out / "index.html").write_text(rendered, encoding="utf-8")
    for name in FILES:
        shutil.copyfile(ROOT / "site" / name, out / name)
    (out / "assets").mkdir()
    shutil.copyfile(ROOT / "docs/assets/copilot-preview-dark.webp", out / "assets/copilot-preview-dark.webp")
    (out / ".nojekyll").touch()
    return context


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--releases", type=Path, help="gh api --paginate --slurp JSON; omit for preview with release-list links")
    args = parser.parse_args()
    context = build(args.out, load_pages(args.releases) if args.releases else [])
    print("Website built:", context["VERSION"], context["CHANNEL"])


if __name__ == "__main__":
    main()
