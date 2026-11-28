import copy
import json
import hashlib
import base64
import sys
import tempfile
import unittest
import uuid
from datetime import datetime, timezone, timedelta
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/".github/skills/dynamics-demo"
sys.path.insert(0,str(SKILL/"scripts"))
from build_demo import build
from email_deployment import plan, verify, seal, asset_inventory, readiness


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

    def test_approved_native_asset_binding(self):
        refs=SKILL/"references"
        root=self.bundle.parent
        config=json.loads((refs/"campaign-config-example.json").read_text())
        png=base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aFuoAAAAASUVORK5CYII=")
        (root/"hero.png").write_bytes(png)
        config["messages"][0]["hero"]={"localFile":"hero.png","approvedForDemo":True}
        config["messages"][0]["heroAlt"]="Fictional product"
        (root/"config.json").write_text(json.dumps(config))
        bundle=root/"asset-bundle"
        build(refs/"context-example.json",bundle,campaign_config=root/"config.json")
        req=copy.deepcopy(self.request)
        req["asset_bindings"]={"newsletter-hero.png":{"url":"https://assets.example.invalid/product.png?a=1&b=2",
            "sha256":hashlib.sha256(png).hexdigest(),"target":req["target"],"evidence":"fictional verified asset",
            "asset_id":str(uuid.uuid4()),"public_hosting_approved":True,"rights_approved":True}}
        inventory=asset_inventory(bundle)
        self.assertFalse(inventory["automatic_upload"])
        self.assertEqual(inventory["assets"][0]["sha256"],hashlib.sha256(png).hexdigest())
        result=plan(bundle,req)
        for field,value in (("public_hosting_approved",False),("rights_approved",False),("asset_id","invalid")):
            bad=copy.deepcopy(req); bad["asset_bindings"]["newsletter-hero.png"][field]=value
            with self.assertRaises(ValueError): plan(bundle,bad)
        self.assertIn("product.png?a=1&amp;b=2",result["operations"][0]["html"])
        self.assertFalse(result["operations"][0]["image_fallback"])
        self.assertTrue(plan(bundle,self.request)["operations"][0]["image_fallback"])
        req["asset_bindings"]["newsletter-hero.png"]["sha256"]="0"*64
        with self.assertRaises(ValueError): plan(bundle,req)

    def test_readiness_requires_fresh_actual_validation_for_every_draft(self):
        sealed=seal(plan(self.bundle,self.request))
        now=datetime.now(timezone.utc)
        def observation(key):
            return {"source_id":key,"target":self.request["target"],"record_id":str(uuid.uuid4()),
                    "etag":"fixture-version","native_status":"Draft","content_matches":True,
                    "validation_status":"pass","validation_source":"fictional test",
                    "observed_at":now.isoformat(),"findings":[]}
        items=[observation(key) for key in self.request["message_ids"]]
        def assess(observations):
            return readiness(sealed,self.bundle,self.request,sealed["sha256"],observations,now)
        self.assertEqual(assess(items)["status"],"validated_drafts")
        self.assertFalse(assess(items)["write_authorized"])
        self.assertEqual(assess(items[:1])["status"],"incomplete")
        bad=copy.deepcopy(items)
        bad[0]["findings"]=[{"level":"warning","message":"fictional unresolved placeholder"}]
        self.assertEqual(assess(bad)["status"],"incomplete")
        for field,value in (("observed_at",(now-timedelta(minutes=16)).isoformat()),
                            ("native_status","Live"),("content_matches",False),
                            ("target",{}),("record_id",items[1]["record_id"])):
            bad=copy.deepcopy(items); bad[0][field]=value
            with self.assertRaises(ValueError): assess(bad)
