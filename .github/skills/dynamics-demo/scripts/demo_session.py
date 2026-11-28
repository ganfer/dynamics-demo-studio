"""Immutable local bundle inventory and revision metadata; no tenant credentials."""
import argparse
import hashlib
import json
import uuid
from pathlib import Path

INVENTORY = "bundle-integrity.json"


def inventory(root):
    root=Path(root)
    result={}
    for p in sorted(root.rglob("*")):
        if p.is_symlink():
            raise ValueError("Symlink in bundle")
        if p.is_file() and p.relative_to(root).as_posix()!=INVENTORY:
            result[p.relative_to(root).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    return result


def seal(root):
    root=Path(root)
    with (root/INVENTORY).open("x",encoding="utf-8") as f:
        json.dump({"schema_version":1,"sha256":inventory(root)},f,indent=2)


def verify(root):
    root=Path(root)
    manifest=json.loads((root/INVENTORY).read_text(encoding="utf-8"))
    if manifest.get("schema_version")!=1 or manifest["sha256"]!=inventory(root):
        raise ValueError("Bundle file inventory or digest mismatch")
    return json.loads((root/"demo-session.json").read_text(encoding="utf-8"))


def session(root,batch_id,parent=None):
    root=Path(root)
    current={"schema_version":1,"session_id":str(uuid.uuid4()),"revision":1,
             "batch_id":str(uuid.UUID(batch_id)),"parent_inventory_sha256":None,
             "nativeDeployment":False,"target":None,"approval":None}
    if parent:
        parent=Path(parent)
        old=verify(parent)
        if old["batch_id"]==current["batch_id"]:
            raise ValueError("New revision requires a fresh batch ID")
        current.update(session_id=old["session_id"],revision=old["revision"]+1,
                       parent_inventory_sha256=hashlib.sha256((parent/INVENTORY).read_bytes()).hexdigest())
    (root/"demo-session.json").write_text(json.dumps(current,indent=2)+"\n",encoding="utf-8")
    return current


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    print(json.dumps(verify(p.parse_args().directory),indent=2))
