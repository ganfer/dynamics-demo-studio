import copy
import json
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".github/skills/dynamics-demo"
sys.path.insert(0, str(SKILL / "scripts"))
from native_plan import seal, verify, validate

class NativePlanTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads((SKILL / "references/native-plan-example.json").read_text())
    def test_roundtrip(self):
        s = seal(self.plan)
        self.assertEqual(verify(s, self.plan["target"], s["sha256"]), self.plan)
    def test_modified_arguments(self):
        s = seal(copy.deepcopy(self.plan))
        s["plan"]["operations"][0]["arguments"]["extra"] = "changed"
        with self.assertRaises(ValueError):
            verify(s, self.plan["target"], s["sha256"])
    def test_wrong_approval(self):
        with self.assertRaises(ValueError):
            verify(seal(self.plan), self.plan["target"], "unapproved")
    def test_environment_switch(self):
        s = seal(self.plan)
        target = dict(self.plan["target"], connection="different")
        with self.assertRaises(ValueError):
            verify(s, target, s["sha256"])
    def test_production_and_unknown(self):
        for kind in ("Production", "Default", "Unknown", "Developer"):
            p = copy.deepcopy(self.plan)
            p["target"]["type"] = kind
            with self.assertRaises(ValueError):
                validate(p)
    def test_unverified(self):
        self.plan["target"]["verified"] = False
        with self.assertRaises(ValueError):
            validate(self.plan)
    def test_invalid_dependency(self):
        self.plan["operations"][1]["depends_on"] = []
        with self.assertRaises(ValueError):
            validate(self.plan)
    def test_no_live_operations(self):
        self.plan["operations"][0]["effect"] = "publish"
        with self.assertRaises(ValueError):
            validate(self.plan)
    def test_contact_optout(self):
        self.plan["operations"][1]["contact_safety"]["do_not_email"] = False
        with self.assertRaises(ValueError):
            validate(self.plan)
    def test_nonreserved_email(self):
        self.plan["operations"][1]["contact_safety"]["email"] = "real@example.com"
        with self.assertRaises(ValueError):
            validate(self.plan)
    def test_duplicate_source(self):
        self.plan["operations"][1]["source"] = self.plan["operations"][0]["source"]
        with self.assertRaises(ValueError):
            validate(self.plan)
