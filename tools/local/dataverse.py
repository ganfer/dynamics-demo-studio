"""Experimental local Dataverse adapter. No dependencies, no update/delete/publish.
Use only with an approved, isolated sandbox and explicit human approval.
"""
import argparse, csv, hashlib, json, math, os, re, time, uuid
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError
import sys

# Shared offline validator lives in the portable skill; this adapter is source-only.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '.github/skills/dynamics-demo/scripts'))
from validate import validate

TABLES = ('account', 'contact', 'opportunity')
NAME = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')

def check(ok, message):
    if not ok: raise ValueError(message)

def guid(value): return str(uuid.UUID(str(value)))
def origin(url):
    p = urlsplit(url)
    check(p.scheme == 'https' and p.netloc == p.hostname and p.path in ('','/') and not p.query and not p.fragment and bool(re.fullmatch(r'[a-z0-9-]+\.crm[0-9]*\.dynamics\.com', p.hostname or '')), 'Only commercial Dataverse HTTPS organization URLs are accepted')
    return 'https://' + p.hostname

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()).hexdigest()

def dump(path, value):
    with Path(path).open('x', encoding='utf-8') as f: json.dump(value, f, indent=2, ensure_ascii=False, allow_nan=False)

def load(path): return json.loads(Path(path).read_text(encoding='utf-8'))

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs): return None

class Client:
    def __init__(self, url, token):
        self.url = url.rstrip('/'); self.token = token
        check(bool(token), 'Missing approved access token in environment variable')
        self.opener = build_opener(NoRedirect())
    def request(self, path, method='GET', body=None, headers=None, capture_entity_id=False):
        url = self.url + '/' + path.lstrip('/') if not path.startswith('https://') else path
        check(url.startswith(self.url + '/'), 'Refusing cross-origin request')
        h = {'Authorization': 'Bearer '+self.token, 'Accept':'application/json','Content-Type':'application/json','OData-Version':'4.0','OData-MaxVersion':'4.0'}
        h.update(headers or {})
        for attempt in range(4):
            try:
                with self.opener.open(Request(url, data=None if body is None else json.dumps(body, allow_nan=False).encode(), headers=h, method=method), timeout=30) as r:
                    data = r.read(); result = json.loads(data) if data else {}
                    if capture_entity_id: return result, r.headers.get('OData-EntityId')
                    return result
            except HTTPError as e:
                # Retry explicit throttling only; never retry an ambiguous write failure.
                if e.code == 429 and attempt < 3:
                    try: delay = int(e.headers.get('Retry-After','5'))
                    except ValueError: delay = 5
                    if 0 <= delay <= 60: time.sleep(delay); continue
                raise RuntimeError(f'HTTP {e.code} during {method}; stopped (response body omitted)') from None
    def pages(self, path):
        rows=[]; seen=set()
        while path:
            check(path not in seen and len(seen)<1000, 'Invalid pagination'); seen.add(path)
            result=self.request(path); rows.extend(result['value']); path=result.get('@odata.nextLink') or result.get('nextLink')
        return rows

