"""Assemble an offline demo bundle; no authentication, network or external packages."""
import argparse, json, shutil, tempfile, uuid
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from generate import run
from validate import validate
from render_campaign import generate as campaign
from provisioning import prepare
from input_checks import context as check_context
from demo_guide import guide
from demo_extensions import enrich
from demo_session import session, seal, verify

def build(context, out, data_config=None, campaign_config=None, parent_session=None):
    out=Path(out).resolve(); archive=out.with_suffix(out.suffix+'.zip')
    if out.exists() or archive.exists(): raise FileExistsError('Use a new output directory and archive name')
    if not (data_config or campaign_config): raise ValueError('At least one generator configuration required')
    profile=json.loads(Path(context).read_text(encoding='utf-8'))
    check_context(profile)
    language='en-US'
    if parent_session:
        verify(parent_session)
        prior=json.loads((Path(parent_session)/'customer-context.json').read_text(encoding='utf-8'))
        if prior['website']!=profile['website'] or prior['companyName']!=profile['companyName']:
            raise ValueError('Revision customer differs from original session')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.demo-',dir=out.parent) as tmp:
        stage=Path(tmp)/'bundle'; stage.mkdir(); counts={}; marketing={}
        shutil.copyfile(context,stage/'customer-context.json')
        if data_config:
            cfg=json.loads(Path(data_config).read_text(encoding='utf-8'))
            if parent_session: cfg.pop('batch_id',None)
            language=cfg['locale']; run(cfg,stage/'data'); counts=validate(stage/'data')
        if campaign_config:
            campaign_input=json.loads(Path(campaign_config).read_text(encoding='utf-8'))
            if campaign_input['brand']['companyName'].strip().casefold()!=profile['companyName'].strip().casefold(): raise ValueError('Campaign brand does not match customer context')
            language=campaign_input['brand'].get('language',language)
            campaign(campaign_config,stage/'campaign')
            marketing=json.loads((stage/'campaign/campaign-manifest.json').read_text(encoding='utf-8'))['counts']
            # Save reusable inputs with asset references restricted to copied, approved files.
            inputs=stage/'session-inputs'; inputs.mkdir()
            assets=inputs/'assets'; assets.mkdir()
            for spec,name in [(campaign_input['brand'].get('logo'),'logo')]+[(m.get('hero'),m['id']+'-hero') for m in campaign_input['messages']]:
                if spec:
                    source=next((p for p in (stage/'campaign/emails/assets').glob(name+'.*')),None)
                    if source is None: raise ValueError('Approved asset missing from generated campaign')
                    shutil.copyfile(source,assets/source.name)
                    spec['localFile']='assets/'+source.name
            (inputs/'campaign-config.json').write_text(json.dumps(campaign_input,ensure_ascii=False,indent=2),encoding='utf-8')
        setup=prepare(stage)
        extended=enrich(stage/'data',stage/'extended-data') if data_config else None
        batch_id=json.loads((stage/'data/manifest.json').read_text(encoding='utf-8'))['batch_id'] if data_config else str(uuid.uuid4())
        revision=session(stage,batch_id,parent_session)
        summary={'mode':'offline','synthetic':True,'nativeDeployment':False,'dataValidated':bool(data_config),'dataCounts':counts,'marketingCounts':marketing,'guidedSetup':setup,'extendedData':extended,'session':revision}
        (stage/'bundle-manifest.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
        (stage/'START-HERE.md').write_text('# Start here\n\nOpen demo-guide.md for the presentation flow. Review customer-context.json for evidence and assumptions. All data is synthetic; no native deployment has occurred.\n\n'+('Data: see data/manifest.json and CSV files.\n' if data_config else '')+('Campaign: open campaign/index.html and read campaign/SETUP.md. Forms are disabled previews.\n' if campaign_config else '')+'\nSee extended-data/ (when present) for linked logical demo tables and native-setup/ for guided native configuration recipes. Use demo-session.json and bundle-integrity.json to resume from a verified revision. No native import is implied.\n\nDo not publish or send. Keep this package in approved work storage.\n',encoding='utf-8')
        (stage/'demo-guide.md').write_text(guide(profile,stage/'data',counts,marketing,language)+(('\n## Extended logical data / Erweiterte logische Daten\n\n'+'\n'.join(f'- {k}: {v}' for k,v in extended['counts'].items())+'\n') if extended else ''),encoding='utf-8')
        seal(stage)
        verify(stage)
        zpath=Path(tmp)/'bundle.zip'
        with ZipFile(zpath,'w',ZIP_DEFLATED) as z:
            for p in sorted(stage.rglob('*')):
                if p.is_file(): z.write(p,p.relative_to(stage))
        stage.rename(out); zpath.rename(archive)
    return archive

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--context',required=True); p.add_argument('--out',required=True); p.add_argument('--data-config'); p.add_argument('--campaign-config'); p.add_argument('--parent-session'); p.add_argument('--debug',action='store_true'); a=p.parse_args()
    try:
        print(build(a.context,a.out,a.data_config,a.campaign_config,a.parent_session))
    except (ValueError,KeyError,TypeError,OSError,ArithmeticError) as exc:
        if a.debug: raise
        p.exit(2,'Demo could not be generated / Demo konnte nicht erstellt werden. Check the input configuration, asset paths and output directory / Eingaben, Bilder und Zielordner prüfen. ('+type(exc).__name__+')\n')
