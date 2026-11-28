"""Offline campaign kit: visual drafts and logical CI Journeys blueprints."""
import argparse
import json
import re
from pathlib import Path
from render_emails import generate as emails, text, color, contrast_ink, FONTS
from input_checks import shape

ID = re.compile(r'[a-z0-9][a-z0-9-]{0,79}')
KINDS = {'marketing','event-registration','preference-center'}
AUDIENCES = {'contact','lead','contact-and-lead','customer-profile'}

def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')

def indexed(items):
    result = {}
    for item in items:
        key = item['id']
        if not ID.fullmatch(key) or key in result: raise ValueError('Invalid or duplicate ID: '+key)
        result[key] = item
    return result

def validate(c):
    shape(c,'campaign-v2')
    brand = c['brand']
    for k in ('primaryColor','secondaryColor','backgroundColor'): color(brand[k])
    if brand['emailFont'] not in FONTS: raise ValueError('Unsupported font')
    groups = {k:indexed(c[k]) for k in ('messages','forms','pages','blocks','segments','journeys')}
    for f in c['forms']:
        if f['type'] not in KINDS or f['audience'] not in AUDIENCES-{'customer-profile'}: raise ValueError('Unsupported form')
        if f['type'] in {'event-registration','preference-center'} and f['audience'] != 'contact': raise ValueError('Expected contact preview')
        if not f['fields']: raise ValueError('Missing fields')
        for field in f['fields']:
            if field['type'] not in {'text','email','checkbox','select'}: raise ValueError('Unsupported field')
            if field['type']=='select' and not field.get('options'): raise ValueError('Missing options')
    for p in c['pages']:
        if p['formId'] not in groups['forms']: raise ValueError('Unknown form')
    for s in c['segments']:
        if s['audience'] not in AUDIENCES or not s['criteria']: raise ValueError('Invalid segment')
    for j in c['journeys']:
        entry=j['entry']; kind=entry['type']
        if j['audience'] not in AUDIENCES-{'contact-and-lead'}: raise ValueError('Invalid journey audience')
        if kind=='segment':
            if entry['segmentId'] not in groups['segments'] or groups['segments'][entry['segmentId']]['audience']!=j['audience']: raise ValueError('Unknown or incompatible segment')
        elif kind=='trigger':
            if entry['name'] not in {'Marketing Form Submitted','Event Registration Created','Contact Created'}: raise ValueError('Unsupported trigger blueprint')
            if entry['name']!='Contact Created':
                f=groups['forms'].get(entry.get('formId'))
                if not f or f['audience'] not in {j['audience'],'contact-and-lead'} or (entry['name']=='Event Registration Created' and f['type']!='event-registration'): raise ValueError('Unknown or incompatible trigger form')
            elif j['audience']!='contact': raise ValueError('Contact trigger requires contact')
        else: raise ValueError('Invalid entry')
        validate_steps(j['steps'],groups['messages'])
    return groups

def validate_steps(steps,messages,depth=0,budget=None,prior=None):
    prior=set(prior or ())
    if budget is None: budget=[100]
    if not isinstance(steps,list) or not steps or depth>4: raise ValueError('Invalid journey branch')
    for step in steps:
        budget[0]-=1
        if budget[0]<0: raise ValueError('Too many journey steps')
        kind=step['type']
        if kind=='email':
            if step['messageId'] not in messages: raise ValueError('Unknown message')
            prior.add(step['messageId'])
        elif kind=='wait':
            if type(step['hours']) is not int or not 1<=step['hours']<=8760: raise ValueError('Invalid wait')
        elif kind=='condition':
            text(step['label'])
            rule=step.get('rule')
            if rule is not None:
                if (not isinstance(rule,dict) or set(rule)!={'interaction','messageId','timeoutHours'}
                        or rule['interaction'] not in {'email_opened','email_link_clicked'}
                        or rule['messageId'] not in prior or type(rule['timeoutHours']) is not int
                        or not 1<=rule['timeoutHours']<=720): raise ValueError('Invalid interaction branch')
            validate_steps(step['yes'],messages,depth+1,budget,prior)
            validate_steps(step['no'],messages,depth+1,budget,prior)
        elif kind=='ab-test':
            if step['variantA'] not in messages or step['variantB'] not in messages or step['variantA']==step['variantB']: raise ValueError('Invalid A/B message variants')
            if type(step['percentA']) is not int or not 1<=step['percentA']<=99: raise ValueError('Invalid A/B split')
        else: raise ValueError('Unsupported step')

