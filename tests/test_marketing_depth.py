import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/".github/skills/dynamics-demo"
sys.path.insert(0,str(SKILL/"scripts"))
from render_emails import render
from render_campaign import generate

class MarketingDepthTests(unittest.TestCase):
    def test_layouts(self):
        c=json.loads((SKILL/"references/email-config-example.json").read_text())
        message=c["messages"][0]
        outputs=[]
        for layout in ("editorial","commerce","event","welcome","product-spotlight"):
            m=dict(message,layout=layout)
            value=render(c["brand"],m)
            self.assertIn('data-demo-layout="'+layout+'"',value)
            self.assertNotIn("href=",value)
            outputs.append(value)
        self.assertEqual(len(set(outputs)),5)
    def test_branches_ab_and_manifest(self):
        c=json.loads((SKILL/"references/campaign-config-example.json").read_text())
        a,b=[m["id"] for m in c["messages"][:2]]
        c["journeys"][0]["steps"]=[{"type":"condition","label":"Synthetic response?",
                                  "yes":[{"type":"ab-test","variantA":a,"variantB":b,"percentA":50}],
                                  "no":[{"type":"wait","hours":24}]}]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); config=p/"config.json"; config.write_text(json.dumps(c))
            out=p/"out"; generate(config,out)
            manifest=json.loads((out/"campaign-manifest.json").read_text())
            self.assertIn("index.html",manifest["assets"])
            self.assertIn("SETUP.md",manifest["assets"])
            self.assertIn("A/B concept",(out/"index.html").read_text())
            bad=copy.deepcopy(c); bad["journeys"][0]["steps"][0]["yes"][0]["variantB"]="missing"
            config.write_text(json.dumps(bad))
            with self.assertRaises(ValueError): generate(config,p/"bad")
