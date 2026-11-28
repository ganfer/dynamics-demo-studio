"""Assemble an offline demo bundle; no authentication, network or external packages."""
import argparse, json, shutil, tempfile
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from generate import run
from validate import validate
from render_campaign import generate as campaign
from provisioning import prepare

def build(context, out, data_config=None, campaign_config=None):
    out=Path(out).resolve(); archive=out.with_suffix(out.suffix+'.zip')
    if out.exists() or archive.exists(): raise FileExistsError('Use a new output directory and archive name')
    if not (data_config or campaign_config): raise ValueError('At least one generator configuration required')
    profile=json.loads(Path(context).read_text(encoding='utf-8'))
    if not isinstance(profile,dict) or not isinstance(profile.get('companyName'),str) or not profile['companyName'].strip(): raise ValueError('Customer context requires companyName')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.demo-',dir=out.parent) as tmp:
        stage=Path(tmp)/'bundle'; stage.mkdir(); counts={}; marketing={}
        shutil.copyfile(context,stage/'customer-context.json')
        if data_config:
            cfg=json.loads(Path(data_config).read_text(encoding='utf-8')); run(cfg,stage/'data'); counts=validate(stage/'data')
        if campaign_config:
            campaign(campaign_config,stage/'campaign')
            marketing=json.loads((stage/'campaign/campaign-manifest.json').read_text(encoding='utf-8'))['counts']
        setup=prepare(stage)
        summary={'mode':'offline','synthetic':True,'nativeDeployment':False,'dataValidated':bool(data_config),'dataCounts':counts,'marketingCounts':marketing,'guidedSetup':setup}
        (stage/'bundle-manifest.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
        (stage/'START-HERE.md').write_text('# Start here\n\nOpen demo-guide.md for the presentation flow. Review customer-context.json for evidence and assumptions. All data is synthetic; no native deployment has occurred.\n\n'+('Data: see data/manifest.json and CSV files.\n' if data_config else '')+('Campaign: open campaign/index.html and read campaign/SETUP.md. Forms are disabled previews.\n' if campaign_config else '')+'\nSee native-setup/ for guided native configuration recipes. No native import is implied.\n\nDo not publish or send. Keep this package in approved work storage.\n',encoding='utf-8')
        lines=['# Demo guide','', 'Fictional demo for '+profile['companyName'].replace('\n',' '),'','## Storyline','1. Introduce the customer context and distinguish verified facts from assumptions.','2. Discuss the business objective and desired outcome.']
        if data_config: lines+=['3. Walk through the synthetic customer records and relevant sales or transaction history.','4. For a Data scenario, compare the CRM and commerce sources; use the truth mapping to evaluate matching.','', '## Dataset counts']+[f'- {k}: {v}' for k,v in counts.items()]
        if campaign_config: lines+=['','## Marketing walkthrough','Open campaign/index.html and show branded messages, forms and journey concepts. Discuss audience, consent and native configuration. All assets are drafts.']+[f'- {k}: {v}' for k,v in marketing.items()]
        lines+=['','## Workshop questions','- Which business outcomes matter most?','- Which systems supply customer and transaction data?','- How are audience and consent rules governed?','- Which demo assumptions need customer confirmation?','','## Before native deployment','Verify the exact isolated sandbox, supported APIs, permissions, triggers and compliance. No native deployment in this bundle.']
        (stage/'demo-guide.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
        zpath=Path(tmp)/'bundle.zip'
        with ZipFile(zpath,'w',ZIP_DEFLATED) as z:
            for p in sorted(stage.rglob('*')):
                if p.is_file(): z.write(p,p.relative_to(stage))
        stage.rename(out); zpath.rename(archive)
    return archive

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--context',required=True); p.add_argument('--out',required=True); p.add_argument('--data-config'); p.add_argument('--campaign-config'); a=p.parse_args(); print(build(a.context,a.out,a.data_config,a.campaign_config))
