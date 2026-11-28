"""Offline plan integrity helper; never calls a connector or authorizes a write."""
import argparse
import csv
import hashlib
import json
import re
import uuid
from pathlib import Path
from urllib.parse import urlsplit
from decimal import Decimal
from demo_session import verify as verify_bundle
from validate import validate as validate_data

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
    require(plan.get("schema_version") == 2, "Unknown plan schema")
    validate_target(plan.get("target"))
    require(plan.get("isolated_confirmed") is True, "Isolation confirmation required")
    require(plan.get("draft_only") is True, "Draft-only required")
    require(nonempty(plan.get("batch_id")), "Batch ID required")
    uuid.UUID(plan["batch_id"])
    emails=set()
    require(isinstance(plan.get("bundle_sha256"),str) and bool(re.fullmatch(r"[0-9a-f]{64}",plan["bundle_sha256"])), "Verified bundle inventory digest required")
    ops = plan.get("operations")
    require(isinstance(ops, list) and 1 <= len(ops) <= 100, "Use 1–100 operations per plan")
    seen = set()
    sources = set()
    previous = {}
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
        # Only a reviewed two-argument create_record contract is supported for Sales.
        # Keys are discovered at runtime; an incompatible schema fails closed.
        require(op.get("connection") == plan["target"]["connection"], "Operation connection mismatch")
        binding = op.get("binding")
        require(isinstance(binding, dict), "Reviewed argument binding required")
        if op["kind"] in DATA_KINDS:
            require(op["tool"].split("/")[-1].split(".")[-1] == "create_record", "Only explicit Dataverse create_record supported")
            expected = {"account":"account","contact":"contact","open_opportunity":"opportunity"}[op["kind"]]
            require(set(binding) == {"table_key","fields_key"}, "Exact table and field keys required")
            tk, fk = binding["table_key"], binding["fields_key"]
            require(nonempty(tk) and nonempty(fk) and tk!=fk and set(args)=={tk,fk}, "Unexpected tool arguments")
            require(args[tk] == expected, "Table argument mismatch")
            fields = args[fk]
            require(isinstance(fields,dict) and fields, "Field object required")
            allowed = {
                "account":{"name","numberofemployees"},
                "contact":{"firstname","lastname","emailaddress1","jobtitle","donotemail","donotbulkemail","donotphone","donotfax","donotpostalmail","parentcustomerid"},
                "open_opportunity":{"name","estimatedvalue","estimatedclosedate","isrevenuesystemcalculated","parentaccountid","parentcontactid","transactioncurrencyid"}
            }[op["kind"]]
            require(set(fields)<=allowed, "Unsupported or unsafe field")
            for key, value in fields.items():
                if key in {"parentcustomerid","parentaccountid","parentcontactid"}:
                    parent_kind = "contact" if key=="parentcontactid" else "account"
                    require(isinstance(value,dict) and set(value)=={"$ref"} and previous.get(value["$ref"])==parent_kind, "Parent must be a same-batch approved reference")
                elif key=="transactioncurrencyid":
                    uuid.UUID(str(value))
                else:
                    require(not isinstance(value,(dict,list)), "Unexpected nested field")
            if op["kind"]=="account":
                require(nonempty(fields.get("name")), "Account name required")
            if op["kind"]=="open_opportunity":
                require(nonempty(fields.get("name")), "Opportunity name required")
                require(type(fields.get("estimatedvalue")) in (int,float) and fields["estimatedvalue"]>0, "Positive opportunity estimate required")
                require(fields.get("isrevenuesystemcalculated") is False and ("parentaccountid" in fields or "parentcontactid" in fields), "Open opportunity mapping required")
            if op["kind"]=="contact":
                require(nonempty(fields.get("lastname")), "Contact last name required")
                require(fields.get("emailaddress1") not in emails, "Duplicate planned email")
                emails.add(fields.get("emailaddress1"))
                require(fields.get("donotemail") is True and fields.get("donotbulkemail") is True, "Actual contact arguments must opt out")
                require(fields.get("emailaddress1")==op.get("contact_safety",{}).get("email"), "Actual email differs from reviewed email")
                require(all(fields.get(k,True) is True for k in ("donotphone","donotfax","donotpostalmail")), "Unexpected contact channel permission")
        else:
            # No verified tool-specific marketing contracts yet: guided drafts only.
            raise ValueError("Native marketing writes require a tested tool-specific contract")

        if op["kind"] == "contact":
            safety = op.get("contact_safety", {})
            require(isinstance(safety, dict) and safety.get("do_not_email") is True
                    and safety.get("do_not_bulk_email") is True, "Both contact opt-outs required")
            email = safety.get("email", "")
            require(isinstance(email, str) and re.fullmatch(r"demo-"+uuid.UUID(plan["batch_id"]).hex+r"-[0-9]{6}@example\.invalid",email),
                    "Reserved synthetic email required")
        previous[oid]=op['kind']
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


