"""Fail closed for stable releases unless the exact source candidate is accepted."""
import argparse
import json
import re
import subprocess
from pathlib import Path

REQUIRED = {"copilot_chat","cowork_install_share","github_copilot","website_research",
            "visual_quality","colleague_test","security","upgrade","privacy_terms",
            "distribution_rights","scope_acceptance"}


def validate(record, version, changed_paths):
    if record.get("schema_version")!=1 or record.get("status")!="approved":
        raise ValueError("Stable release acceptance is pending")
    if record.get("version")!=version:
        raise ValueError("Acceptance version mismatch")
    if not re.fullmatch(r"[0-9a-f]{40}",record.get("candidate_commit","")):
        raise ValueError("Exact accepted candidate commit required")
    if set(changed_paths)-{"docs/release-approval.json"}:
        raise ValueError("Source changed after acceptance")
    if not isinstance(record.get("approved_by"),str) or not record["approved_by"].strip():
        raise ValueError("Approver required")
    scope=record.get("scope")
    if scope not in ("offline_first","native_sales"):
        raise ValueError("Explicit accepted scope required")
    checks=record.get("checks",{})
    required=REQUIRED|({"two_tenant_native_sales"} if scope=="native_sales" else set())
    if any(checks.get(c)!="pass" for c in required):
        raise ValueError("Acceptance checks incomplete")
    return True


def check(version):
    path=Path("docs/release-approval.json")
    record=json.loads(path.read_text(encoding="utf-8"))
    commit=record.get("candidate_commit","")
    if not isinstance(commit,str) or not re.fullmatch(r"[0-9a-f]{40}",commit):
        raise ValueError("Accepted candidate commit required")
    subprocess.run(["git","merge-base","--is-ancestor",commit,"HEAD"],check=True)
    changes=subprocess.run(["git","diff","--name-only",commit,"HEAD","--"],
                           check=True,capture_output=True,text=True).stdout.splitlines()
    validate(record,version,changes)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version",required=True)
    args=parser.parse_args()
    check(args.version)
    print("Recorded acceptance matches release source; not an independent live-test attestation.")
