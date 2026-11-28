"""Offline renderer for draft marketing emails. No sending, network or Dataverse writes."""
import argparse
import html
import json
import re
import shutil
from pathlib import Path

TYPES = {'newsletter','welcome','event-invitation','event-confirmation','event-reminder','event-follow-up','product-announcement','lead-nurturing','abandoned-cart','re-engagement','cross-selling','survey'}
FONTS = {'Arial':'Arial, Helvetica, sans-serif','Verdana':'Verdana, Arial, sans-serif','Georgia':'Georgia, Times New Roman, serif','Tahoma':'Tahoma, Arial, sans-serif','Segoe UI':'Segoe UI, Arial, sans-serif'}

def text(value):
    if not isinstance(value,str) or not value.strip(): raise ValueError('Non-empty text required')
    return html.escape(value,quote=True)

def color(value):
    if not isinstance(value,str) or not re.fullmatch(r'#[0-9a-fA-F]{6}',value): raise ValueError('Expected #RRGGBB')
    return value

def contrast_ink(value):
    rgb=[int(value[i:i+2],16)/255 for i in (1,3,5)]
    lum=sum(w*(c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4) for w,c in zip((.2126,.7152,.0722),rgb))
    return '#000000' if (lum+.05)/.05>=1.05/(lum+.05) else '#ffffff'

def asset(spec, base, out, name):
    if not spec: return None
    p=(base/spec['localFile']).resolve()
    if not p.is_relative_to(base.resolve()) or not p.is_file() or p.suffix.lower() not in {'.png','.jpg','.jpeg','.gif'}: raise ValueError('Asset must be a local raster image inside config directory')
    if spec.get('approvedForDemo') is not True: raise ValueError('Asset approval required')
    if p.stat().st_size>5_000_000: raise ValueError('Asset too large')
    with p.open('rb') as f: signature=f.read(12)
    valid={'.png':signature.startswith(b'\x89PNG\r\n\x1a\n'),'.jpg':signature.startswith(b'\xff\xd8\xff'),'.jpeg':signature.startswith(b'\xff\xd8\xff'),'.gif':signature.startswith((b'GIF87a',b'GIF89a'))}
    if not valid[p.suffix.lower()]: raise ValueError('Invalid image signature')
    rel=f'assets/{name}{p.suffix.lower()}'
    (out/'assets').mkdir(exist_ok=True)
    shutil.copyfile(p,out/rel)
    return rel

def render(brand, message, logo=None, hero=None):
    primary=color(brand['primaryColor']); secondary=color(brand['secondaryColor']); background=color(brand['backgroundColor'])
    ink=contrast_ink(primary); subink=contrast_ink(secondary); font=FONTS[brand['emailFont']]
    radius=brand.get('buttonRadius',0)
    if type(radius) is not int or not 0<=radius<=24: raise ValueError('buttonRadius must be 0..24')
    language=brand.get('language','de-DE')
    if not re.fullmatch(r'[a-zA-Z]{2,3}(?:-[a-zA-Z]{2,8})*',language): raise ValueError('Invalid language')
    german=language.lower().startswith('de')
    company=text(brand['companyName']); subject=text(message['subject']); preheader=text(message['preheader'])
    title=text(message['headline']); intro=text(message['intro']); cta=text(message['ctaLabel'])
    sections=message['sections']
    if not isinstance(sections,list) or not 1<=len(sections)<=8: raise ValueError('1..8 sections required')
    layout=message.get('layout')
    if layout is None:
        layout=('commerce' if message['type'] in ('cross-selling','abandoned-cart','product-announcement') else
                'event' if message['type'].startswith('event-') else 'welcome' if message['type']=='welcome' else 'editorial')
    if layout not in ('editorial','commerce','event','welcome','product-spotlight'): raise ValueError('Unsupported email layout')
    blocks=''.join(f'<tr><td style="padding:16px 28px;border-bottom:1px solid #dddddd;"><h2 style="font-size:20px;margin:0 0 8px;">{text(s["heading"])}</h2><p style="margin:0;line-height:1.6;">{text(s["body"])}</p></td></tr>' for s in sections)
    if layout=='commerce':
        # Stacked product cards remain usable in narrow/mobile email clients.
        blocks=''.join(f'<tr><td style="padding:12px 28px;"><table role="presentation" width="100%" cellpadding="18" cellspacing="0"><tr><td bgcolor="{secondary}" style="color:{subink};border-left:4px solid {primary};"><h2 style="margin:0 0 8px;font-size:21px;">{text(s["heading"])}</h2><p style="margin:0;line-height:1.6;">{text(s["body"])}</p></td></tr></table></td></tr>' for s in sections)
    elif layout=='event':
        blocks=''.join(f'<tr><td style="padding:16px 28px;"><table role="presentation" width="100%" cellspacing="0" cellpadding="12"><tr><td width="8" bgcolor="{primary}"></td><td><h2 style="font-size:20px;margin:0 0 8px;">{text(s["heading"])}</h2><p style="margin:0;">{text(s["body"])}</p></td></tr></table></td></tr>' for s in sections)
    elif layout=='welcome':
        blocks=''.join(f'<tr><td style="padding:18px 28px;"><h2 style="font-size:20px;margin:0 0 8px;color:#202020;">{i}. {text(s["heading"])}</h2><p style="margin:0;line-height:1.6;">{text(s["body"])}</p></td></tr>' for i,s in enumerate(sections,1))
    if layout=='product-spotlight':
        blocks=''.join(f'<tr><td style="padding:14px 28px;"><table role="presentation" width="100%" cellspacing="0" cellpadding="16"><tr><td bgcolor="{background}" style="color:{contrast_ink(background)};border-top:3px solid {primary};"><p style="font-size:12px;font-weight:bold;margin:0 0 8px;">0{i+1} /</p><h2 style="font-size:22px;margin:0 0 8px;">{text(s["heading"])}</h2><p style="margin:0;line-height:1.6;">{text(s["body"])}</p></td></tr></table></td></tr>' for i,s in enumerate(sections))
    logo_html=f'<img src="{logo}" alt="{company}" width="160" style="display:block;max-width:100%;height:auto;">' if logo else f'<strong style="font-size:24px;">{company}</strong>'
    hero_html=f'<tr><td><img src="{hero}" alt="{text(message["heroAlt"])}" width="600" style="display:block;width:100%;height:auto;"></td></tr>' if hero else ''
    draft='DEMO-ENTWURF – NICHT SENDEN' if german else 'DEMO DRAFT – DO NOT SEND'
    address='[Absenderadresse aus Compliance-Profil]' if german else '[Sender address from compliance profile]'
    preferences='[Abmeldung / Preference Center verknüpfen]' if german else '[Bind unsubscribe / preference center]'
    return f'''<!DOCTYPE html>
<html lang="{language}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{subject}</title></head>
<body data-demo-layout="{layout}" style="margin:0;padding:0;background:{background};font-family:{font};color:#202020;">
<div style="display:none;max-height:0;overflow:hidden;mso-hide:all;">{preheader}</div>
<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" bgcolor="{background}"><tr><td align="center" style="padding:20px 8px;">
<!--[if mso]><table role="presentation" width="600"><tr><td><![endif]-->
<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="max-width:600px;background:#ffffff;font-family:{font};">
<tr><td style="padding:22px 28px;border-top:6px solid {primary};">{logo_html}</td></tr>
<tr><td bgcolor="{secondary}" style="padding:36px 28px;color:{subink};"><p style="font-size:11px;margin:0 0 12px;">{draft}</p><h1 style="margin:0;font-size:32px;line-height:1.15;">{title}</h1></td></tr>
{hero_html}
<tr><td style="padding:24px 28px;line-height:1.6;">{intro}</td></tr>
{blocks}
<tr><td style="padding:28px;"><table role="presentation" cellspacing="0" cellpadding="0"><tr><td bgcolor="{primary}" style="padding:14px 22px;border-radius:{radius}px;color:{ink};font-weight:bold;">{cta}</td></tr></table></td></tr>
<tr><td style="padding:24px 28px;font-size:12px;line-height:1.6;border-top:1px solid #dddddd;">{company}<br>{address}<br>{preferences}<br>{draft}</td></tr>
</table><!--[if mso]></td></tr></table><![endif]-->
</td></tr></table></body></html>'''

