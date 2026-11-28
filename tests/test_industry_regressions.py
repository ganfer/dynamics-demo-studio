import csv
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/".github/skills/dynamics-demo"
sys.path.insert(0,str(SKILL/"scripts"))
from build_demo import build
from generate import run
from validate import validate
from input_checks import context

FIXTURES=json.loads((ROOT/"examples/industry-scenarios.json").read_text())

def save(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False),encoding="utf-8")
    return path

def inputs(f):
    ctx={"companyName":f["company"],"website":"https://example.invalid",
         "facts":[{"field":"industry","value":f["industry"],"status":"inferred","sources":[],"rationale":"Fictional regression fixture"}],
         "unknowns":["Actual customer processes"],"scenarios":[{"title":f["topic"],"objective":f["goal"],"audience":f["audience"],"steps":[f["topic"]],"kpis":["Pipeline / transactions"],"questions":["Which outcome?"]}]}
    cfg={"seed":42,"as_of":"2026-11-28","history_days":365,"locale":f["locale"],"currency":f["currency"],"industry":f["industry"],"business_model":f["model"],
         "counts":{"accounts":0 if f["model"]=="B2C" else 3,"contacts":12,"opportunities":8,"events":2,"registrations":8,"transactions":20},
         "products":[{"name":f["product"],"price":f["price"]}],"roles":[f["role"]],"event_titles":[f["topic"]],"duplicate_rate":0.25}
    brand={"companyName":f["company"],"language":f["locale"],"primaryColor":f["color"],"secondaryColor":f["secondary"],"backgroundColor":"#FFFFFF","emailFont":"Arial"}
    campaign={"brand":brand,"campaignName":f["topic"],"messages":[{"id":"message","type":f["type"],"subject":f["topic"],"preheader":f["goal"],"headline":f["topic"],"intro":f["goal"],"sections":[{"heading":f["product"],"body":f["goal"]}],"ctaLabel":f["topic"]}],
              "forms":[{"id":"interest","type":"marketing","audience":"contact","title":f["topic"],"intro":f["goal"],"buttonLabel":f["topic"],"fields":[{"label":"Email","type":"email","required":True}]}],
              "pages":[{"id":"interest","title":f["topic"],"intro":f["goal"],"formId":"interest","sections":[]}],"blocks":[],
              "segments":[{"id":"audience","title":f["audience"],"audience":"contact","criteria":["Synthetic contacts only"]}],
              "journeys":[{"id":"journey","title":f["topic"],"audience":"contact","entry":{"type":"segment","segmentId":"audience"},"steps":[{"type":"email","messageId":"message"}]}]}
    return ctx,cfg,campaign

class IndustryRegressionTests(unittest.TestCase):
    def test_five_industries_full_bundle(self):
        for f in FIXTURES:
            with self.subTest(industry=f["key"]), tempfile.TemporaryDirectory() as d:
                p=Path(d); ctx,cfg,campaign=inputs(f)
                archive=build(save(p/"context.json",ctx),p/"out",save(p/"data.json",cfg),save(p/"campaign.json",campaign))
                with ZipFile(archive) as z:
                    self.assertIsNone(z.testzip())
                    m=json.loads(z.read("bundle-manifest.json"))
                    self.assertFalse(m["nativeDeployment"])
                    self.assertEqual(m["dataCounts"]["contacts"],12)
                    self.assertEqual(m["dataCounts"]["crm_customers"],15)
                    self.assertEqual(m["dataCounts"]["accounts"],cfg["counts"]["accounts"])
                    self.assertEqual(json.loads(z.read("native-setup/ci-data.json"))["expected_profiles"],12)
                    html=z.read("campaign/emails/message.html").decode()
                    self.assertIn(f["color"],html)
                    self.assertIn(f["topic"],html)
                    self.assertNotIn("href=",html)
                    self.assertNotIn("<script",html)
                    self.assertIn("fieldset disabled",z.read("campaign/page-interest.html").decode())
                    guide=z.read("demo-guide.md").decode()
                    self.assertIn(f["goal"],guide)
                    self.assertIn(f["topic"],guide)
                    self.assertIn(f["currency"],guide)
                    self.assertNotIn("Nordwerk",guide)
    def test_cross_customer_brand_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); ctx,cfg,campaign=inputs(FIXTURES[0]); campaign["brand"]["companyName"]="Wrong"
            with self.assertRaises(ValueError):
                build(save(p/"context.json",ctx),p/"out",save(p/"data.json",cfg),save(p/"campaign.json",campaign))
            self.assertFalse((p/"out.zip").exists())
    def test_form_only_campaign(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); ctx,_,campaign=inputs(FIXTURES[0]); campaign["messages"]=[]; campaign["journeys"]=[]
            archive=build(save(p/"context.json",ctx),p/"out",campaign_config=save(p/"campaign.json",campaign))
            with ZipFile(archive) as z:
                self.assertEqual(json.loads(z.read("campaign/campaign-manifest.json"))["counts"]["messages"],0)
                self.assertIn("campaign/form-interest.html",z.namelist())
    def test_unverified_claim_rejected(self):
        ctx,_,_=inputs(FIXTURES[0]); ctx["facts"][0]["status"]="verified"
        with self.assertRaises(ValueError):
            context(ctx)
    def test_formula_injection_rejected(self):
        for payload in ("=SUM(1,2)","  @bad","\t+bad"):
            with tempfile.TemporaryDirectory() as d:
                _,cfg,_=inputs(FIXTURES[0]); cfg["products"][0]["name"]=payload
                with self.assertRaises(ValueError):
                    run(cfg,Path(d)/"out")
    def test_rehashed_semantically_wrong_truth_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"out"; _,cfg,_=inputs(FIXTURES[0]); run(cfg,p)
            file=p/"unification_truth.csv"
            with file.open(encoding="utf-8-sig",newline="") as f:
                data=list(csv.DictReader(f))
            data[0]["contact_id"]="C-000002"
            with file.open("w",encoding="utf-8-sig",newline="") as f:
                w=csv.DictWriter(f,fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
            m=json.loads((p/"manifest.json").read_text()); m["sha256"][file.name]=hashlib.sha256(file.read_bytes()).hexdigest()
            save(p/"manifest.json",m)
            with self.assertRaises(ValueError):
                validate(p)