class Dataverse(Client):
    def __init__(self, url, token):
        self.org_url=origin(url); super().__init__(self.org_url+'/api/data/v9.2', token)
    def identity(self): return guid(self.request('WhoAmI')['OrganizationId'])
    def discover(self, names):
        result={'url':self.org_url,'organization_id':self.identity(),'tables':{}}
        for name in names:
            check(NAME.fullmatch(name), 'Invalid table name')
            root=f"EntityDefinitions(LogicalName='{name}')"
            table=self.request(root+'?$select=LogicalName,EntitySetName,PrimaryIdAttribute,PrimaryNameAttribute,OwnershipType')
            table['attributes']=self.pages(root+'/Attributes?$select=LogicalName,AttributeType,IsValidForCreate,RequiredLevel,IsPrimaryId,IsLogical')
            by_name={a['LogicalName']:a for a in table['attributes']}
            for kind, select in {'String':'MaxLength','Memo':'MaxLength','Integer':'MinValue,MaxValue','Decimal':'MinValue,MaxValue','Money':'MinValue,MaxValue','Double':'MinValue,MaxValue','Picklist':'LogicalName','State':'LogicalName','Status':'LogicalName'}.items():
                if not any(a.get('AttributeType')==kind and a.get('IsValidForCreate') is True for a in by_name.values()): continue
                extra='&$expand=OptionSet($select=Options)' if kind in ('Picklist','State','Status') else ''
                details=self.pages(root+f'/Attributes/Microsoft.Dynamics.CRM.{kind}AttributeMetadata?$select=LogicalName,{select}&$filter=IsValidForCreate eq true'+extra if select!='LogicalName' else root+f'/Attributes/Microsoft.Dynamics.CRM.{kind}AttributeMetadata?$select=LogicalName&$filter=IsValidForCreate eq true'+extra)
                for detail in details:
                    if detail['LogicalName'] in by_name: by_name[detail['LogicalName']].update({k:v for k,v in detail.items() if not k.startswith('@')})
            table['relationships']=self.pages(root+'/ManyToOneRelationships?$select=ReferencingAttribute,ReferencedEntity,ReferencingEntityNavigationPropertyName')
            result['tables'][name]=table
        return result
    def currency(self, iso):
        check(re.fullmatch('[A-Z]{3}',iso), 'Invalid ISO currency')
        rows=self.pages('transactioncurrencies?'+urlencode({'$select':'transactioncurrencyid,isocurrencycode','$filter':f"isocurrencycode eq '{iso}' and statecode eq 0"}))
        check(len(rows)==1, 'Expected exactly one active currency'); return guid(rows[0]['transactioncurrencyid'])

def sandbox(pp, dv, environment_id):
    # Separate audience token. Verify actual type via Power Platform API, never a name heuristic.
    eid=guid(environment_id)
    env=pp.request('environmentmanagement/environments/'+eid+'?api-version=2024-10-01')
    check(guid(env['id'])==eid and str(env['type']).lower()=='sandbox', 'Target is not a verified Sandbox')
    check(origin(env['url'])==dv.org_url and guid(env['dataverseId'])==dv.identity(), 'Environment and Dataverse organization mismatch')
    return eid

def table(meta, name):
    t=meta['tables'][name]
    check(t['LogicalName']==name and NAME.fullmatch(t['EntitySetName']) and NAME.fullmatch(t['PrimaryIdAttribute']), 'Invalid metadata')
    return t

def attrs(t): return {a['LogicalName']:a for a in t['attributes']}

