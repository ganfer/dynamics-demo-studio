"""Prepare exact marketing email draft requests for the official Cowork outreach skill.
No network, authentication, platform tool invocation, publication or delivery.
"""
import argparse
import hashlib
import json
import re
import uuid
from pathlib import Path
from urllib.parse import urlsplit
from demo_session import verify as verify_bundle
from native_plan import validate_target, require, nonempty
from journeys_pilot import digest, seal, timestamp, guid
from datetime import datetime, timezone, timedelta
from render_emails import render


def asset_inventory(bundle):
    """Read-only upload handoff for approved bundle images, never an upload."""
    root = Path(bundle)
    session = verify_bundle(root)
    require(json.loads((root/"bundle-manifest.json").read_text())["synthetic"] is True,
            "Synthetic bundle required")
    result=[]
    for p in sorted((root/"campaign/emails/assets").glob("*")):
        require(p.is_file() and not p.is_symlink(), "Unsafe asset")
        raw=p.read_bytes()
        suffix=p.suffix.lower()
        signatures={".png":(b"\x89PNG\r\n\x1a\n",),".jpg":(b"\xff\xd8\xff",),
                    ".jpeg":(b"\xff\xd8\xff",),".gif":(b"GIF87a",b"GIF89a")}
        require(suffix in signatures and raw.startswith(signatures[suffix])
                and 0<len(raw)<=5_000_000, "Unsupported image or size")
        result.append({"filename":p.name,"sha256":hashlib.sha256(raw).hexdigest(),
                       "bytes":len(raw),"suggested_name":"DEMO-"+uuid.UUID(session["batch_id"]).hex[:12]+"-"+p.name})
    return {"batch_id":session["batch_id"],"assets":result,"upload_authorized":False,
            "public_hosting_review_required":True,"automatic_upload":False}


def plan(bundle, request):
    root = Path(bundle)
    session = verify_bundle(root)
    require(json.loads((root/"bundle-manifest.json").read_text())["synthetic"] is True,
            "Synthetic bundle required")
    required_keys={"target","message_ids","outreach_skill","evidence"}
    require(isinstance(request,dict) and set(request) in (required_keys,required_keys|{"asset_bindings"}),
            "Invalid email request")
    target = validate_target(request["target"])
    require(nonempty(request["outreach_skill"]), "Actual official Customer Outreach skill required")
    evidence = request["evidence"]
    required = {"same_connector_target", "isolated", "draft_only_supported", "scoped_permissions",
                "readback_supported", "names_unused"}
    require(isinstance(evidence, dict) and set(evidence) == required and
            all(nonempty(x) for x in evidence.values()), "Verified host evidence required")
    ids = request["message_ids"]
    require(isinstance(ids, list) and 1 <= len(ids) <= 20 and
            all(isinstance(x,str) and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}",x) for x in ids)
            and len(ids) == len(set(ids)), "Select 1–20 distinct email source IDs")
    config = json.loads((root/"session-inputs/campaign-config.json").read_text(encoding="utf-8"))
    manifest = json.loads((root/"campaign/emails/email-manifest.json").read_text(encoding="utf-8"))
    messages = {m["id"]:m for m in config["messages"]}
    reviewed = {m["id"]:m for m in manifest}
    batch = uuid.UUID(session["batch_id"])
    bindings=request.get("asset_bindings",{})
    require(isinstance(bindings,dict),"Asset bindings must be an object")
    inventory=asset_inventory(root)
    allowed={a["filename"]:a["sha256"] for a in inventory["assets"]}
    require(set(bindings)<=set(allowed),"Unknown approved image")
    urls={}
    asset_ids=set()
    for name,binding in bindings.items():
        require(isinstance(binding,dict) and set(binding)==
                {"url","sha256","evidence","target","asset_id","public_hosting_approved","rights_approved"}
                and binding["sha256"]==allowed[name] and binding["target"]==target
                and binding["public_hosting_approved"] is True and binding["rights_approved"] is True
                and nonempty(binding["evidence"]),"Asset readback must match approved bytes, rights and target")
        asset_id=guid(binding["asset_id"])
        require(asset_id not in asset_ids,"Duplicate asset identity")
        asset_ids.add(asset_id)
        u=urlsplit(binding["url"])
        require(u.scheme=="https" and u.hostname and not u.username and not u.password and not u.fragment
                and not any(c in binding["url"] for c in '<>"\' \r\n\t'),"HTTPS native asset URL required")
        urls[name]=binding["url"].replace("&","&amp;")
    operations = []
    for key in ids:
        require(key in messages and key in reviewed, "Unknown email source")
        m, item = messages[key], reviewed[key]
        require(item["status"] == "draft_only" and m["subject"] == item["subject"]
                and m["preheader"] == item["preheader"], "Email source mismatch")
        # Use only separately reviewed native asset URLs; local preview paths never enter native HTML.
        logo=next((urls[n] for n in urls if n.startswith("logo.")),None)
        hero=next((urls[n] for n in urls if n.startswith(key+"-hero.")),None)
        body = render(config["brand"],m,logo,hero)
        missing_images=bool(config["brand"].get("logo") and not logo or m.get("hero") and not hero)
        require(len(body.encode("utf-8")) < 128*1024, "Email too large")
        operations.append({"source_id":key, "name":f"[DEMO {batch.hex[:12]}] {key}",
                           "subject":m["subject"], "preheader":m["preheader"], "html":body,
                           "image_fallback":missing_images, "effect":"create_new_marketing_email_draft",
                           "publish":False,"send":False})
    return {"schema_version":1,"mode":"cowork_outreach_email_drafts",
            "target":target,"batch_id":str(batch),
            "bundle_sha256":hashlib.sha256((root/"bundle-integrity.json").read_bytes()).hexdigest(),
            "request":request,"operations":operations,"automatic_publish":False,"automatic_send":False}


