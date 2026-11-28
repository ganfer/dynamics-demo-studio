"""Plan conservative cleanup from sealed creation plan and confirmed receipts.
No network, deletion or authorization; fresh host evidence is mandatory.
"""
import argparse
import hashlib
import json
import uuid
from pathlib import Path
from native_plan import verify

TABLES = {"account":"account","contact":"contact","open_opportunity":"opportunity"}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def hash_object(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",",":"),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()

def plan_cleanup(sealed, creation_digest, target, journal, observations):
    plan = verify(sealed, target, creation_digest)
    require(journal.get("batch_id") == plan["batch_id"] and journal.get("plan_sha256") == creation_digest
            and journal.get("target") == target, "Journal does not match creation plan and target")
    receipts = journal.get("receipts")
    require(isinstance(receipts, list), "Receipt list required")
    ops = {op["id"]:op for op in plan["operations"]}
    indexed = {}
    used = set()
    for r in receipts:
        oid = r.get("operation_id")
        require(oid in ops and oid not in indexed, "Unknown or duplicate receipt")
        require(r.get("status") in ("created_verified","not_created_verified"), "Unresolved operation; reconcile first")
        require(isinstance(r.get("evidence"),str) and r["evidence"].strip(), "Missing receipt evidence")
        if r["status"] == "created_verified":
            rid = str(uuid.UUID(r["record_id"]))
            require(rid not in used and isinstance(r.get("etag"),str) and r["etag"].strip(),
                    "Duplicate record ID or missing creation readback version")
            used.add(rid)
        indexed[oid] = r
    require(set(indexed) == set(ops), "Incomplete receipts; reconcile all operations")
    created = {k for k,v in indexed.items() if v["status"] == "created_verified"}
    require(isinstance(observations,dict) and set(observations) == created, "Fresh observations required for every created record")
    candidates, blockers = [], []
    for op in reversed(plan["operations"]):
        oid = op["id"]
        if oid not in created:
            continue
        r, o = indexed[oid], observations[oid]
        table = TABLES.get(op["kind"])
        reasons = []
        if table is None:
            reasons.append("unsupported_native_cleanup_kind")
        if not isinstance(o,dict) or o.get("target") != target or o.get("record_id") != r["record_id"]:
            raise ValueError("Observation target or record mismatch")
        if o.get("etag") != r["etag"]:
            reasons.append("record_changed_or_version_unknown")
        if o.get("ownership_verified") is not True or not o.get("evidence"):
            reasons.append("ownership_not_verified")
        if o.get("external_dependencies_absent") is not True or o.get("cascade_safe") is not True:
            reasons.append("dependencies_or_cascade_unverified")
        if o.get("delete_side_effects_reviewed") is not True:
            reasons.append("delete_side_effects_unverified")
        if o.get("table") != table:
            reasons.append("table_not_verified")
        if reasons:
            blockers.append({"operation_id":oid,"reasons":reasons})
        else:
            candidates.append({"operation_id":oid,"table":table,"record_id":r["record_id"],
                               "if_match":r["etag"]})
    # Entire batch is blocked if any member is unsafe; never delete parents behind blocked children.
    payload = {"schema_version":1,"batch_id":plan["batch_id"],"target":target,
               "creation_plan_sha256":creation_digest,"status":"blocked" if blockers else "review_required",
               "candidates": [] if blockers else candidates,"blockers":blockers,
               "write_authorized":False,"requires_separate_approval":True}
    return {"cleanup":payload,"sha256":hash_object(payload)}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("sealed","creation-digest","target","journal","observations","out"):
        p.add_argument("--"+name,required=True)
    a = p.parse_args()
    def load(path):
        return json.loads(Path(path).read_text(encoding="utf-8"))
    result = plan_cleanup(load(a.sealed), a.creation_digest, load(a.target),
                          load(a.journal), load(a.observations))
    with Path(a.out).open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2)
    print(result["sha256"])

if __name__ == "__main__":
    main()
