"""Create and extend an exact-plan receipt journal; never execute host operations."""
import argparse
import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from native_plan import verify

def initialize(sealed,target,approved_digest):
    plan=verify(sealed,target,approved_digest)
    return {"schema_version":1,"batch_id":plan["batch_id"],"plan_sha256":approved_digest,
            "target":target,"receipts":[]}

def append(journal,sealed,target,approved_digest,receipt):
    plan=verify(sealed,target,approved_digest)
    initial=initialize(sealed,target,approved_digest)
    if any(journal.get(k)!=v for k,v in initial.items() if k!="receipts"):
        raise ValueError("Journal identity mismatch")
    receipts=journal["receipts"]
    if not isinstance(receipts,list) or len(receipts)>=len(plan["operations"]):
        raise ValueError("Invalid or completed journal")
    if any(r.get("status")!="created_verified" for r in receipts):
        raise ValueError("Previous operation is unresolved; reconcile manually, no automatic resume")
    if [r.get("operation_id") for r in receipts]!=[o["id"] for o in plan["operations"][:len(receipts)]]:
        raise ValueError("Journal order mismatch")
    op=plan["operations"][len(receipts)]
    if receipt.get("operation_id")!=op["id"]:
        raise ValueError("Unexpected receipt operation")
    status=receipt.get("status")
    if status not in ("created_verified","not_created_verified","unknown"):
        raise ValueError("Invalid receipt status")
    evidence=receipt.get("evidence")
    if not isinstance(evidence,str) or not evidence.strip() or len(evidence)>1000:
        raise ValueError("Provide a concise sanitized readback evidence description")
    result={"operation_id":op["id"],"status":status,"evidence":evidence,
            "timestamp":datetime.now(timezone.utc).isoformat()}
    if status=="created_verified":
        rid=str(uuid.UUID(receipt["record_id"]))
        etag=receipt.get("etag")
        if not isinstance(etag,str) or not etag.strip():
            raise ValueError("Actual ETag required for verified cleanup eligibility")
        if any(r.get("record_id")==rid for r in receipts):
            raise ValueError("Duplicate record GUID")
        result.update(record_id=rid,etag=etag)
    return dict(journal,receipts=receipts+[result])

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sealed",required=True); p.add_argument("--target",required=True)
    p.add_argument("--approved-digest",required=True); p.add_argument("--out",required=True)
    p.add_argument("--journal"); p.add_argument("--receipt")
    a=p.parse_args()
    sealed,target=load(a.sealed),load(a.target)
    if bool(a.journal)!=bool(a.receipt):
        raise ValueError("Provide both journal and receipt, or neither")
    result=append(load(a.journal),sealed,target,a.approved_digest,load(a.receipt)) if a.journal else initialize(sealed,target,a.approved_digest)
    # New immutable snapshot per receipt, never overwrite an existing journal.
    with Path(a.out).open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2); f.flush(); os.fsync(f.fileno())
if __name__=="__main__":
    main()
