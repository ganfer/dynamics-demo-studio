"""Build offline setup and validation manifests from an actual generated bundle."""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from validate import validate

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def write(path, value):
    with path.open("x", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2)

def groups(mapping):
    result = defaultdict(set)
    keys = set()
    for row in mapping:
        key = (row["source_system"], row["source_id"])
        if key in keys or not all(key) or not row["contact_id"]:
            raise ValueError("Duplicate or missing mapping key")
        keys.add(key)
        result[row["contact_id"]].add(key)
    return {frozenset(v) for v in result.values()}

def compare_unification(truth, actual):
    """Compare partitions, not arbitrary native profile IDs; no real profile data needed."""
    expected, observed = groups(truth), groups(actual)
    ekeys = set().union(*expected) if expected else set()
    okeys = set().union(*observed) if observed else set()
    return {"expected_profiles": len(expected), "observed_profiles": len(observed),
            "missing_source_rows": len(ekeys - okeys), "unexpected_source_rows": len(okeys - ekeys),
            "exact_groups": len(expected & observed), "passed": expected == observed}

def prepare(bundle):
    bundle = Path(bundle)
    out = bundle / "native-setup"
    out.mkdir(exist_ok=False)
    result = {"nativeDeployment": False, "configurationApplied": False, "files": []}
    data = bundle / "data"
    if data.is_dir():
        counts = validate(data)
        truth = rows(data / "unification_truth.csv")
        sources = {}
        for name in ("crm_customers", "commerce_customers"):
            r = rows(data / (name + ".csv"))
            sources[name] = {"file": "data/" + name + ".csv", "primary_key": "source_id",
                             "row_count": len(r), "field_types": {k:"text" for k in
                             ("source_id","first_name","last_name","email","account_id")},
                             "deduplicate_on": ["email"]}
        plan = {"mode": "guided_configuration", "nativeDeployment": False,
                "batch_id": read_json(data / "manifest.json")["batch_id"], "sources": sources,
                "matching": {"left":"crm_customers","right":"commerce_customers",
                             "fields":["email"],"method":"exact","require_nonempty":True},
                "merge": {"preferred_source":"crm_customers","fields":["first_name","last_name","email","account_id"]},
                "expected_profiles": len(groups(truth)), "expected_source_rows": len(truth),
                "truth_file": "data/unification_truth.csv",
                "activity": {"file":"data/transactions.csv","relationship":"contact_id",
                             "requires_reviewed_source_to_profile_mapping":True,
                             "row_count":counts["transactions"]},
                "target_bindings": "UNBOUND",
                "notes":["Truth is validation-only; do not ingest it as a customer source.",
                         "Source IDs are text, not Dataverse GUIDs.",
                         "Exact email rules apply only to this synthetic fixture; not recommended as a universal production matching strategy.",
                         "Activity rows require a reviewed contact-to-profile mapping; do not infer native keys."]}
        write(out / "ci-data.json", plan)
        result["files"].append("native-setup/ci-data.json")
    campaign = bundle / "campaign"
    if campaign.is_dir():
        assets = []
        brand = read_json(campaign / "brand-profile.json")
        assets.append({"kind":"brand_profile","id":"brand","configuration":brand,
                       "requires":["approved sender identity","business unit","existing compliance references"],
                       "status":"guided_only"})
        for form in read_json(campaign / "forms.json")["items"]:
            assets.append({"kind":"form","id":form["id"],"configuration":form,
                           "requires":["approved target field bindings","matching strategy","existing compliance references"]
                           + (["native draft event"] if form["type"] == "event-registration" else []),
                           "status":"guided_only"})
        events = rows(data / "events.csv") if data.is_dir() else []
        for event in events:
            assets.append({"kind":"event","id":event["event_id"],"configuration":event,
                           "requires":["reviewed date/time and time zone","native event type","registration settings"],
                           "status":"guided_only","historical_fixture":event["event_date"] <= read_json(data/"config.json")["as_of"]})
        write(out / "marketing.json", {"nativeDeployment":False,"mode":"guided_configuration",
               "assets":assets,"target_bindings":"UNBOUND","publish":False,
               "notes":["No Teams webinar creation, registrations, invitations or live forms.",
                        "Do not automatically use historical event dates for upcoming events.",
                        "If no event rows exist, ask for the intended event schedule before native setup."]})
        result["files"].append("native-setup/marketing.json")
    write(out / "manifest.json", result)
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--truth", type=Path, required=True)
    p.add_argument("--actual", type=Path, required=True)
    args = p.parse_args()
    print(json.dumps(compare_unification(rows(args.truth), rows(args.actual)), indent=2))

if __name__ == "__main__":
    main()
