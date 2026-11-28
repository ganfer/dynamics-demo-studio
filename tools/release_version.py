"""Resolve a monotonic release version from GitHub tag/release metadata."""
import argparse
import json
import os
import re
from pathlib import Path

VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")

def parse(value):
    if not isinstance(value, str) or not VERSION.fullmatch(value):
        raise ValueError("Expected MAJOR.MINOR.PATCH without leading zeros")
    return tuple(map(int, value.split(".")))

def format_version(value):
    return ".".join(map(str, value))

def version_tag(tag):
    if isinstance(tag, str) and tag.startswith("v") and VERSION.fullmatch(tag[1:]):
        return parse(tag[1:])
    return None

def resolve(baseline, tags, releases, sha, requested="", stable=False):
    floor = parse(baseline)
    by_tag = {t["name"]: t["commit"]["sha"] for t in tags if version_tag(t["name"]) is not None}
    by_release = {r["tag_name"]: r for r in releases if version_tag(r["tag_name"]) is not None}
    reserved = set(by_tag) | set(by_release)
    highest = max([floor] + [version_tag(t) for t in reserved])
    published = {t:r for t,r in by_release.items() if not r["draft"] and t in by_tag}
    same = [t for t in published if by_tag[t] == sha]
    if requested:
        selected = parse(requested)
        tag = "v" + requested
        if tag in published and by_tag[tag] == sha:
            return {"version": requested, "skip": True, "prerelease": published[tag]["prerelease"]}
        if selected <= highest:
            raise ValueError("Explicit version must be higher than every reserved version and the baseline")
    else:
        if stable:
            raise ValueError("Stable promotion requires an explicit version")
        if same:
            tag = max(same, key=version_tag)
            return {"version": tag[1:], "skip": True, "prerelease": published[tag]["prerelease"]}
        if any(r["draft"] and (r.get("target_commitish") == sha or by_tag.get(t) == sha)
               for t,r in by_release.items()):
            raise ValueError("A draft release already exists for this commit; inspect it before retrying")
        if any(commit == sha and tag not in published for tag,commit in by_tag.items()):
            raise ValueError("An unpublished version tag already points to this commit; inspect it")
        selected = (highest[0], highest[1], highest[2]+1)
    if stable and selected[0] == 0:
        raise ValueError("0.x releases are always prereleases")
    previous = max(published, key=version_tag) if published else ""
    inherit_stable = (not requested and previous and version_tag(previous)[0] == selected[0]
                      and not published[previous]["prerelease"])
    return {"version": format_version(selected), "skip": False,
            "prerelease": not (selected[0] > 0 and (stable or inherit_stable)),
            "previous_tag": previous}

def load_pages(path):
    pages = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(pages, list) or any(not isinstance(page, list) for page in pages):
        raise ValueError("Expected paginated API arrays")
    return [entry for page in pages for entry in page]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tags", required=True)
    p.add_argument("--releases", required=True)
    p.add_argument("--baseline", required=True)
    p.add_argument("--sha", required=True)
    p.add_argument("--requested", default="")
    p.add_argument("--stable", choices=("true","false"), default="false")
    a = p.parse_args()
    result = resolve(a.baseline, load_pages(a.tags), load_pages(a.releases),
                     a.sha, a.requested, a.stable == "true")
    print(json.dumps(result))
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
        for key, value in result.items():
            f.write(f"{key}={str(value).lower() if isinstance(value, bool) else value}\n")

if __name__ == "__main__":
    main()
