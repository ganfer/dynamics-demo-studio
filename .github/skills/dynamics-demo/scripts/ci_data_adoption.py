"""Read-only CI Data adoption check for a preconfigured, isolated demo sandbox.

Host supplies verified contact receipts and actual profile lookup results.
No configuration changes, refresh invocation, network or token acquisition.
"""
import argparse
import json
import uuid
from pathlib import Path
from demo_session import verify as verify_bundle
from native_plan import validate_target, require, nonempty
from native_first import next_operation, rows


def assess(bundle, sealed, request, approved_digest, receipts, observation):
    session=verify_bundle(bundle)
    result=next_operation(sealed,bundle,request,approved_digest,receipts)
    require(result["status"] in {"partial","complete_supported_scope"},"Native batch must finish first")
    target=validate_target(request["target"])
    require(isinstance(observation,dict) and set(observation)=={"target","configured","evidence","profiles"},
            "Exact CI Data observation required")
    require(observation["target"]==target and nonempty(observation["evidence"]),"Wrong CI Data target or missing evidence")
    require(type(observation["configured"]) is bool,"Configuration status must be known")
    contacts={r["contact_id"]:r for r in rows(Path(bundle),"contacts")}
    require(bool(contacts),"Contact data required")
    expected={k:result["native_ids"].get("contact:"+k) for k in contacts}
    require(all(expected.values()),"All batch contacts must be verified")
    profiles=observation["profiles"]
    require(isinstance(profiles,list),"Profile observations required")
    if not observation["configured"]:
        require(not profiles,"No profile lookup on unconfigured environment")
        return {"status":"setup_required","batch_id":session["batch_id"],"expected":len(contacts),"verified":0}
    seen={}
    for item in profiles:
        require(isinstance(item,dict) and set(item)=={"source_id","contact_guid","profile_id","email","evidence"},
                "Exact profile observation required")
        key=item["source_id"]
        require(key in expected and key not in seen and item["contact_guid"]==expected[key] and
                nonempty(item["evidence"]),"Unexpected or duplicate source contact")
        require(item["email"]==contacts[key]["email"],"Profile email does not match synthetic contact")
        seen[key]=str(uuid.UUID(item["profile_id"]))
    require(len(set(seen.values()))==len(seen),"Unexpected profile merge")
    return {"status":"verified" if len(seen)==len(expected) else "pending_refresh_or_lookup",
            "batch_id":session["batch_id"],"expected":len(expected),"verified":len(seen),
            "missing_source_ids":sorted(set(expected)-set(seen)),"configuration_created":False,
            "refresh_triggered":False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("bundle","sealed","request","receipts","observation"):
        p.add_argument("--"+key,required=True,type=Path)
    p.add_argument("--approved-digest",required=True)
    a=p.parse_args()
    def read(path): return json.loads(path.read_text(encoding="utf-8"))
    print(json.dumps(assess(a.bundle,read(a.sealed),read(a.request),a.approved_digest,
                            read(a.receipts),read(a.observation)),indent=2))


if __name__=="__main__":
    main()
