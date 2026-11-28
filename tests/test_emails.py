import importlib.util,json,tempfile,unittest
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'.github/skills/dynamics-demo'
spec=importlib.util.spec_from_file_location('render_emails',root/'scripts/render_emails.py'); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
class Emails(unittest.TestCase):
    def test_example(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'out'; mod.generate(root/'references/email-config-example.json',out)
            self.assertEqual(len(list(out.glob('*.html'))),3)
            for p in out.glob('*.html'):
                h=p.read_text(); self.assertIn('#006B72',h); self.assertIn('NICHT SENDEN',h); self.assertNotIn('href=',h); self.assertNotIn('<script',h)
            self.assertEqual(json.loads((out/'email-manifest.json').read_text())[0]['status'],'draft_only')
    def test_escape(self):
        c=json.loads((root/'references/email-config-example.json').read_text()); c['messages'][0]['headline']='<script>alert(1)</script>'
        self.assertIn('&lt;script&gt;',mod.render(c['brand'],c['messages'][0]))
    def test_bad_color(self):
        with self.assertRaises(ValueError): mod.color('red; background:url(x)')
    def test_asset_escape(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): mod.asset({'localFile':'../x.png','approvedForDemo':True},Path(d),Path(d),'logo')
