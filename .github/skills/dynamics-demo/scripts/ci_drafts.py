"""Experimental native CI Journeys draft adapter. Only documented segment and template APIs.
No publishing, sends, arbitrary actions, or automatically invented segment syntax/template IDs.
"""
import argparse, json, os, re
from pathlib import Path
from dataverse import Client, Dataverse, check, digest, dump, guid, load, origin, sandbox


def build_plan(config):
    allowed={'url','environment_id','organization_id','segments','journeys'}
    check(set(config)<=allowed,'Unknown config fields')
    plan={'version':'0.4.0','url':origin(config['url']),'environment_id':guid(config['environment_id']),'organization_id':guid(config['organization_id']),'segments':[],'journeys':[],'warnings':['Drafts only. Segment query and template must already have been checked by the operator in this environment. No automatic binding to new emails.','Non-idempotent create operations; do not retry a partial run.']}
    for s in config.get('segments',[]):
        check(set(s)=={'name','query','base_entity'},'Unexpected segment fields')
        check(s['base_entity'] in ('contact','lead'),'Unsupported segment audience')
        check(isinstance(s['name'],str) and 0<len(s['name'])<=100,'Invalid segment name')
        check(isinstance(s['query'],str) and 0<len(s['query'])<=20000 and s['query'].lstrip().startswith('PROFILE('+s['base_entity']+')'),'Provide a verified native segment query for the chosen audience')
        plan['segments'].append({'definition':{'msdynmkt_segmentquery':s['query'],'statecode':0,'statuscode':723270001},'entity':{'msdynmkt_displayname':s['name'],'msdynmkt_type':11,'msdynmkt_source':12,'msdynmkt_baseentitylogicalname':s['base_entity'],'statecode':1,'statuscode':2}})
    for j in config.get('journeys',[]):
        check(set(j)=={'name','template_id'},'Unexpected journey fields; template changes are not supported in this release')
        check(isinstance(j['name'],str) and 0<len(j['name'])<=100,'Invalid journey name')
        plan['journeys'].append({'msdynmkt_journeytemplateid':guid(j['template_id']),'msdynmkt_journeyname':j['name'],'msdynmkt_createmode':'Draft'})
    check(0<len(plan['segments'])+len(plan['journeys'])<=20,'Pilot limit: 1–20 draft assets')
    return plan


def extract_id(header, data, entity_set, primary):
    if header:
        match=re.search(r'/'+entity_set+r'\(([0-9a-fA-F-]{36})\)$',header)
        check(bool(match),'Unexpected entity ID response'); return guid(match.group(1))
    check(primary in data,'Creation response missing ID; stop and reconcile manually'); return guid(data[primary])


def apply(dv, plan, sha, log):
    check(digest(plan)==sha,'Plan changed; obtain new approval')
    check(dv.identity()==plan['organization_id'] and dv.org_url==plan['url'],'Organization mismatch')
    with Path(log).open('x',encoding='utf-8') as f:
        def record(data):
            f.write(json.dumps(data)+'\n'); f.flush(); os.fsync(f.fileno())
        record({'event':'start','organization_id':plan['organization_id'],'sha256':sha})
        for s in plan['segments']:
            name=s['entity']['msdynmkt_displayname']; record({'event':'intent','type':'segment_definition','name':name})
            data, header=dv.request('msdynmkt_segmentdefinitions','POST',s['definition'],capture_entity_id=True)
            sid=extract_id(header,data,'msdynmkt_segmentdefinitions','msdynmkt_segmentdefinitionid'); record({'event':'created','type':'segment_definition','id':sid})
            payload=dict(s['entity'],msdynmkt_sourcesegmentuid=sid); record({'event':'intent','type':'segment','name':name})
            data, header=dv.request('msdynmkt_segments','POST',payload,capture_entity_id=True)
            eid=extract_id(header,data,'msdynmkt_segments','msdynmkt_segmentid'); record({'event':'created','type':'segment','id':eid})
        for j in plan['journeys']:
            record({'event':'intent','type':'journey','name':j['msdynmkt_journeyname']})
            result=dv.request('msdynmkt_CreateJourneyFromTemplate','POST',j)
            jid=guid(result['msdynmkt_journeyid']); valid=result.get('msdynmkt_isvalid') is True
            record({'event':'created','type':'journey','id':jid,'validation_passed':valid})
            check(valid,'Journey draft created but native validation failed; review errors in tenant, do not retry')
        record({'event':'complete'})


def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='command',required=True)
    for c in ('plan','apply'):
        s=sub.add_parser(c); s.add_argument('--config',required=True)
        if c=='plan': s.add_argument('--out',required=True)
        else: s.add_argument('--approve-sha256',required=True); s.add_argument('--log',required=True); s.add_argument('--confirm-isolated-sandbox',action='store_true',required=True)
    a=p.parse_args(); plan=build_plan(load(a.config)); sha=digest(plan)
    if a.command=='plan': dump(a.out,plan); print(sha); return
    check(sha==a.approve_sha256,'Plan changed; obtain new approval')
    dv=Dataverse(plan['url'],os.environ.get('DATAVERSE_ACCESS_TOKEN')); sandbox(Client('https://api.powerplatform.com',os.environ.get('POWER_PLATFORM_ACCESS_TOKEN')),dv,plan['environment_id']); apply(dv,plan,sha,a.log)

if __name__=='__main__': main()
