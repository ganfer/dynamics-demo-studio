import json, sys, tempfile, unittest, uuid
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]; SKILL=ROOT/'.github/skills/dynamics-demo'; sys.path.insert(0,str(SKILL/'scripts')); sys.path.insert(0,str(ROOT/'tools/local'))
from dataverse import build_plan, apply, digest, sandbox, origin
from generate import run

def fixture():
    def attr(n,k):
        return {'LogicalName':n,'AttributeType':k,'IsValidForCreate':True,'MaxLength':300,'MinValue':0,'MaxValue':1e10}
    def t(name, fields, rel=()):
        return {'LogicalName':name,'EntitySetName':name+'s','PrimaryIdAttribute':name+'id','attributes':[attr(n,k) for n,k in fields.items()], 'relationships':[{'ReferencingAttribute':a,'ReferencedEntity':b,'ReferencingEntityNavigationPropertyName':c} for a,b,c in rel]}
    return {'url':'https://test.crm4.dynamics.com','organization_id':str(uuid.uuid4()),'tables':{
      'account':t('account',{'name':'String','numberofemployees':'Integer'}),
      'contact':t('contact',dict.fromkeys(['firstname','lastname','emailaddress1','jobtitle'],'String')|dict.fromkeys(['donotemail','donotbulkemail','donotphone','donotfax','donotpostalmail'],'Boolean')|{'parentcustomerid':'Customer'},[('parentcustomerid','account','parentcustomerid_account')]),
      'opportunity':t('opportunity',{'name':'String','estimatedvalue':'Money','isrevenuesystemcalculated':'Boolean','estimatedclosedate':'DateTime','transactioncurrencyid':'Lookup','parentaccountid':'Lookup','parentcontactid':'Lookup'},[('transactioncurrencyid','transactioncurrency','transactioncurrencyid'),('parentaccountid','account','parentaccountid'),('parentcontactid','contact','parentcontactid')])}}

class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.base=Path(self.tmp.name); self.data=self.base/'data'; self.meta=fixture(); self.env=str(uuid.uuid4()); self.currency=str(uuid.uuid4())
        run(json.loads((SKILL/'references/config-example.json').read_text()),self.data)
    def tearDown(self): self.tmp.cleanup()
    def plan(self,opp=False): return build_plan(self.data,self.meta,self.env,self.currency,opp)
    def test_reproducible_and_lookup(self):
        p=self.plan(True); self.assertEqual(digest(p),digest(self.plan(True))); ops=p['operations']; ids={o['id'] for o in ops if o['table']=='account'}
        c=next(o for o in ops if o['table']=='contact'); self.assertIn(c['payload']['parentcustomerid_account@odata.bind'].split('(')[1][:-1],ids); self.assertTrue(c['payload']['donotbulkemail']); self.assertIn('closed_opportunities',p['skipped'])
    def test_required_unknown_blocks(self):
        self.meta['tables']['contact']['attributes'].append({'LogicalName':'new_required','IsValidForCreate':True,'RequiredLevel':{'Value':'ApplicationRequired'}})
        with self.assertRaisesRegex(ValueError,'new_required'): self.plan()
    def test_field_length_blocks(self):
        self.meta['tables']['contact']['attributes'][0]['MaxLength']=1
        with self.assertRaisesRegex(ValueError,'length'): self.plan()
    def test_approval_and_create_only(self):
        p=self.plan(); dv=Mock(org_url=p['url']); dv.identity.return_value=p['organization_id']; log=self.base/'log'
        with self.assertRaises(ValueError): apply(dv,p,'bad',log)
        dv.request.assert_not_called()
        by_target={f"{o['entity_set']}({o['id']})":o for o in p['operations']}
        def request(target,method='GET',body=None,headers=None):
            if method=='PATCH': return {}
            op=by_target[target]
            result={op['primary_id']:op['id'],'@odata.etag':'W/"1"'}
            for key,value in op['payload'].items():
                if key.endswith('@odata.bind'):
                    result['_parentcustomerid_value']=value.split('(')[-1].rstrip(')')
                else: result[key]=value
            return result
        dv.request.side_effect=request
        apply(dv,p,digest(p),log)
        self.assertEqual(dv.request.call_count,2*len(p['operations']))
        self.assertTrue(all(c.args[1]=='PATCH' and c.args[3]=={'If-None-Match':'*'} for c in dv.request.call_args_list[::2]))
        self.assertIn('created_verified',log.read_text()); self.assertIn('complete',log.read_text())
    def test_collision_stops(self):
        p=self.plan(); dv=Mock(org_url=p['url']); dv.identity.return_value=p['organization_id']; dv.request.side_effect=RuntimeError('HTTP 412'); log=self.base/'log'
        with self.assertRaises(RuntimeError): apply(dv,p,digest(p),log)
        self.assertEqual(dv.request.call_count,1); self.assertNotIn('"event": "created"',log.read_text())
    def test_environment_guard(self):
        dv=Mock(org_url=self.meta['url']); dv.identity.return_value=self.meta['organization_id']; pp=Mock(); pp.request.return_value={'id':self.env,'type':'Production','url':dv.org_url,'dataverseId':dv.identity()}
        with self.assertRaises(ValueError): sandbox(pp,dv,self.env)
        pp.request.return_value['type']='Sandbox'; self.assertEqual(sandbox(pp,dv,self.env),self.env)
        pp.request.return_value['dataverseId']=str(uuid.uuid4())
        with self.assertRaises(ValueError): sandbox(pp,dv,self.env)
    def test_reject_url(self):
        for url in ('https://evil.com','https://x.crm.dynamics.com.evil.com','https://x.crm.dynamics.com@evil.com','http://x.crm.dynamics.com','https://x.crm.dynamics.com/path'):
            with self.assertRaises(ValueError): origin(url)

    def test_failed_readback_stops(self):
        p=self.plan(); dv=Mock(org_url=p['url']); dv.identity.return_value=p['organization_id']
        dv.request.side_effect=[{},{}]
        log=self.base/'log'
        with self.assertRaises((ValueError,KeyError)): apply(dv,p,digest(p),log)
        self.assertIn('created_unverified',log.read_text())
        self.assertNotIn('complete',log.read_text())