def generate(config_path,out,allow_empty=False):
    config_path=Path(config_path).resolve(); out=Path(out)
    config=json.loads(config_path.read_text(encoding='utf-8')); brand=config['brand']; messages=config['messages']
    if not isinstance(messages,list) or not (0 if allow_empty else 1)<=len(messages)<=50: raise ValueError('1..50 messages required')
    ids=set()
    for m in messages:
        if m['type'] not in TYPES or not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,79}',m['id']) or m['id'] in ids: raise ValueError('Invalid or duplicate message id/type')
        ids.add(m['id']); render(brand,m)
    out.mkdir(parents=True,exist_ok=False)
    logo=asset(brand.get('logo'),config_path.parent,out,'logo')
    meta=[]
    for m in messages:
        hero=asset(m.get('hero'),config_path.parent,out,m['id']+'-hero')
        (out/(m['id']+'.html')).write_text(render(brand,m,logo,hero),encoding='utf-8')
        plain='\n\n'.join([m['headline'],m['intro']]+[s['heading']+'\n'+s['body'] for s in m['sections']]+[m['ctaLabel'],'DEMO-ENTWURF – NICHT SENDEN' if brand.get('language','de-DE').lower().startswith('de') else 'DEMO DRAFT – DO NOT SEND'])
        (out/(m['id']+'.txt')).write_text(plain,encoding='utf-8')
        meta.append({k:m[k] for k in ('id','type','subject','preheader','ctaLabel')}|{'status':'draft_only','ctaDestination':'UNBOUND','personalization':'UNBOUND','complianceProfile':'UNBOUND','messagePurpose':'REVIEW_REQUIRED'})
    (out/'brand-profile.json').write_text(json.dumps(brand,indent=2,ensure_ascii=False),encoding='utf-8')
    (out/'email-manifest.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False),encoding='utf-8')
    (out/'IMPORT.md').write_text('''# Draft email import checklist\n- Do not send these drafts. Review brand usage and all claims.\n- Create a new draft email in CI Journeys and paste HTML into the HTML tab.\n- Set subject and preheader from email-manifest.json.\n- Upload approved local assets to the tenant asset library and replace relative image paths in the Designer.\n- Replace the visual CTA with a native Button and bind a reviewed destination.\n- Configure sender, purpose, compliance profile, sender address, preference center/unsubscribe and personalization through native controls. Do not invent consent.\n- Review mobile and Outlook previews, validate in the tenant and use only approved test recipients. No live activation is implemented.\n''',encoding='utf-8')

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--config',required=True); parser.add_argument('--out',required=True); args=parser.parse_args(); generate(args.config,args.out)
