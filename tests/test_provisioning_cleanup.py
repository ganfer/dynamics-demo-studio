import copy
import json
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".github/skills/dynamics-demo"
sys.path.insert(0, str(SKILL / "scripts"))
from provisioning import compare_unification
from rollback_plan import plan_cleanup
from native_plan import seal

class ProvisioningTests(unittest.TestCase):
    def test_unification_uses_partitions(self):
        truth = [{"source_system":"crm","source_id":"1","contact_id":"a"},
                 {"source_system":"web","source_id":"2","contact_id":"a"}]
        actual = [dict(x, contact_id="native-guid") for x in truth]
        self.assertTrue(compare_unification(truth,actual)["passed"])
        actual[1]["contact_id"] = "other"
        self.assertFalse(compare_unification(truth,actual)["passed"])
    def test_missing_row(self):
        t = [{"source_system":"crm","source_id":"1","contact_id":"a"}]
        self.assertEqual(compare_unification(t,[])["missing_source_rows"],1)
    def test_duplicate_row(self):
        t = [{"source_system":"crm","source_id":"1","contact_id":"a"}]
        with self.assertRaises(ValueError):
            compare_unification(t,t+t)

class RollbackTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads((SKILL/"references/native-plan-example.json").read_text())
        self.sealed = seal(self.plan)
        self.target = self.plan["target"]
        self.journal = {"batch_id":self.plan["batch_id"],"plan_sha256":self.sealed["sha256"],
                        "target":self.target,"receipts":[]}
        self.observations = {}
        for i, op in enumerate(self.plan["operations"],1):
            oid = op["id"]
            rid = "00000000-0000-4000-8000-"+str(i).zfill(12)
            self.journal["receipts"].append({"operation_id":oid,"status":"created_verified",
                  "record_id":rid,"etag":"W/\"1\"","evidence":"mock readback"})
            self.observations[oid] = {"target":self.target,"record_id":rid,"etag":"W/\"1\"",
                "table":op["kind"],"ownership_verified":True,"external_dependencies_absent":True,
                "cascade_safe":True,"delete_side_effects_reviewed":True,"evidence":"mock review"}
    def run_plan(self):
        return plan_cleanup(self.sealed,self.sealed["sha256"],self.target,self.journal,self.observations)["cleanup"]
    def test_reverse_order_no_authorization(self):
        r = self.run_plan()
        self.assertEqual(r["status"],"review_required")
        self.assertFalse(r["write_authorized"])
        self.assertEqual([x["operation_id"] for x in r["candidates"]],
                         [x["id"] for x in reversed(self.plan["operations"])])
    def test_changed_record_blocks_all(self):
        self.observations[self.plan["operations"][-1]["id"]]["etag"] = "W/\"2\""
        r = self.run_plan()
        self.assertEqual(r["status"],"blocked")
        self.assertEqual(r["candidates"],[])
    def test_unknown_dependencies(self):
        self.observations[self.plan["operations"][0]["id"]]["cascade_safe"] = False
        self.assertEqual(self.run_plan()["status"],"blocked")
    def test_incomplete_journal(self):
        self.journal["receipts"].pop()
        with self.assertRaises(ValueError):
            self.run_plan()
    def test_ambiguous_result(self):
        self.journal["receipts"][0]["status"] = "unknown"
        with self.assertRaises(ValueError):
            self.run_plan()
    def test_wrong_target(self):
        self.target = dict(self.target, connection="other")
        with self.assertRaises(ValueError):
            self.run_plan()
    def test_wrong_record(self):
        self.observations[self.plan["operations"][0]["id"]]["record_id"] = "different"
        with self.assertRaises(ValueError):
            self.run_plan()
