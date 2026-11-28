"""Offline plan integrity helper; never calls a connector or authorizes a write."""
import argparse
import hashlib
import json
import re
import uuid
from pathlib import Path
from urllib.parse import urlsplit

KINDS = {"account", "contact", "open_opportunity", "email_draft", "segment_draft", "journey_draft"}
DATA_KINDS = {"account", "contact", "open_opportunity"}
KEY = re.compile(r"[A-Za-z0-9_.:-]{1,128}")

def nonempty(value):
    return isinstance(value, str) and bool(value.strip())

def require(condition, message):
    if not condition:
        raise ValueError(message)

def validate_target(target):
    require(isinstance(target, dict), "Target must be an object")
    for key in ("url", "environment_id", "organization_id", "tenant_id", "identity", "connection", "type", "evidence"):
        require(nonempty(target.get(key)), "Missing target " + key)
    url = urlsplit(target["url"])
    require(url.scheme == "https" and url.hostname and not url.username and not url.password
            and url.path in ("", "/") and not url.query and not url.fragment,
            "Exact HTTPS environment origin required")
    require(target["type"] == "Sandbox", "Verified Sandbox only")
    require(target.get("verified") is True, "Host verification required")
    # Evidence is provided by the host, not independently authenticated by this script.
    return target

def refs(value):
    if isinstance(value, dict):
        if "$ref" in value:
            require(set(value) == {"$ref"} and isinstance(value["$ref"], str), "Invalid GUID reference")
            yield value["$ref"]
        else:
            for item in value.values():
                yield from refs(item)
    elif isinstance(value, list):
        for item in value:
            yield from refs(item)

def validate(plan):
    require(isinstance(plan, dict), "Plan must be an object")
    require(plan.get("schema_version") == 1, "Unknown plan schema")
    validate_target(plan.get("target"))
    require(plan.get("isolated_confirmed") is True, "Isolation confirmation required")
    require(plan.get("draft_only") is True, "Draft-only required")
    require(nonempty(plan.get("batch_id")), "Batch ID required")
    uuid.UUID(plan["batch_id"])
    ops = plan.get("operations")
    require(isinstance(ops, list) and 1 <= len(ops) <= 100, "Use 1–100 operations per plan")
    seen = set()
    sources = set()
    for op in ops:
        require(isinstance(op, dict), "Operation must be an object")
        oid = op.get("id")
        require(isinstance(oid, str) and KEY.fullmatch(oid) and oid not in seen, "Invalid or duplicate operation ID")
        require(op.get("kind") in KINDS, "Unsupported native kind")
        require(op.get("effect") == "create_only" and op.get("draft_or_inactive") is True, "Create-only, non-live operations required")
        require(nonempty(op.get("tool")) and nonempty(op.get("capability_evidence")), "Actual host tool and evidence required")
        source = op.get("source")
        require(nonempty(source) and source not in sources, "Missing or duplicate source")
        args = op.get("arguments")
        require(isinstance(args, dict) and bool(args), "Reviewed tool arguments required")
        deps = op.get("depends_on")
        require(isinstance(deps, list) and all(isinstance(x, str) and x in seen for x in deps)
                and len(deps) == len(set(deps)), "Dependencies must be unique earlier operations")
        require(set(refs(args)) <= set(deps), "Undeclared GUID dependency")
        # These labels are advisory checks, not validation of an arbitrary connector schema.
        if op["kind"] == "contact":
            safety = op.get("contact_safety", {})
            require(isinstance(safety, dict) and safety.get("do_not_email") is True
                    and safety.get("do_not_bulk_email") is True, "Both contact opt-outs required")
            email = safety.get("email", "")
            require(isinstance(email, str) and email.lower().endswith("@example.invalid"),
                    "Reserved synthetic email required")
        seen.add(oid)
        sources.add(source)
    return plan

def digest(plan):
    validate(plan)
    return hashlib.sha256(json.dumps(plan, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()

def seal(plan):
    return {"plan": plan, "sha256": digest(plan)}

def verify(sealed, current_target, approved_digest):
    validate_target(current_target)
    plan = sealed["plan"]
    actual = digest(plan)
    require(actual == sealed.get("sha256") == approved_digest, "Plan changed or digest not approved")
    require(plan["target"] == current_target, "Target changed; rebuild and reapprove")
    return plan

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("seal")
    s.add_argument("--plan", required=True)
    s.add_argument("--out", required=True)
    v = sub.add_parser("verify")
    v.add_argument("--sealed", required=True)
    v.add_argument("--current-target", required=True)
    v.add_argument("--approved-digest", required=True)
    args = parser.parse_args()
    if args.command == "seal":
        result = seal(load(args.plan))
        with Path(args.out).open("x", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(result["sha256"])
    else:
        plan = verify(load(args.sealed), load(args.current_target), args.approved_digest)
        print(json.dumps({"batch_id": plan["batch_id"], "operations": len(plan["operations"]),
                          "status": "integrity_verified_not_authorized"}))

if __name__ == "__main__":
    main()
