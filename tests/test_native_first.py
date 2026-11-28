import copy
import sys
import tempfile
import unittest
import uuid
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/".github/skills/dynamics-demo"
sys.path.insert(0,str(SKILL/"scripts"))
from build_demo import build
from native_first import plan, next_operation, rows, CAPABILITIES, seal


class NativeFirstTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.bundle=Path(tmp.name)/"bundle"
        refs=SKILL/"references"
        build(refs/"context-example.json",self.bundle,refs/"config-example.json",
              refs/"campaign-config-example.json")
        ids=[r["contact_id"] for r in rows(self.bundle,"contacts")][:2]
        self.request={"target":dict(url="https://fictional.example.invalid",environment_id="fixture",
                      organization_id="fixture",tenant_id="fixture",identity="fixture",connection="fixture",
                      type="Sandbox",verified=True,evidence="fictional test"),
                      "capabilities":{k:{"status":"available","tool":"fictional-"+k,
                                         "evidence":"fictional test"} for k in CAPABILITIES},
                      "segment_members":{"newsletter-audience":ids,"manufacturing":ids[:1]},
                      "isolation_evidence":"fictional test"}

    def step(self,s,receipts):
        return next_operation(s,self.bundle,self.request,s["sha256"],receipts)

    def receipt(self,n,i):
        rb={"target":self.request["target"],"matches_approved_payload":True,"draft":True}
        record=str(uuid.UUID(int=i+1))
        if n["kind"]=="members":
            params=n["payload"]["parameters"]
            rb["member_ids"]=params["EntityIds"]
            record=params["SegmentId"]
        if n["kind"]=="journey":
            rb["segment_id"]=n["payload"]["segment_id"]
            rb["email_ids"]=n["payload"]["email_ids"]
            rb["steps"]=n["payload"]["resolved_steps"]
        return {"operation_id":n["id"],"status":"verified","record_id":record,
                "readback":rb,"evidence":"fictional readback"}

    def test_graph_and_real_reference_resolution(self):
        p=plan(self.bundle,self.request)
        self.assertFalse(p["automatic_publish"])
        s=seal(p)
        receipts=[]
        seen={}
        while True:
            result=self.step(s,receipts)
            if result["status"]!="next":
                break
            n=result["operation"]
            seen[n["id"]]=n
            receipts.append(self.receipt(n,len(receipts)))
        self.assertEqual(result["status"],"partial")
        self.assertIn("journey:newsletter",result["native_ids"])
        self.assertEqual(seen["journey:newsletter"]["payload"]["segment_id"],
                         result["native_ids"]["segment:newsletter-audience"])
        self.assertEqual(seen["journey:newsletter"]["payload"]["email_ids"]["newsletter"],
                         result["native_ids"]["email:newsletter"])
        self.assertEqual(seen["segment:newsletter-audience"]["payload"]["fields"]["statuscode"],2)
        self.assertEqual(len(seen["members:newsletter-audience"]["payload"]["parameters"]["EntityIds"]),2)
        self.assertNotIn("journey:lead-nurture",seen)

    def test_blockers_and_receipts(self):
        req=copy.deepcopy(self.request)
        req["capabilities"]["segment_create"]["status"]="unknown"
        p=plan(self.bundle,req)
        self.assertTrue(next(n for n in p["nodes"] if n["id"]=="journey:newsletter")["blocked_reason"])
        req["segment_members"]["newsletter-audience"]=["not-in-batch"]
        with self.assertRaises(ValueError): plan(self.bundle,req)
        s=seal(plan(self.bundle,self.request))
        n=self.step(s,[])["operation"]
        r=self.receipt(n,0)
        r["status"]="unknown"
        self.assertEqual(self.step(s,[r])["status"],"stopped")
        r["status"]="verified"; r["readback"]["matches_approved_payload"]=False
        with self.assertRaises(ValueError): self.step(s,[r])
        self.request["target"]["identity"]="changed"
        with self.assertRaises(ValueError): self.step(s,[])