def preview_steps(steps,messages):
    items=[]
    for step in steps:
        kind=step['type']
        if kind=='email': label=text(messages[step['messageId']]['subject'])
        elif kind=='wait': label=str(step['hours'])+' h wait'
        elif kind=='condition':
            label=text(step['label'])+(' — '+text(step['rule']['interaction'])+' / '+text(messages[step['rule']['messageId']]['subject'])+' / '+str(step['rule']['timeoutHours'])+' h' if 'rule' in step else ' (logical condition)')+'<p>Yes</p><ol>'+preview_steps(step['yes'],messages)+'</ol><p>No</p><ol>'+preview_steps(step['no'],messages)+'</ol>'
        else:
            label='A/B concept: '+text(messages[step['variantA']]['subject'])+' / '+text(messages[step['variantB']]['subject'])+' ('+str(step['percentA'])+'% / '+str(100-step['percentA'])+'%)'
        items.append('<li>'+label+'</li>')
    return ''.join(items)

def form_preview(f, b):
    fields=[]
    for field in f['fields']:
        label=text(field['label']); kind=field['type']
        if kind=='select': control='<select disabled><option>—</option>'+''.join('<option>'+text(o)+'</option>' for o in field['options'])+'</select>'
        else: control=f'<input type="{kind}" disabled>'
        fields.append(f'<label>{label}{" *" if field.get("required") else ""}{control}</label>')
    return f'<section class="panel"><h2>{text(f["title"])}</h2><p>{text(f["intro"])}</p><fieldset disabled>{"".join(fields)}<button type="button" disabled>{text(f["buttonLabel"])}</button></fieldset><small>DEMO • No submission / Keine Übermittlung • Consent not bound</small></section>'

def page(b,title,content,logo=False):
    p=color(b['primaryColor']); s=color(b['secondaryColor']); bg=color(b['backgroundColor']); font=FONTS[b['emailFont']]
    brand=f'<img src="emails/assets/{logo}" alt="{text(b["companyName"])}" style="max-width:180px;max-height:72px">' if logo else text(b['companyName'])
    language=b.get('language','de-DE')
    if not re.fullmatch(r'[a-zA-Z]{2,3}(?:-[a-zA-Z]{2,8})*',language): raise ValueError('Invalid language')
    return f'''<!doctype html><html lang="{language}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src 'self' file:; form-action 'none'; base-uri 'none'"><title>{text(title)}</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:{bg};font-family:{font};color:#202020;line-height:1.55}}header,main,footer{{padding:24px max(5vw,16px)}}header{{background:white;border-top:6px solid {p};font-weight:bold;font-size:24px}}.hero{{background:{s};color:{contrast_ink(s)};padding:42px;border-radius:8px}}h1{{font-size:clamp(28px,5vw,44px);line-height:1.15}}main{{max-width:1000px;margin:auto}}.panel{{background:white;padding:26px;margin:24px 0;border-radius:8px}}fieldset{{border:0;padding:0}}label{{display:block;margin:12px 0}}input:not([type=checkbox]),select{{display:block;width:100%;padding:12px;border:1px solid #aaa;border-radius:4px}}input[type=checkbox]{{margin-left:10px}}button{{background:{p};color:{contrast_ink(p)};padding:14px 20px;border:0;border-radius:4px;font-weight:bold}}small{{display:block;margin-top:12px}}a{{color:inherit}}footer{{font-size:13px}}.notice{{font-size:12px;font-weight:bold;letter-spacing:.05em}}
</style></head><body><header>{brand}</header><main><p class="notice">DEMO DRAFT • NOT LIVE / NICHT LIVE</p>{content}</main><footer>{text(b['companyName'])} · Demo only · Privacy / Compliance: UNBOUND</footer></body></html>'''

