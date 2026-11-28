"""Native-first dependency planner, documented static segment payloads and receipt gate.

Offline orchestration helper. Does not authenticate evidence or invoke host tools.
"""
import argparse
import csv
import hashlib
import json
import uuid
from pathlib import Path
from demo_session import verify as verify_bundle
from native_plan import validate_target, require, nonempty
from validate import validate as validate_data
from journeys_pilot import seal, timestamp
from datetime import datetime, timezone, timedelta
from render_campaign import validate as validate_campaign

ROUTES = {
    "account": "sales_create", "contact": "sales_create", "opportunity": "sales_create",
    "email": "outreach_email_draft", "definition": "segment_create",
    "segment": "segment_create", "members": "segment_members", "journey": "outreach_journey_draft"
}
CAPABILITIES = set(ROUTES.values())
CREATE = {"account", "contact", "opportunity", "email", "definition", "segment", "journey"}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def rows(root, table):
    with (root/"data"/(table+".csv")).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def email_refs(steps):
    result = set()
    for step in steps:
        if step["type"] == "email":
            result.add(step["messageId"])
        elif step["type"] == "condition":
            if "rule" in step: result.add(step["rule"]["messageId"])
            result.update(email_refs(step["yes"]))
            result.update(email_refs(step["no"]))
        elif step["type"] == "ab-test":
            result.update((step["variantA"],step["variantB"]))
    return result


def bind_steps(steps):
    result=[]
    for step in steps:
        s=dict(step)
        if s["type"]=="email":
            s["messageId"]={"$ref":"email:"+s["messageId"]}
        elif s["type"]=="condition":
            if "rule" in s:
                s["rule"]=dict(s["rule"],messageId={"$ref":"email:"+s["rule"]["messageId"]})
            s["yes"]=bind_steps(s["yes"])
            s["no"]=bind_steps(s["no"])
        elif s["type"]=="ab-test":
            for k in ("variantA","variantB"): s[k]={"$ref":"email:"+s[k]}
        result.append(s)
    return result