def check_bundle(plan, directory):
    """Verify exact source batch and logical record values; does not authorize tool execution."""
    validate(plan)
    root=Path(directory)
    session=verify_bundle(root)
    validate_data(root/'data')
    require(session["batch_id"]==plan["batch_id"],"Bundle batch mismatch")
    require(hashlib.sha256((root/"bundle-integrity.json").read_bytes()).hexdigest()==plan["bundle_sha256"],"Wrong approved bundle")
    tables={}
    for kind,table,key in (("account","accounts","account_id"),("contact","contacts","contact_id"),("open_opportunity","opportunities","opportunity_id")):
        with (root/"data"/(table+".csv")).open(encoding="utf-8-sig",newline="") as f:
            tables[kind]=(table,{row[key]:row for row in csv.DictReader(f)})
    resolved={}
    for op in plan["operations"]:
        table,rows=tables[op["kind"]]
        prefix="data/"+table+".csv:"
        require(op["source"].startswith(prefix),"Wrong source table")
        row=rows.get(op["source"][len(prefix):])
        require(row is not None,"Unknown source row")
        fields=op["arguments"][op["binding"]["fields_key"]]
        if op["kind"]=="account":
            require(fields["name"]==row["name"],"Account name differs from source")
            if "numberofemployees" in fields: require(fields["numberofemployees"]==int(row["employee_count"]),"Employee count differs")
        elif op["kind"]=="contact":
            for field,key in (("firstname","first_name"),("lastname","last_name"),("emailaddress1","email"),("jobtitle","job_title")):
                require(fields.get(field,"")==row[key],"Contact field differs from source: "+field)
            ref=fields.get("parentcustomerid")
            require((resolved.get(ref["$ref"]) if ref else "")==row["account_id"],"Wrong contact parent")
        else:
            require(row["status"]=="Open" and fields["name"]==row["name"],"Opportunity must match open source")
            require(Decimal(str(fields["estimatedvalue"]))==Decimal(row["amount"]),"Opportunity amount differs")
            require(str(fields.get("estimatedclosedate",""))[:10]==row["close_date"],"Opportunity close date differs")
            for field,key in (("parentaccountid","account_id"),("parentcontactid","contact_id")):
                ref=fields.get(field)
                if ref: require(resolved.get(ref["$ref"])==row[key],"Wrong opportunity parent")
        resolved[op["id"]]=op["source"][len(prefix):]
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
    v.add_argument("--bundle", required=True)
    args = parser.parse_args()
    if args.command == "seal":
        result = seal(load(args.plan))
        with Path(args.out).open("x", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(result["sha256"])
    else:
        plan = verify(load(args.sealed), load(args.current_target), args.approved_digest)
        check_bundle(plan, args.bundle)
        print(json.dumps({"batch_id": plan["batch_id"], "operations": len(plan["operations"]),
                          "status": "integrity_verified_not_authorized"}))

if __name__ == "__main__":
    main()
