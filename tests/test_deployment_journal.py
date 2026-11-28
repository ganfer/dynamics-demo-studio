import json
import sys
import unittest
from pathlib import Path
SKILL=Path(__file__).resolve().parents[1]/".github/skills/dynamics-demo"
sys.path.insert(0,str(SKILL/"scripts"))
from native_plan import seal
from deployment_journal import initialize,append

class JournalTests(unittest.TestCase):
    def test_verified_receipt_and_unknown_stop(self):
        p=json.loads((SKILL/"references/native-plan-example.json").read_text())
        s=seal(p); t=p["target"]; d=s["sha256"]
        j=initialize(s,t,d)
        r={"operation_id":p["operations"][0]["id"],"status":"created_verified",
           "record_id":"00000000-0000-4000-8000-000000000001","etag":"W/\"1\"","evidence":"mock"}
        j2=append(j,s,t,d,r)
        self.assertEqual(len(j["receipts"]),0)
        self.assertEqual(len(j2["receipts"]),1)
        with self.assertRaises(ValueError): append(j2,s,t,d,r)
        j3=append(j,s,t,d,dict(r,status="unknown"))
        with self.assertRaises(ValueError): append(j3,s,t,d,r)
