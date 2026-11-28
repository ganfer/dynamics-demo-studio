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
from ci_data_adoption import assess
from native_first import cleanup_review
from datetime import datetime, timezone, timedelta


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
            rb["group_id"]=params["GroupId"]
            if n["payload"]["effect"]=="verify_empty_group_only":
                rb["read_only"]=True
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
        branch=seen["journey:newsletter"]["payload"]["resolved_steps"][1]
        self.assertEqual(branch["rule"]["messageId"],result["native_ids"]["email:newsletter"])
        self.assertEqual(branch["rule"]["timeoutHours"],72)
        self.assertEqual(branch["yes"][0]["messageId"],result["native_ids"]["email:lead-nurturing"])
        profiles=[{"source_id":row["contact_id"],"contact_guid":result["native_ids"]["contact:"+row["contact_id"]],
                   "profile_id":str(uuid.uuid5(uuid.NAMESPACE_DNS,row["contact_id"])),
                   "email":row["email"],"evidence":"fictional readback"}
                  for row in rows(self.bundle,"contacts")]
        obs={"target":self.request["target"],"configured":True,"evidence":"fictional","profiles":profiles}
        def check(observation):
            return assess(self.bundle,s,self.request,s["sha256"],receipts,observation)
        self.assertEqual(check(obs)["status"],"verified")
        self.assertEqual(check(dict(obs,profiles=profiles[:-1]))["status"],"pending_refresh_or_lookup")
        self.assertEqual(check(dict(obs,configured=False,profiles=[]))["status"],"setup_required")
        bad=copy.deepcopy(obs); bad["profiles"][0]["email"]="wrong@example.invalid"
        with self.assertRaises(ValueError): check(bad)
        bad=copy.deepcopy(obs); bad["profiles"][0]["contact_guid"]=profiles[1]["contact_guid"]
        with self.assertRaises(ValueError): check(bad)
        bad=copy.deepcopy(obs); bad["profiles"][0]["profile_id"]=profiles[1]["profile_id"]
        with self.assertRaises(ValueError): check(bad)
        bad_receipts=copy.deepcopy(receipts)
        i=next(i for i,r in enumerate(bad_receipts) if r["operation_id"]=="journey:newsletter")
        bad_receipts[i]["readback"]["steps"][1]["rule"]["timeoutHours"]=1
        with self.assertRaises(ValueError): self.step(s,bad_receipts)
        names=[r["name"] for r in rows(self.bundle,"accounts")]
        self.assertTrue(names[0].startswith("Avenquell Präzisionstechnik"))
        self.assertEqual(len(set(names)),len(names))

    def test_empty_static_group_is_read_only_and_group_matches(self):
        self.request["segment_members"]["newsletter-audience"]=[]
        s=seal(plan(self.bundle,self.request))
        receipts=[]
        while True:
            n=self.step(s,receipts)["operation"]
            if n["id"]=="members:newsletter-audience":
                break
            receipts.append(self.receipt(n,len(receipts)))
        self.assertIsNone(n["payload"]["api"])
        self.assertEqual(n["payload"]["effect"],"verify_empty_group_only")
        self.assertEqual(n["payload"]["parameters"]["EntityIds"],[])
        receipt=self.receipt(n,len(receipts))
        for field,value in (("read_only",False),("group_id",str(uuid.uuid4())),
                            ("member_ids",[str(uuid.uuid4())])):
            bad=copy.deepcopy(receipt)
            bad["readback"][field]=value
            with self.assertRaises(ValueError): self.step(s,receipts+[bad])
        self.assertEqual(self.step(s,receipts+[receipt])["status"],"next")

    def test_partial_failure_reports_previously_created_ids_and_pending(self):
        s=seal(plan(self.bundle,self.request))
        first=self.step(s,[])["operation"]
        receipt=self.receipt(first,0)
        second=self.step(s,[receipt])["operation"]
        failed=self.receipt(second,1)
        failed["status"]="unknown"
        result=self.step(s,[receipt,failed])
        self.assertEqual(result["status"],"stopped")
        self.assertFalse(result["automatic_retry"])
        self.assertEqual(result["native_ids"],{first["id"]:receipt["record_id"]})
        self.assertEqual(result["progress"]["verified"]["count"],1)
        self.assertEqual(result["progress"]["unresolved"]["operations"][0]["operation_id"],second["id"])
        self.assertGreater(result["progress"]["pending"]["count"],0)
        self.assertGreater(result["progress"]["blocked"]["count"],0)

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

    def test_cleanup_inventory_is_reverse_order_and_review_only(self):
        sealed=seal(plan(self.bundle,self.request))
        receipts=[]
        while True:
            result=self.step(sealed,receipts)
            if result["status"]!="next":
                break
            receipt=self.receipt(result["operation"],len(receipts))
            receipt["readback"]["etag"]="fictional-version"
            receipts.append(receipt)
        now=datetime.now(timezone.utc)
        observations={key:{"target":self.request["target"],"record_id":rid,
            "etag":"fictional-version","observed_at":now.isoformat(),"evidence":"fictional review",
            "ownership_verified":True,"external_dependencies_absent":True,"cascade_safe":True,
            "lifecycle_reviewed":True,"side_effects_reviewed":True} for key,rid in result["native_ids"].items()}
        def review(obs, rec=receipts):
            return cleanup_review(sealed,self.bundle,self.request,sealed["sha256"],rec,obs,now)["plan"]
        good=review(observations)
        self.assertEqual(good["status"],"manual_review_required")
        self.assertFalse(good["write_authorized"])
        self.assertFalse(good["automatic_delete"])
        keys=[x["operation_id"] for x in good["manual_review_order"]]
        self.assertEqual(keys,list(reversed(list(result["native_ids"]))))
        self.assertTrue(any(k.startswith("journey:") for k in keys))
        self.assertFalse(any(k.startswith("members:") for k in keys))
        key=keys[0]
        for field,value in (("etag","changed"),("cascade_safe",False),
                            ("observed_at",(now-timedelta(minutes=16)).isoformat())):
            bad=copy.deepcopy(observations); bad[key][field]=value
            self.assertEqual(review(bad)["manual_review_order"],[])
        self.assertEqual(review({})["status"],"blocked")
        self.assertEqual(review({},receipts[:1])["status"],"blocked")
        bad=copy.deepcopy(observations); bad[key]["target"]={}
        with self.assertRaises(ValueError): review(bad)