def plan(bundle, request):
    root = Path(bundle)
    session = verify_bundle(root)
    require(read_json(root/"bundle-manifest.json")["synthetic"] is True,"Synthetic bundle required")
    require(isinstance(request,dict) and set(request) ==
            {"target","capabilities","segment_members","isolation_evidence"},
            "Exact native-first request required")
    target = validate_target(request["target"])
    require(nonempty(request["isolation_evidence"]),"Trusted isolation evidence required")
    caps = request["capabilities"]
    require(isinstance(caps,dict) and set(caps)==CAPABILITIES,"Review all native routes")
    for c in caps.values():
        require(isinstance(c,dict) and set(c)=={"status","tool","evidence"} and
                c["status"] in {"available","blocked","unknown"} and nonempty(c["evidence"]),
                "Capability evidence required")
        require(c["status"]!="available" or nonempty(c["tool"]),"Actual official route required")
    batch = uuid.UUID(session["batch_id"])
    prefix = "[DEMO "+batch.hex[:12]+"] "
    nodes = []
    index = {}
    def add(kind,key,deps,payload,reason=None):
        oid = kind+":"+key
        require(oid not in index and all(d in index for d in deps),"Invalid dependency graph")
        route = ROUTES[kind]
        if not reason and caps[route]["status"]!="available":
            reason = "Route "+route+" "+caps[route]["status"]
        if not reason and any(index[d]["blocked_reason"] for d in deps):
            reason = "Dependency unavailable"
        node = {"id":oid,"kind":kind,"source_id":key,"depends_on":deps,
                "route":route,"payload":payload,"blocked_reason":reason}
        nodes.append(node)
        index[oid]=node
        return oid

    contacts = {}
    if (root/"data").is_dir():
        validate_data(root/"data")
        for row in rows(root,"accounts"):
            add("account",row["account_id"],[],{"source":"data/accounts.csv:"+row["account_id"]})
        for row in rows(root,"contacts"):
            key=row["contact_id"]
            contacts[key]=row
            deps=["account:"+row["account_id"]] if row["account_id"] else []
            add("contact",key,deps,{"source":"data/contacts.csv:"+key})
        for row in rows(root,"opportunities"):
            if row["status"]=="Open":
                deps=["contact:"+row["contact_id"]]
                if row["account_id"]:
                    deps.append("account:"+row["account_id"])
                add("opportunity",row["opportunity_id"],deps,{"source":"data/opportunities.csv:"+row["opportunity_id"]})
    member_map=request["segment_members"]
    require(isinstance(member_map,dict),"Explicit reviewed segment membership required")
    campaign_path=root/"session-inputs/campaign-config.json"
    if campaign_path.is_file():
        campaign=read_json(campaign_path)
        validate_campaign(campaign)
        for m in campaign["messages"]:
            add("email",m["id"],[],{"name":prefix+m["id"],"subject":m["subject"],
                                   "preheader":m["preheader"],"source":"campaign/emails/"+m["id"]+".html"})
        segments={s["id"]:s for s in campaign["segments"]}
        require(set(member_map)=={k for k,s in segments.items() if s["audience"]=="contact"},
                "Provide explicit membership for every contact segment")
        for key,s in segments.items():
            if s["audience"]!="contact":
                add("segment",key,[],{}, "Only contact segments are currently supported")
                continue
            ids=member_map[key]
            require(isinstance(ids,list) and len(ids)<=1000 and
                    all(isinstance(i,str) and i in contacts for i in ids) and len(set(ids))==len(ids),
                    "Segment members must be unique contacts from this exact bundle")
            group=str(uuid.uuid5(batch,"segment:"+key))
            contact_deps=["contact:"+i for i in ids]
            definition=add("definition",key,contact_deps,{"table":"msdynmkt_segmentdefinition","fields":{
                "statecode":0,"statuscode":723270001,"msdynmkt_disablesegmentrefresh":True,
                "msdynmkt_staticlistmembers":json.dumps([{"groupId":group,"includeType":"Include",
                                                         "name":prefix+key,"inputType":"manualSelect"}])}})
            segment=add("segment",key,[definition],{"table":"msdynmkt_segment","fields":{
                "msdynmkt_displayname":prefix+s["title"][:100],"msdynmkt_type":10,"msdynmkt_source":12,
                "msdynmkt_baseentitylogicalname":"contact","statecode":1,"statuscode":2,
                "msdynmkt_sourcesegmentuid":{"$ref":definition}}})
            add("members",key,[segment]+contact_deps,{
                "api":"msdynmkt_AddStaticMembers" if ids else None,
                "effect":"add_static_members" if ids else "verify_empty_group_only",
                "parameters":{"SegmentId":{"$ref":segment},"GroupId":group,
                              "EntityIds":[{"$ref":d} for d in contact_deps]}})
        for j in campaign["journeys"]:
            key=j["id"]
            refs=sorted(email_refs(j["steps"]))
            deps=["email:"+i for i in refs]
            reason=None
            entry=j["entry"]
            seg_id=entry.get("segmentId")
            if entry["type"]!="segment" or j["audience"]!="contact" or "members:"+str(seg_id) not in index:
                reason="Only segment-based contact journeys are supported in this native-first pilot"
            else:
                deps+=["segment:"+seg_id,"members:"+seg_id]
            add("journey",key,deps,{"name":prefix+j["title"][:100],"blueprint":j,
                "email_ids":{i:{"$ref":"email:"+i} for i in refs},
                "segment_id":{"$ref":"segment:"+seg_id} if not reason else None,
                "draft_only":True,"resolved_steps":bind_steps(j["steps"])},reason)
    else:
        require(not member_map,"No campaign segment sources")
    return {"schema_version":1,"mode":"native_first","target":target,"request":request,
            "batch_id":str(batch),"bundle_sha256":hashlib.sha256((root/"bundle-integrity.json").read_bytes()).hexdigest(),
            "nodes":nodes,"automatic_publish":False,"automatic_send":False,
            "guided_only":["forms","events","brand_profiles","CI Data provisioning","leads","activities","closed opportunities"]}