def verify(sealed, bundle, request, approved_digest):
    result = plan(bundle,request)
    require(seal(result)==sealed and sealed["sha256"]==approved_digest,
            "Email plan, target, bundle or approval changed")
    return result


def readiness(sealed, bundle, request, approved_digest, observations, now=None):
    """Classify normalized actual read-only email validation results; no activation."""
    approved=verify(sealed,bundle,request,approved_digest)
    now=now or datetime.now(timezone.utc)
    require(isinstance(observations,list),"Email validation observations required")
    expected={op["source_id"]:op for op in approved["operations"]}
    seen={}
    used=set()
    for o in observations:
        require(isinstance(o,dict) and set(o)==
                {"source_id","target","record_id","etag","native_status","content_matches",
                 "validation_status","validation_source","observed_at","findings"},
                "Exact normalized email observation required")
        key=o["source_id"]
        require(key in expected and key not in seen and o["target"]==approved["target"],
                "Unexpected email or target")
        record=guid(o["record_id"])
        require(record not in used and nonempty(o["etag"]),"Duplicate identity or missing version")
        used.add(record)
        require(o["native_status"]=="Draft" and o["content_matches"] is True,
                "Actual approved draft readback required")
        require(now-timedelta(minutes=15)<=timestamp(o["observed_at"])<=now,
                "Stale or future validation")
        require(o["validation_status"] in ("pass","fail","unknown") and nonempty(o["validation_source"]),
                "Actual read-only validation evidence required")
        findings=o["findings"]
        require(isinstance(findings,list) and all(isinstance(f,dict) and set(f)=={"level","message"}
                and f["level"] in ("error","warning","unknown") and nonempty(f["message"])
                for f in findings),"Normalize all validation findings")
        status="validated" if o["validation_status"]=="pass" and not findings else "blocked"
        seen[key]={"source_id":key,"record_id":record,"etag":o["etag"],"status":status,"findings":findings}
    items=[seen.get(key,{"source_id":key,"status":"not_tested"}) for key in expected]
    return {"batch_id":approved["batch_id"],"plan_sha256":approved_digest,"emails":items,
            "status":"validated_drafts" if all(i["status"]=="validated" for i in items) else "incomplete",
            "write_authorized":False,"automatic_publish":False,"automatic_send":False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("plan","verify","asset-inventory","readiness"))
    p.add_argument("--bundle",required=True,type=Path)
    p.add_argument("--request",type=Path)
    p.add_argument("--observations",type=Path)
    p.add_argument("--sealed",type=Path)
    p.add_argument("--approved-digest")
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    if a.mode=="asset-inventory":
        result=asset_inventory(a.bundle)
    else:
        require(a.request,"Request required")
        request=json.loads(a.request.read_text(encoding="utf-8"))
        if a.mode in ("verify","readiness"):
            require(a.sealed and a.approved_digest,"Approved plan required")
            sealed=json.loads(a.sealed.read_text(encoding="utf-8"))
            if a.mode=="readiness":
                require(a.observations,"Actual observations required")
                result=readiness(sealed,a.bundle,request,a.approved_digest,
                                 json.loads(a.observations.read_text(encoding="utf-8")))
            else:
                result=verify(sealed,a.bundle,request,a.approved_digest)
        else:
            result=seal(plan(a.bundle,request))
    data=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if a.out:
        with a.out.open("x",encoding="utf-8") as f:
            f.write(data)
    else:
        print(data)


if __name__=="__main__":
    main()
