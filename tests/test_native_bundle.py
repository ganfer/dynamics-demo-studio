import csv
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/".github/skills/dynamics-demo"
sys.path.insert(0,str(SKILL/"scripts"))
from build_demo import build
from native_plan import check_bundle, seal

class NativeBundleTests(unittest.TestCase):
    def test_exact_source_data(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"out"; refs=SKILL/"references"
            build(refs/"context-example.json",root,refs/"config-example.json")
            with (root/"data/accounts.csv").open(encoding="utf-8-sig",newline="") as f:
                accounts={r["account_id"]:r for r in csv.DictReader(f)}
            with (root/"data/contacts.csv").open(encoding="utf-8-sig",newline="") as f:
                contact=next(csv.DictReader(f))
            account=accounts[contact["account_id"]]
            plan=json.loads((refs/"native-plan-example.json").read_text())
            plan["batch_id"]=json.loads((root/"demo-session.json").read_text())["batch_id"]
            plan["bundle_sha256"]=hashlib.sha256((root/"bundle-integrity.json").read_bytes()).hexdigest()
            a,c=plan["operations"]
            a["source"]="data/accounts.csv:"+account["account_id"]
            a["arguments"]["fields"]["name"]=account["name"]
            c["source"]="data/contacts.csv:"+contact["contact_id"]
            c["arguments"]["fields"].update(firstname=contact["first_name"],lastname=contact["last_name"],
                                             emailaddress1=contact["email"],jobtitle=contact["job_title"])
            c["contact_safety"]["email"]=contact["email"]
            seal(plan)
            self.assertEqual(check_bundle(plan,root),plan)
            c["arguments"]["fields"]["lastname"]="Different"
            with self.assertRaises(ValueError): check_bundle(plan,root)
