import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from stable_gate import validate, REQUIRED

class StableGateTests(unittest.TestCase):
    def test_exact_approved_candidate(self):
        record={"schema_version":1,"status":"approved","version":"1.0.0","candidate_commit":"a"*40,
                "approved_by":"Fictional reviewer","scope":"offline_first","checks":dict.fromkeys(REQUIRED,"pass")}
        self.assertTrue(validate(record,"1.0.0",["docs/release-approval.json"]))
        for paths in (["package.py"],[".github/workflows/release.yml"]):
            with self.assertRaises(ValueError): validate(record,"1.0.0",paths)
        with self.assertRaises(ValueError): validate(record,"1.0.1",[])
        record["scope"]="native_sales"
        with self.assertRaises(ValueError): validate(record,"1.0.0",[])
    def test_pending(self):
        with self.assertRaises(ValueError): validate({"status":"pending"},"1.0.0",[])
