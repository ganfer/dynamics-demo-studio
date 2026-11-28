import sys, tempfile, unittest, uuid
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'.github/skills/dynamics-demo/scripts'))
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
    def test_sequence(self):
        p=build_plan(self.config); dv=Mock(org_url=p['url']); dv.identity.return_value=p['organization_id']; ids=[str(uuid.uuid4()) for _ in range(3)]
        dv.request.side_effect=[({},f"{p['url']}/api/data/v9.2/msdynmkt_segmentdefinitions({ids[0]})"),({},f"{p['url']}/api/data/v9.2/msdynmkt_segments({ids[1]})"),{'msdynmkt_journeyid':ids[2],'msdynmkt_isvalid':True}]
        with tempfile.TemporaryDirectory() as d:
            log=Path(d)/'log'; apply(dv,p,digest(p),log); self.assertIn('complete',log.read_text())
        self.assertEqual(dv.request.call_args_list[1].args[2]['msdynmkt_sourcesegmentuid'],ids[0]); self.assertEqual(dv.request.call_count,3)
    def test_invalid_native_validation_stops(self):
        self.config['segments']=[]; p=build_plan(self.config); dv=Mock(org_url=p['url']); dv.identity.return_value=p['organization_id']; dv.request.return_value={'msdynmkt_journeyid':str(uuid.uuid4()),'msdynmkt_isvalid':False}
        with tempfile.TemporaryDirectory() as d:
            log=Path(d)/'log'
            with self.assertRaises(ValueError): apply(dv,p,digest(p),log)
            self.assertIn('"validation_passed": false',log.read_text()); self.assertNotIn('complete',log.read_text())
