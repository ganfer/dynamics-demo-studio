import unittest,tempfile,json,sys,copy
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'.github/skills/dynamics-demo'
sys.path.insert(0,str(root/'scripts'))
from generate import run
from validate import validate
class GeneratorTest(unittest.TestCase):
    def setUp(self): self.config=json.loads((root/'references/config-example.json').read_text())
    def test_models_and_determinism(self):
        with tempfile.TemporaryDirectory() as t:
            for model in ('B2B','B2C','mixed'):
                c=copy.deepcopy(self.config); c['business_model']=model
                if model=='B2C': c['counts']['accounts']=0
                a=Path(t)/model; b=Path(t)/(model+'2'); run(c,a); run(c,b); counts=validate(a); validate(b)
                self.assertEqual(counts['contacts'],100); self.assertEqual(counts['crm_customers'],110)
                self.assertEqual({p.name:p.read_bytes() for p in a.glob('*.csv')},{p.name:p.read_bytes() for p in b.glob('*.csv')})
    def test_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'demo'; run(self.config,p); (p/'contacts.csv').write_text('broken'); self.assertRaises(ValueError,validate,p)
    def test_invalid_counts(self):
        with tempfile.TemporaryDirectory() as t:
            self.config['counts']['contacts']=0; self.assertRaises(ValueError,run,self.config,Path(t)/'demo')
    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertRaises(FileExistsError,run,self.config,Path(t))
