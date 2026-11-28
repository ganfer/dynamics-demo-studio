import copy
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/".github/skills/dynamics-demo"
sys.path.insert(0,str(SKILL/"scripts"))
from build_demo import build
from email_deployment import plan, verify, seal


class EmailDeploymentTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.bundle=Path(tmp.name)/"bundle"
        refs=SKILL/"references"
        build(refs/"context-example.json",self.bundle,campaign_config=refs/"campaign-config-example.json")
        self.request={"target":dict(url="https://fictional.example.invalid",environment_id="fixture",
                      organization_id="fixture",tenant_id="fixture",identity="fixture",connection="fixture",
                      type="Sandbox",verified=True,evidence="fictional test"),
                      "message_ids":["newsletter","event-invitation"],
                      "outreach_skill":"fictional test only",
                      "evidence":{k:"fictional test only" for k in ("same_connector_target","isolated",
                                  "draft_only_supported","scoped_permissions","readback_supported","names_unused")}}
    def test_batch_and_exact_approval(self):
        p=plan(self.bundle,self.request)
        self.assertEqual(len(p["operations"]),2)
        for op in p["operations"]:
            self.assertTrue(op["name"].startswith("[DEMO "))
            self.assertIn("data-demo-layout",op["html"])
            self.assertFalse(op["publish"])
            self.assertFalse(op["send"])
        s=seal(p)
        self.assertEqual(verify(s,self.bundle,self.request,s["sha256"]),p)
        changed=copy.deepcopy(s)
        changed["plan"]["operations"][0]["html"]+="changed"
        with self.assertRaises(ValueError): verify(changed,self.bundle,self.request,s["sha256"])
    def test_fail_closed(self):
        for key,value in (("message_ids",["missing"]),("message_ids",["newsletter","newsletter"]),
                          ("message_ids",["../newsletter"]),("evidence",{}),("publish",True)):
            req=copy.deepcopy(self.request); req[key]=value
            with self.assertRaises(ValueError): plan(self.bundle,req)
        req=copy.deepcopy(self.request); req["target"]["type"]="Production"
        with self.assertRaises(ValueError): plan(self.bundle,req)
        (self.bundle/"campaign/emails/newsletter.html").write_text("tampered")
        with self.assertRaises(ValueError): plan(self.bundle,self.request)
