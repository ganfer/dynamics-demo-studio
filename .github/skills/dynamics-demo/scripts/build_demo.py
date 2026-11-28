"""Assemble an offline demo bundle; no authentication, network or external packages."""
import argparse, json, shutil, tempfile
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from generate import run
from validate import validate
from render_campaign import generate as campaign
from provisioning import prepare
from input_checks import context as check_context
from demo_guide import guide

def build(context, out, data_config=None, campaign_config=None):
    out=Path(out).resolve(); archive=out.with_suffix(out.suffix+'.zip')
    if out.exists() or archive.exists(): raise FileExistsError('Use a new output directory and archive name')
    if not (data_config or campaign_config): raise ValueError('At least one generator configuration required')
    profile=json.loads(Path(context).read_text(encoding='utf-8'))
    check_context(profile)
    language='en-US'
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.demo-',dir=out.parent) as tmp:
        stage=Path(tmp)/'bundle'; stage.mkdir(); counts={}; marketing={}
        shutil.copyfile(context,stage/'customer-context.json')
        if data_config:
            cfg=json.loads(Path(data_config).read_text(encoding='utf-8')); language=cfg['locale']; run(cfg,stage/'data'); counts=validate(stage/'data')
        if campaign_config:
            campaign_input=json.loads(Path(campaign_config).read_text(encoding='utf-8'))
            if campaign_input['brand']['companyName'].strip().casefold()!=profile['companyName'].strip().casefold(): raise ValueError('Campaign brand does not match customer context')
            language=campaign_input['brand'].get('language',language)
            campaign(campaign_config,stage/'campaign')
            marketing=json.loads((stage/'campaign/campaign-manifest.json').read_text(encoding='utf-8'))['counts']
        setup=prepare(stage)
        summary={'mode':'offline','synthetic':True,'nativeDeployment':False,'dataValidated':bool(data_config),'dataCounts':counts,'marketingCounts':marketing,'guidedSetup':setup}
        (stage/'bundle-manifest.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
        (stage/'START-HERE.md').write_text('# Start here\n\nOpen demo-guide.md for the presentation flow. Review customer-context.json for evidence and assumptions. All data is synthetic; no native deployment has occurred.\n\n'+('Data: see data/manifest.json and CSV files.\n' if data_config else '')+('Campaign: open campaign/index.html and read campaign/SETUP.md. Forms are disabled previews.\n' if campaign_config else '')+'\nSee native-setup/ for guided native configuration recipes. No native import is implied.\n\nDo not publish or send. Keep this package in approved work storage.\n',encoding='utf-8')
        (stage/'demo-guide.md').write_text(guide(profile,stage/'data',counts,marketing,language),encoding='utf-8')
        zpath=Path(tmp)/'bundle.zip'
        with ZipFile(zpath,'w',ZIP_DEFLATED) as z:
            for p in sorted(stage.rglob('*')):
                if p.is_file(): z.write(p,p.relative_to(stage))
        stage.rename(out); zpath.rename(archive)
    return archive

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--context',required=True); p.add_argument('--out',required=True); p.add_argument('--data-config'); p.add_argument('--campaign-config'); a=p.parse_args(); print(build(a.context,a.out,a.data_config,a.campaign_config))