def generate(config_path, out):
    config_path=Path(config_path).resolve(); out=Path(out); c=json.loads(config_path.read_text(encoding='utf-8')); groups=validate(c); b=c['brand']
    out.mkdir(parents=True,exist_ok=False)
    emails(config_path,out/'emails',allow_empty=True)
    logo=next((p.name for p in (out/'emails/assets').glob('logo.*')),False)
    links=[]
    def add(filename, title, content):
        (out/filename).write_text(page(b,title,content,logo),encoding='utf-8'); links.append((filename,title))
    for f in c['forms']: add('form-'+f['id']+'.html',f['title'],form_preview(f,b))
    for p in c['pages']:
        content=f'<div class="hero"><h1>{text(p["title"])}</h1><p>{text(p["intro"])}</p></div>'+''.join(f'<section class="panel"><h2>{text(s["heading"])}</h2><p>{text(s["body"])}</p></section>' for s in p['sections'])+form_preview(groups['forms'][p['formId']],b)
        add('page-'+p['id']+'.html',p['title'],content)
    for block in c['blocks']:
        fragment=f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="font-family:{FONTS[b["emailFont"]]};"><tr><td style="padding:24px;background:{color(b["secondaryColor"])};color:{contrast_ink(b["secondaryColor"])};"><h2>{text(block["title"])}</h2><p>{text(block["body"])}</p></td></tr></table>'
        (out/('block-'+block['id']+'.html')).write_text(fragment,encoding='utf-8'); links.append(('block-'+block['id']+'.html',block['title']))
    for m in c['messages']: links.append(('emails/'+m['id']+'.html',m['subject']))
    write_json(out/'brand-profile.json',b)
    for kind in ('forms','pages','blocks','segments','journeys'):
        write_json(out/(kind+'.json'),{'status':'draft_only','nativeImport':False,'items':c[kind],'tenantBindings':'UNBOUND'})
    content='<h1>'+text(c['campaignName'])+'</h1><section class="panel"><h2>Marketing assets</h2><ul>'+''.join(f'<li><a href="{path}">{text(title)}</a></li>' for path,title in links)+'</ul></section>'
    for j in c['journeys']:
        entry=j['entry']; label=entry.get('name',entry.get('segmentId',''))
        steps=preview_steps(j['steps'],groups['messages'])
        content+=f'<section class="panel"><h2>{text(j["title"])}</h2><p>{text(label)}</p><ol>{steps}</ol></section>'
    (out/'index.html').write_text(page(b,c['campaignName'],content,logo),encoding='utf-8')
    (out/'SETUP.md').write_text('''# CI Journeys setup (manual, draft only)
1. Review brand usage and factual claims. Import emails following emails/IMPORT.md.
2. Create native marketing forms under Channels > Forms. For event registration use the event Form tab. Map fields and matching rules; bind the event and native consent controls. The HTML previews are intentionally disabled and are NOT native form imports.
3. Configure the preference center through the compliance profile. Never infer or grant actual consent from synthetic data. Review purposes, topics and channels.
4. Recreate content blocks in the native designer; review markup. Use an approved CMS for landing pages and the official form embed snippet only after domain authorization and review.
5. Create segments from segments.json, mapping fields and values to environment metadata. Criteria are human-readable, not executable queries. Check membership with synthetic records only.
6. Create draft journeys from journeys.json. Resolve segment/trigger, exact event or form, email references, timing, re-entry, exclusions and compliance. Do not publish or send. Review cancellation and suppression before any authorized testing.
7. Configure native brand profiles and sender identity separately; brand-profile.json is visual guidance, not a native import.
8. Test in an approved sandbox. Do not host previews publicly or commit customer-specific assets to personal GitHub.

Microsoft documentation:
- https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/real-time-marketing-form-create
- https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/real-time-marketing-deploy-pages
- https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/real-time-marketing-preference-centers
- https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/journey-start
''',encoding='utf-8')

    write_json(out/'campaign-manifest.json',{'status':'draft_only','nativeImport':False,'liveOperations':False,'counts':{k:len(v) for k,v in groups.items()},'assets':[p.relative_to(out).as_posix() for p in sorted(out.rglob('*')) if p.is_file()]})

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--config',required=True); p.add_argument('--out',required=True); a=p.parse_args(); generate(a.config,a.out)
