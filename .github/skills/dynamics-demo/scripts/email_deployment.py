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
from journeys_pilot import digest, seal
from render_emails import render


def plan(bundle, request):
    root = Path(bundle)
    session = verify_bundle(root)
    require(json.loads((root/"bundle-manifest.json").read_text())["synthetic"] is True,
            "Synthetic bundle required")
    require(isinstance(request, dict) and set(request) ==
            {"target", "message_ids", "outreach_skill", "evidence"} or
            isinstance(request,dict) and set(request)=={"target","message_ids","outreach_skill","evidence","asset_bindings"}, "Invalid email request")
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
    allowed={}
    for p in (root/"campaign/emails/assets").glob("*"):
        if p.is_file(): allowed[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
    require(set(bindings)<=set(allowed),"Unknown approved image")
    urls={}
    for name,binding in bindings.items():
        require(isinstance(binding,dict) and set(binding)=={"url","sha256","evidence","target"}
                and binding["sha256"]==allowed[name] and binding["target"]==target
                and nonempty(binding["evidence"]),"Asset readback must match approved bytes and target")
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
        # Relative preview images are not tenant assets. Preserve colors and copy, use text logo.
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


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("plan","verify"))
    p.add_argument("--bundle",required=True,type=Path)
    p.add_argument("--request",required=True,type=Path)
    p.add_argument("--sealed",type=Path)
    p.add_argument("--approved-digest")
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    request=json.loads(a.request.read_text(encoding="utf-8"))
    if a.mode=="verify":
        require(a.sealed and a.approved_digest,"Approved plan required")
        result=verify(json.loads(a.sealed.read_text(encoding="utf-8")),a.bundle,request,a.approved_digest)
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
