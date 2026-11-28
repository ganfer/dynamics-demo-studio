from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json
root=Path(__file__).resolve().parent
skill=root/'.github/skills/dynamics-demo'; dist=root/'dist'; dist.mkdir(exist_ok=True)
# Local authenticated adapters remain source-only, not bundled into hosted Copilot.
excluded={'scripts/dataverse.py','scripts/ci_drafts.py','references/dataverse.md','references/ci-native-config-example.json'}
files=[p for p in sorted(skill.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc' and p.relative_to(skill).as_posix() not in excluded]
with ZipFile(dist/'dynamics-demo-skill.zip','w',ZIP_DEFLATED) as z:
    for p in files: z.write(p,p.relative_to(skill))
with ZipFile(dist/'dynamics-demo-plugin.zip','w',ZIP_DEFLATED) as z:
    for n in ('manifest.json','color.png','outline.png'): z.write(root/'packaging'/n,n)
    for p in files: z.write(p,Path('skills/dynamics-demo')/p.relative_to(skill))
