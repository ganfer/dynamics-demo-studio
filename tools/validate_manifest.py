"""Validate the manifest against Microsoft's published schema in CI only."""
import json
import sys
from pathlib import Path
from jsonschema import Draft4Validator

def main():
    schema=json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    manifest=json.loads(Path("packaging/manifest.json").read_text(encoding="utf-8"))
    Draft4Validator(schema).validate(manifest)
    if manifest["manifestVersion"]!="1.28" or not manifest["agentSkills"]:
        raise ValueError("Expected Microsoft skill manifest v1.28")
    print("Microsoft manifest schema validated; installation still requires host acceptance.")

if __name__=="__main__": main()