def guid(value):
    require(isinstance(value,str),"Native GUID required")
    return str(uuid.UUID(value))


def resolve(value, mapping):
    if isinstance(value,dict):
        if set(value)=={"$ref"}:
            require(value["$ref"] in mapping,"Missing verified native reference")
            return mapping[value["$ref"]]
        return {k:resolve(v,mapping) for k,v in value.items()}
    if isinstance(value,list):
        return [resolve(v,mapping) for v in value]
    return value


def progress(nodes, done, stopped=None):
    """Describe the actual receipt state, not a claim of live deployment."""
    verified=set(done)
    result={k:[] for k in ("verified","blocked","pending","unresolved")}
    for n in nodes:
        item={"operation_id":n["id"],"kind":n["kind"]}
        if n["id"] in verified:
            result["verified"].append(item)
        elif n["blocked_reason"]:
            result["blocked"].append(dict(item,reason=n["blocked_reason"]))
        elif n["id"]==stopped:
            result["unresolved"].append(item)
        else:
            result["pending"].append(item)
    return {k:{"count":len(v),"operations":v} for k,v in result.items()}


def next_operation(sealed,bundle,request,approved_digest,receipts):
    actual=plan(bundle,request)
    require(sealed==seal(actual) and sealed["sha256"]==approved_digest,
            "Master plan, target or bundle changed")
    require(isinstance(receipts,list),"Receipt list required")
    nodes=[n for n in actual["nodes"] if not n["blocked_reason"]]
    require(len(receipts)<=len(nodes),"Unexpected receipts")
    mapping={}
    done=[]
    for n,r in zip(nodes,receipts):
        require(isinstance(r,dict) and set(r)=={"operation_id","status","record_id","readback","evidence"},
                "Exact receipt required")
        require(r["operation_id"]==n["id"] and nonempty(r["evidence"]),"Receipt order/evidence mismatch")
        require(r["status"] in {"verified","failed","unknown"},"Unknown receipt status")
        if r["status"]!="verified":
            require(len(done)+1==len(receipts),"Cannot continue after failed or unknown operation")
            return {"status":"stopped","operation_id":n["id"],"reason":r["status"],"verified":done,
                    "native_ids":mapping,"guided_only":actual["guided_only"],
                    "progress":progress(actual["nodes"],done,n["id"]),
                    "automatic_retry":False}
        rb=r["readback"]
        require(isinstance(rb,dict) and rb.get("target")==actual["target"] and rb.get("matches_approved_payload") is True,
                "Independent readback must match target and approved payload")
        payload=resolve(n["payload"],mapping)
        if n["kind"] in {"email","journey","definition","segment","members"}:
            require(rb.get("draft") is True,"Native draft/inactive status must be verified")
        if n["kind"]=="members":
            expected=payload["parameters"]["EntityIds"]
            observed=rb.get("member_ids")
            require(isinstance(observed,list) and sorted(guid(i) for i in observed)==sorted(expected),
                    "Exact static group membership required")
            require(guid(r["record_id"])==payload["parameters"]["SegmentId"],"Wrong segment receipt")
            require(rb.get("group_id")==payload["parameters"]["GroupId"],"Wrong static group readback")
            if payload["effect"]=="verify_empty_group_only":
                require(rb.get("read_only") is True,"Empty group requires read-only verification")
        else:
            record=guid(r["record_id"])
            require(record not in mapping.values(),"Duplicate native record identity")
            mapping[n["id"]]=record
        if n["kind"]=="journey":
            require(rb.get("segment_id")==payload["segment_id"] and rb.get("email_ids")==payload["email_ids"],
                    "Journey links do not match verified native IDs")
            require(rb.get("steps")==payload["resolved_steps"],"Journey structure/branch readback mismatch")
        done.append(n["id"])
    if len(receipts)==len(nodes):
        blocked=[n for n in actual["nodes"] if n["blocked_reason"]]
        return {"status":"partial" if blocked else "complete_supported_scope","verified":done,
                "blocked":blocked,"guided_only":actual["guided_only"],"native_ids":mapping,
                "progress":progress(actual["nodes"],done)}
    n=nodes[len(receipts)]
    require(all(d in done for d in n["depends_on"]),"Unverified dependency")
    return {"status":"next","operation":dict(n,payload=resolve(n["payload"],mapping)),
            "tool":actual["request"]["capabilities"][n["route"]]["tool"],"verified":done,
            "native_ids":mapping,"progress":progress(actual["nodes"],done)}


