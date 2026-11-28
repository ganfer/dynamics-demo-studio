import csv
import json
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/".github/skills/dynamics-demo"
sys.path.insert(0,str(SKILL/"scripts"))
from build_demo import build
from demo_session import verify

class ExtendedDemoTests(unittest.TestCase):
    def test_enrichment_and_revision(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); refs=SKILL/"references"
            a=p/"a"; b=p/"b"
            build(refs/"context-example.json",a,refs/"config-example.json")
            first=verify(a)
            build(refs/"context-example.json",b,refs/"config-example.json",parent_session=a)
            second=verify(b)
            self.assertEqual(first["session_id"],second["session_id"])
            self.assertEqual(second["revision"],2)
            self.assertNotEqual(first["batch_id"],second["batch_id"])
            def rows(table):
                with (a/"extended-data"/(table+".csv")).open(encoding="utf-8-sig",newline="") as f:
                    return list(csv.DictReader(f))
            for r in rows("opportunity_products"):
                self.assertEqual(Decimal(r["quantity"])*Decimal(r["unit_price"]),Decimal(r["total"]))
            self.assertEqual(len(rows("customer_measures")),100)
            self.assertEqual(len(rows("leads")),100)
            self.assertEqual(len(rows("source_variants")),200)
            (a/"extra.txt").write_text("changed")
            with self.assertRaises(ValueError): verify(a)
    def test_changed_file(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a"; refs=SKILL/"references"
            build(refs/"context-example.json",p,refs/"config-example.json")
            (p/"data/contacts.csv").write_text("changed")
            with self.assertRaises(ValueError): verify(p)
