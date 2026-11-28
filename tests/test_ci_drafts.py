import sys, tempfile, unittest, uuid
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'tools/local'))
from ci_drafts import build_plan, apply, extract_id
from dataverse import digest

class DraftTests(unittest.TestCase):
    def setUp(self):
        self.config={'url':'https://test.crm4.dynamics.com','environment_id':str(uuid.uuid4()),'organization_id':str(uuid.uuid4()),'segments':[{'name':'Demo','query':'PROFILE(contact).FILTER(ISNOTNULL(address1_county))','base_entity':'contact'}],'journeys':[{'name':'Demo journey','template_id':str(uuid.uuid4())}]}
    def test_draft_only(self):
        p=build_plan(self.config); self.assertEqual(p['segments'][0]['definition']['statuscode'],723270001); self.assertEqual(p['segments'][0]['entity']['statuscode'],2); self.assertEqual(p['journeys'][0]['msdynmkt_createmode'],'Draft')
        self.config['journeys'][0]['msdynmkt_createmode']='Publish'
        with self.assertRaises(ValueError): build_plan(self.config)
    def test_wrong_audience(self):
        self.config['segments'][0]['base_entity']='lead'
        with self.assertRaises(ValueError): build_plan(self.config)
    def test_native_writes_blocked(self):
        p=build_plan(self.config); dv=Mock(org_url=p['url'])
        with tempfile.TemporaryDirectory() as d:
            log=Path(d)/'log'
            with self.assertRaises(ValueError): apply(dv,p,digest(p),log)
            self.assertFalse(log.exists())
        dv.request.assert_not_called()
