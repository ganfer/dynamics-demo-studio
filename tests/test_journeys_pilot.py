import copy
import sys
import tempfile
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".github/skills/dynamics-demo"
sys.path.insert(0, str(SKILL / "scripts"))
from build_demo import build
from journeys_pilot import (draft, activation, seal, verify_draft, verify_activation,
                            DRAFT_CHECKS, LIVE_CHECKS, API)


class JourneysPilotTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.bundle = Path(self.tmp.name) / "bundle"
        refs = SKILL / "references"
        build(refs/"context-example.json", self.bundle,
              campaign_config=refs/"campaign-config-example.json")
        self.now = datetime(2026, 11, 28, 12, tzinfo=timezone.utc)
        self.target = dict(url="https://fictional.example.invalid", environment_id="fictional-env",
                           organization_id="fictional-org", tenant_id="fictional-tenant",
                           identity="fictional-user", connection="fictional-connector",
                           type="Sandbox", verified=True, evidence="fictional unit test")
        self.template = "11111111-1111-4111-8111-111111111111"
        self.request = dict(target=self.target, journey_id="newsletter", template_id=self.template,
                            tool="fictional/invoke_api", binding={"api_key":"api","parameters_key":"parameters"},
                            evidence=self.observations(DRAFT_CHECKS))
        self.live = dict(target=self.target, journey_id="newsletter",
                         native_journey_id="22222222-2222-4222-8222-222222222222",
                         segment_id="33333333-3333-4333-8333-333333333333", etag='W/"1"',
                         audience_count=0, eligible_count=0, native_status="Draft",
                         start_at=(self.now+timedelta(hours=1)).isoformat(),
                         end_at=(self.now+timedelta(hours=2)).isoformat(),
                         evidence=self.observations(LIVE_CHECKS))

    def observations(self, keys):
        return {key:{"status":"pass","source":"fictional test evidence",
                     "observed_at":self.now.isoformat()} for key in keys}

    def test_exact_draft_only_contract(self):
        plan = draft(self.bundle, self.request, self.now)
        args = plan["arguments"]
        self.assertEqual(args["api"], API)
        self.assertEqual(set(args["parameters"]), {"msdynmkt_journeytemplateid",
                         "msdynmkt_journeyname","msdynmkt_createmode"})
        self.assertEqual(args["parameters"]["msdynmkt_createmode"], "Draft")
        sealed = seal(plan)
        self.assertEqual(verify_draft(sealed,self.bundle,self.request,sealed["sha256"],self.now),plan)
        tampered = copy.deepcopy(sealed)
        tampered["plan"]["arguments"]["parameters"]["msdynmkt_createmode"]="Publish"
        with self.assertRaises(ValueError):
            verify_draft(tampered,self.bundle,self.request,sealed["sha256"],self.now)

    def test_reject_draft_unknown_production_and_stale(self):
        for key, value in (("tool","fictional/create_record"),("journey_id","missing"),
                           ("template_id","not-a-guid"),("parameters",{"mode":"Publish"})):
            req = copy.deepcopy(self.request); req[key]=value
            with self.assertRaises(ValueError): draft(self.bundle,req,self.now)
        req=copy.deepcopy(self.request); req["target"]["type"]="Production"
        with self.assertRaises(ValueError): draft(self.bundle,req,self.now)
        req=copy.deepcopy(self.request); req["evidence"]["isolated"]["status"]="unknown"
        with self.assertRaises(ValueError): draft(self.bundle,req,self.now)
        with self.assertRaises(ValueError): draft(self.bundle,self.request,self.now+timedelta(minutes=16))

    def test_manual_live_review(self):
        plan=activation(self.bundle,self.live,self.now)
        self.assertFalse(plan["automatic_publish"])
        self.assertFalse(plan["automatic_send"])
        sealed=seal(plan)
        self.assertEqual(verify_activation(sealed,self.bundle,self.live,sealed["sha256"],self.now),plan)
        changed=copy.deepcopy(self.live); changed["etag"]='W/"2"'
        with self.assertRaises(ValueError):
            verify_activation(sealed,self.bundle,changed,sealed["sha256"],self.now)
        for key,value in (("audience_count",1),("eligible_count",1),("audience_count",False),
                          ("journey_id","lead-nurture"),("native_status","Live"),
                          ("end_at",(self.now+timedelta(days=2)).isoformat())):
            req=copy.deepcopy(self.live); req[key]=value
            with self.assertRaises(ValueError): activation(self.bundle,req,self.now)
        req=copy.deepcopy(self.live); req["evidence"]["outbound_delivery_blocked"]["status"]="unknown"
        with self.assertRaises(ValueError): activation(self.bundle,req,self.now)

    def test_changed_bundle(self):
        (self.bundle/"campaign/journeys.json").write_text("{}")
        with self.assertRaises(ValueError): draft(self.bundle,self.request,self.now)