def field(t, payload, key, value):
    a=attrs(t).get(key,{})
    check(a.get('IsValidForCreate') is True and not a.get('IsLogical'), f'{t["LogicalName"]}.{key} is not writable')
    kind=a.get('AttributeType')
    if kind in ('String','Memo'):
        check(isinstance(value,str) and len(value.encode('utf-16-le'))//2 <= a['MaxLength'], f'Invalid length/type: {key}')
    elif kind=='Integer': check(type(value) is int and a['MinValue']<=value<=a['MaxValue'], f'Invalid integer: {key}')
    elif kind in ('Money','Double','Decimal'): check(type(value) in (int,float) and math.isfinite(value) and a['MinValue']<=value<=a['MaxValue'], f'Invalid numeric: {key}')
    elif kind=='Boolean': check(type(value) is bool, f'Invalid boolean: {key}')
    elif kind=='DateTime':
        from datetime import datetime
        datetime.fromisoformat(value.replace('Z','+00:00'))
    else: raise ValueError(f'Unsupported mapped type: {key} ({kind})')
    payload[key]=value

def bind(t,payload,attribute,target,target_set,record_id):
    a=attrs(t).get(attribute,{})
    check(a.get('IsValidForCreate') is True, f'Lookup not writable: {attribute}')
    rel=[r for r in t['relationships'] if r['ReferencingAttribute']==attribute and r['ReferencedEntity']==target]
    check(len(rel)==1, f'Ambiguous/missing lookup: {attribute} -> {target}')
    nav=rel[0]['ReferencingEntityNavigationPropertyName']
    check(NAME.fullmatch(nav) and NAME.fullmatch(target_set), 'Invalid navigation metadata')
    payload[nav+'@odata.bind']=f'/{target_set}({guid(record_id)})'

def build_plan(directory, meta, environment_id, currency_id=None, include_opportunities=False):
    validate(directory); manifest=load(directory/'manifest.json'); batch=uuid.UUID(manifest['batch_id']); config=load(directory/'config.json')
    check(manifest.get('version')=='0.2.0','Regenerate legacy dataset for batch-safe import')
    plan={'version':'0.4.0','url':origin(meta['url']),'organization_id':guid(meta['organization_id']),'environment_id':guid(environment_id),'batch_id':str(batch),'operations':[],'skipped':{},'warnings':['External automations may run on create. Review and isolate the sandbox before approval.','No updates, deletes, publication or consent creation.']}
    def read(name):
        with (directory/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
    def rowid(name, logical): return str(uuid.uuid5(batch,name+':'+logical))
    def add(t, row, p, supplied):
        # Required custom fields need explicit mapping; do not fabricate values. Known server-generated/system defaults are not guessed.
        server={'ownerid','owningbusinessunit','createdon','createdby','modifiedon','modifiedby','statecode','statuscode','transactioncurrencyid','exchangerate',t['PrimaryIdAttribute']}
        missing=[a['LogicalName'] for a in t['attributes'] if a.get('IsValidForCreate') is True and not a.get('IsLogical') and (a.get('RequiredLevel') or {}).get('Value') in ('ApplicationRequired','SystemRequired') and a['LogicalName'] not in supplied|set(p)|server]
        check(not missing, f'Unmapped required fields on {t["LogicalName"]}: {", ".join(sorted(missing))}')
        plan['operations'].append({'table':t['LogicalName'],'entity_set':t['EntitySetName'],'primary_id':t['PrimaryIdAttribute'],'id':rowid(t['LogicalName'],row),'logical_id':row,'payload':p})
    at,ct=table(meta,'account'),table(meta,'contact')
    for a in read('accounts'):
        p={}; field(at,p,'name',a['name']); field(at,p,'numberofemployees',int(a['employee_count'])); add(at,a['account_id'],p,set())
    for c in read('contacts'):
        p={}
        for k,v in [('firstname',c['first_name']),('lastname',c['last_name']),('emailaddress1',c['email']),('jobtitle',c['job_title'])]:
            if v: field(ct,p,k,v)
        for k in ('donotemail','donotbulkemail','donotphone','donotfax','donotpostalmail'): field(ct,p,k,True)
        if c['account_id']: bind(ct,p,'parentcustomerid','account',at['EntitySetName'],rowid('account',c['account_id']))
        add(ct,c['contact_id'],p,{'parentcustomerid'} if c['account_id'] else set())
    for o in read('opportunities'):
        if not include_opportunities or o['status']!='Open':
            reason='opportunities_disabled' if not include_opportunities else 'closed_opportunities'; plan['skipped'][reason]=plan['skipped'].get(reason,0)+1; continue
        ot=table(meta,'opportunity'); p={}
        for k,v in [('name',o['name']),('estimatedvalue',float(o['amount'])),('isrevenuesystemcalculated',False),('estimatedclosedate',o['close_date']+'T00:00:00Z')]: field(ot,p,k,v)
        bind(ot,p,'transactioncurrencyid','transactioncurrency','transactioncurrencies',currency_id)
        bind(ot,p,'parentcontactid','contact',ct['EntitySetName'],rowid('contact',o['contact_id']))
        supplied={'transactioncurrencyid','parentcontactid'}
        if o['account_id']:
            bind(ot,p,'parentaccountid','account',at['EntitySetName'],rowid('account',o['account_id'])); supplied.add('parentaccountid')
        add(ot,o['opportunity_id'],p,supplied)
    for name in ('products','events','registrations','transactions','crm_customers','commerce_customers','unification_truth'): plan['skipped'][name]=manifest['counts'][name]
    plan['warnings'].append('Industry choice, product lines and historical created/closed state are not imported. All omitted tables stay offline.')
    check(len(plan['operations'])<=2000,'Pilot limit: 2000 creates per plan')
    return plan

def apply(dv, plan, expected_digest, log):
    check(digest(plan)==expected_digest,'Plan changed; obtain new approval')
    check(dv.identity()==plan['organization_id'] and dv.org_url==plan['url'],'Organization mismatch')
    # New journal required; one attempt per operation. Existing ID collision stops without updating.
    with Path(log).open('x',encoding='utf-8') as f:
        def record(data):
            f.write(json.dumps(data)+'\n'); f.flush(); os.fsync(f.fileno())
        record({'event':'start','batch_id':plan['batch_id'],'organization_id':plan['organization_id'],'plan_sha256':expected_digest})
        for op in plan['operations']:
            target=f"{op['entity_set']}({op['id']})"; record({'event':'intent','table':op['table'],'id':op['id']})
            # If-None-Match prevents update of existing rows. No action endpoints.
            dv.request(target,'PATCH',op['payload'],{'If-None-Match':'*'})
            record({'event':'created_unverified','table':op['table'],'id':op['id']})
            actual=dv.request(target)
            check(isinstance(actual,dict) and guid(actual[op['primary_id']])==op['id'] and bool(actual.get('@odata.etag')), 'Record readback unavailable or mismatched')
            for key,value in op['payload'].items():
                if key.endswith('@odata.bind'):
                    # Resolve the lookup from the original navigation metadata rather than guessing.
                    nav=key.removesuffix('@odata.bind')
                    candidates=[a for a in ('parentcustomerid','parentaccountid','parentcontactid','transactioncurrencyid') if nav==a or nav.startswith(a+'_')]
                    check(len(candidates)==1 and guid(actual.get('_'+candidates[0]+'_value'))==guid(value.split('(')[-1].rstrip(')')), 'Lookup readback mismatch')
                elif isinstance(value,(str,int,float,bool)) and key!='estimatedclosedate':
                    check(actual.get(key)==value,'Scalar readback mismatch: '+key)
                elif key=='estimatedclosedate':
                    check(str(actual.get(key,'')).startswith(value[:10]),'Close date readback mismatch')
            record({'event':'created_verified','table':op['table'],'id':op['id'],'etag':actual['@odata.etag']})
        record({'event':'complete'})

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='command',required=True)
    d=sub.add_parser('discover'); d.add_argument('--url',required=True); d.add_argument('--tables',nargs='+',default=list(TABLES)); d.add_argument('--out',required=True)
    for command in ('plan','apply'):
        s=sub.add_parser(command); s.add_argument('--url',required=True); s.add_argument('--environment-id',required=True); s.add_argument('--dataset',type=Path,required=True); s.add_argument('--opportunities',action='store_true')
        if command=='plan': s.add_argument('--out',required=True); s.add_argument('--metadata'); s.add_argument('--currency-id')
        else: s.add_argument('--approve-sha256',required=True); s.add_argument('--log',required=True); s.add_argument('--confirm-isolated-sandbox',action='store_true',required=True)
    a=p.parse_args(); url=origin(a.url)
    if a.command=='plan' and a.metadata:
        meta=load(a.metadata); check(origin(meta['url'])==url,'Metadata URL mismatch'); currency_id=a.currency_id
    else:
        dv=Dataverse(url,os.environ.get('DATAVERSE_ACCESS_TOKEN'))
        if a.command=='discover': dump(a.out,dv.discover(a.tables)); return
        if a.command=='apply': sandbox(Client('https://api.powerplatform.com',os.environ.get('POWER_PLATFORM_ACCESS_TOKEN')),dv,a.environment_id)
        meta=dv.discover(TABLES if a.opportunities else TABLES[:2]); currency_id=dv.currency(load(a.dataset/'config.json')['currency']) if a.opportunities else None
    plan=build_plan(a.dataset,meta,a.environment_id,currency_id,a.opportunities); sha=digest(plan)
    if a.command=='plan': dump(a.out,plan); print(json.dumps({'creates':len(plan['operations']),'skipped':plan['skipped'],'sha256':sha},indent=2))
    else:
        check(sha==a.approve_sha256,'Plan changed; obtain new approval')
        sandbox(Client('https://api.powerplatform.com',os.environ.get('POWER_PLATFORM_ACCESS_TOKEN')),dv,a.environment_id)
        apply(dv,plan,a.approve_sha256,a.log); print('Completed; see journal.')

if __name__=='__main__': main()