def cleanup_review(sealed,bundle,request,approved_digest,receipts,observations,now=None):
    """Review-only inventory of native-first records in reverse dependency order."""
    actual=plan(bundle,request)
    result=next_operation(sealed,bundle,request,approved_digest,receipts)
    now=now or datetime.now(timezone.utc)
    ids=result["native_ids"]
    require(isinstance(observations,dict) and set(observations)<=set(ids),
            "Observations must refer to verified native records")
    receipt_map={r["operation_id"]:r for r in receipts}
    blockers=[]
    if result["status"] not in ("partial","complete_supported_scope"):
        blockers.append({"operation_id":None,"reasons":["deployment_not_reconciled"]})
    nodes=[n for n in reversed(actual["nodes"]) if n["id"] in ids]
    records=[]
    for n in nodes:
        key=n["id"]
        row={"operation_id":key,"kind":n["kind"],"record_id":ids[key]}
        records.append(row)
        o=observations.get(key)
        if o is None:
            blockers.append({"operation_id":key,"reasons":["missing_observation"]})
            continue
        require(isinstance(o,dict) and set(o)==
                {"target","record_id","etag","observed_at","evidence","ownership_verified",
                 "external_dependencies_absent","cascade_safe","lifecycle_reviewed","side_effects_reviewed"},
                "Exact cleanup observation required")
        require(o["target"]==actual["target"] and guid(o["record_id"])==ids[key],
                "Cleanup target or record mismatch")
        reasons=[]
        created_etag=receipt_map[key]["readback"].get("etag")
        if not nonempty(created_etag) or created_etag!=o["etag"]:
            reasons.append("missing_or_changed_creation_version")
        if not now-timedelta(minutes=15)<=timestamp(o["observed_at"])<=now or not nonempty(o["evidence"]):
            reasons.append("stale_or_missing_evidence")
        for check in ("ownership_verified","external_dependencies_absent","cascade_safe",
                      "lifecycle_reviewed","side_effects_reviewed"):
            if o[check] is not True:
                reasons.append(check)
        if reasons:
            blockers.append({"operation_id":key,"reasons":reasons})
        row["etag"]=o["etag"]
    return seal({"mode":"native_first_cleanup_review","batch_id":actual["batch_id"],
                 "target":actual["target"],"creation_plan_sha256":approved_digest,
                 "status":"blocked" if blockers else "manual_review_required",
                 "inventory":records,"blockers":blockers,
                 "manual_review_order":[] if blockers else records,
                 "observations":observations,"write_authorized":False,
                 "automatic_delete":False,"requires_separate_approval":True})


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("plan","next","cleanup-review"))
    p.add_argument("--bundle",required=True,type=Path)
    p.add_argument("--request",required=True,type=Path)
    p.add_argument("--sealed",type=Path)
    p.add_argument("--approved-digest")
    p.add_argument("--receipts",type=Path)
    p.add_argument("--observations",type=Path)
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    request=read_json(a.request)
    if a.mode=="plan":
        result=seal(plan(a.bundle,request))
    else:
        require(a.sealed and a.approved_digest and a.receipts,"Master plan and receipt list required")
        if a.mode=="cleanup-review":
            require(a.observations,"Fresh cleanup observations required")
            result=cleanup_review(read_json(a.sealed),a.bundle,request,a.approved_digest,
                                  read_json(a.receipts),read_json(a.observations))
        else:
            result=next_operation(read_json(a.sealed),a.bundle,request,a.approved_digest,read_json(a.receipts))
    value=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if a.out:
        with a.out.open("x",encoding="utf-8") as f:
            f.write(value)
    else:
        print(value)


if __name__=="__main__":
    main()
