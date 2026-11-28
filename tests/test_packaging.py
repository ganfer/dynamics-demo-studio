import json, subprocess, sys, tempfile, unittest
from pathlib import Path
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/'.github/skills/dynamics-demo'
sys.path.insert(0,str(SKILL/'scripts'))
from build_demo import build

class PackagingTests(unittest.TestCase):
    def test_plugin_and_skill_layout(self):
        subprocess.run([sys.executable,str(ROOT/'package.py')],check=True)
        with ZipFile(ROOT/'dist/dynamics-demo-plugin.zip') as z:
            self.assertIsNone(z.testzip()); m=json.loads(z.read('manifest.json')); self.assertEqual(m['manifestVersion'],'1.28'); self.assertNotIn('agentConnectors',m); self.assertIn('skills/dynamics-demo/scripts/preflight.py',z.namelist())
            for item in m['agentSkills']: self.assertIn(item['folder'].removeprefix('./')+'/SKILL.md',z.namelist())
            for name,size in [('color.png',192),('outline.png',32)]:
                raw=z.read(name); self.assertEqual(raw[:8],b'\x89PNG\r\n\x1a\n'); self.assertEqual(int.from_bytes(raw[16:20],'big'),size); self.assertEqual(int.from_bytes(raw[20:24],'big'),size)
            self.assertFalse(any(x.endswith(('/dataverse.py','/ci_drafts.py')) for x in z.namelist()))
        with ZipFile(ROOT/'dist/dynamics-demo-skill.zip') as z:
            self.assertIsNone(z.testzip()); self.assertIn('SKILL.md',z.namelist()); self.assertIn('scripts/build_demo.py',z.namelist()); self.assertNotIn('scripts/dataverse.py',z.namelist()); self.assertIn('scripts/native_plan.py',z.namelist()); self.assertIn('scripts/journeys_pilot.py',z.namelist()); self.assertIn('scripts/email_deployment.py',z.namelist()); self.assertIn('scripts/native_first.py',z.namelist()); self.assertIn('scripts/ci_data_adoption.py',z.namelist()); self.assertIn('references/ci-data-adoption.md',z.namelist()); self.assertIn('references/native-first.md',z.namelist()); self.assertIn('references/native-emails.md',z.namelist()); self.assertIn('references/journeys-pilot.md',z.namelist()); self.assertIn('references/native-deployment.md',z.namelist()); self.assertIn('scripts/preflight.py',z.namelist()); self.assertIn('scripts/provisioning.py',z.namelist()); self.assertIn('scripts/rollback_plan.py',z.namelist()); self.assertIn('references/provisioning.md',z.namelist()); self.assertIn('references/rollback.md',z.namelist())
            for name in ('troubleshooting.md','setup-dataverse.md','setup-customer-insights.md','permissions.md','administrator-guide.md','preflight-example.json'): self.assertIn('references/'+name,z.namelist())
    def test_combined_bundle(self):
        refs=SKILL/'references'
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'demo'; archive=build(refs/'context-example.json',out,refs/'config-example.json',refs/'campaign-config-example.json')
            self.assertTrue(archive.exists())
            with ZipFile(archive) as z:
                self.assertIsNone(z.testzip()); self.assertIn('START-HERE.md',z.namelist()); self.assertIn('campaign/index.html',z.namelist()); self.assertIn('data/contacts.csv',z.namelist()); self.assertIn('demo-guide.md',z.namelist()); self.assertIn('native-setup/ci-data.json',z.namelist()); self.assertIn('native-setup/marketing.json',z.namelist()); m=json.loads(z.read('bundle-manifest.json')); self.assertFalse(m['nativeDeployment']); self.assertTrue(m['dataValidated'])
            with self.assertRaises(FileExistsError): build(refs/'context-example.json',out,refs/'config-example.json')
    def test_no_configs_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): build(SKILL/'references/context-example.json',Path(d)/'demo')
    def test_data_only(self):
        refs=SKILL/'references'
        with tempfile.TemporaryDirectory() as d:
            archive=build(refs/'context-example.json',Path(d)/'demo',refs/'config-example.json')
            with ZipFile(archive) as z:
                self.assertIn('data/contacts.csv',z.namelist()); self.assertNotIn('campaign/index.html',z.namelist())
