"""Audit the TECHNICAL catalog only; never scans/records final characters.
python Tools/catalog_audit.py
python Tools/catalog_audit.py --relocate ID Assets/Parts/.../new_name.blend
"""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def allowed(root,entry):
    rel=Path(entry["file"])
    if rel.is_absolute() or ".." in rel.parts:raise ValueError("Non-relative path")
    scope=entry["scope"]
    base={"part":"Parts","skeleton":"Rigs","action":"Animations"}.get(scope)
    if base is None:raise ValueError("Non-library scope "+scope)
    if scope=="part" and (entry["role"].startswith("character.") or entry["role"].startswith("animation") or entry["role"]=="rig"):raise ValueError("Not a single reusable part")
    if scope=="skeleton" and entry["role"]!="rig":raise ValueError("Not an armature")
    if scope=="action" and entry["role"]!="animation.action":raise ValueError("Not an isolated Action")
    p=(root/rel).resolve()
    if not p.is_relative_to((root/"Assets"/base).resolve()) or p.suffix.lower()!=".blend":raise ValueError("Outside permitted technical library")
    return p
def check(root,data):
    if data.get("schema_version")!=2:raise ValueError("Expected v2 technical catalog")
    errors=[];entries=data["assets"];by={a["id"]:a for a in entries}
    if len(by)!=len(entries):errors.append("Duplicate IDs")
    for a in entries:
        try:
            p=allowed(root,a)
            if not p.is_file():errors.append(a["id"]+" missing "+str(p))
            elif digest(p)!=a["sha256"]:errors.append(a["id"]+" content hash differs; version or review it")
            for dep in a.get("dependencies",[]):
                if dep not in by:errors.append(a["id"]+" missing technical dependency "+dep)
            if a["scope"] in ("part","skeleton") and not a.get("collection"):errors.append(a["id"]+" collection missing")
            if a["scope"]=="action" and not a.get("actions"):errors.append(a["id"]+" Action name missing")
        except Exception as e:errors.append(a.get("id","?")+": "+str(e))
    for role,aid in data["default_parts"].items():
        if aid not in by or by[aid].get("role")!=role or by[aid].get("scope")!="part":errors.append("Invalid default "+role)
    return errors
def main():
    parser=argparse.ArgumentParser();parser.add_argument("--relocate",nargs=2,metavar=("ID","NEW_PATH"));opts=parser.parse_args()
    p=ROOT/"Assets/CATALOG.json";raw=p.read_bytes();data=json.loads(raw)
    if opts.relocate:
        aid,new=opts.relocate;matches=[a for a in data["assets"] if a["id"]==aid]
        if len(matches)!=1:raise ValueError("Expected exactly one technical ID")
        a=matches[0];a["file"]=new.replace("\\","/");dest=allowed(ROOT,a)
        if not dest.is_file() or digest(dest)!=a["sha256"]:raise ValueError("Destination must be byte-identical to catalog hash")
    errors=check(ROOT,data)
    if errors:raise SystemExit("\n".join(errors))
    if opts.relocate:
        backup=ROOT/"Work/QA";backup.mkdir(parents=True,exist_ok=True)
        b=backup/("catalog_before_"+hashlib.sha256(raw).hexdigest()[:12]+".json")
        if not b.exists():b.write_bytes(raw)
        tmp=p.with_suffix(".json.tmp");tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8");tmp.replace(p)
    print("CATALOG_OK:",len(data["assets"]),"technical entries; no references to personal characters or Work")
if __name__=="__main__":main()
