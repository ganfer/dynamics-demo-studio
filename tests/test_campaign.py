import copy,json,sys,tempfile,unittest
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'.github/skills/dynamics-demo'
sys.path.insert(0,str(root/'scripts'))
from render_campaign import generate,validate
class CampaignTests(unittest.TestCase):
 def setUp(self): self.config=root/'references/campaign-config-example.json'; self.c=json.loads(self.config.read_text())
 def test_render(self):
  with tempfile.TemporaryDirectory() as tmp:
   out=Path(tmp)/'campaign'; generate(self.config,out)
   manifest=json.loads((out/'campaign-manifest.json').read_text()); self.assertEqual(manifest['counts']['journeys'],4); self.assertFalse(manifest['nativeImport']); self.assertTrue((out/'emails/newsletter.html').exists()); self.assertIn('fieldset disabled',(out/'form-webinar-registration.html').read_text()); self.assertIn('page-webinar.html',(out/'index.html').read_text()); self.assertNotIn('<form ',(out/'page-webinar.html').read_text())
 def test_missing_message(self):
  self.c['journeys'][0]['steps'][0]['messageId']='missing'
  with self.assertRaises(ValueError): validate(self.c)
 def test_audience(self):
  self.c['forms'][1]['audience']='lead'
  with self.assertRaises(ValueError): validate(self.c)
 def test_missing_form(self):
  self.c['pages'][0]['formId']='missing'
  with self.assertRaises(ValueError): validate(self.c)
 def test_duplicate(self):
  self.c['segments'].append(copy.deepcopy(self.c['segments'][0]))
  with self.assertRaises(ValueError): validate(self.c)
