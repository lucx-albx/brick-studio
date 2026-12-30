"""Guarded catalog update. Run with normal Python from the project root.
First relocates only the approved master pointer; --rig also registers new candidate
rig/Actions after successful local numeric migration. No existing approved asset
other than the byte-identical relocated path is overwritten; source animations remain.
"""
import argparse,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CAT=ROOT/"Assets/CATALOG.json"
OLD="Work/Generated/ClassicMinifig_v002/Character_Classic_v003.blend"
NEW="Assets/Characters/Adult/Classic_v003/Character_Classic_v003.blend"
EXPECTED="92b58451114a9279683cfaa396024ebff812c8bcc88bfea55417cd452ffd631d"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument("--rig",action="store_true");args=parser.parse_args()
    raw=CAT.read_bytes();data=json.loads(raw)
    assets=data["assets"];by_id={a["id"]:a for a in assets}
    if len(by_id)!=len(assets):raise ValueError("Duplicate catalog ID")
    master=by_id["char_assembly_adult_v003"]
    if master["status"]!="approved" or master["file"] not in (OLD,NEW) or master.get("collection")!="LEGO_Character":
        raise ValueError("Catalog master changed; stop and review")
    if not (ROOT/NEW).is_file() or sha(ROOT/NEW)!=EXPECTED:
        raise ValueError("Relocated master must match the uploaded approved master byte for byte")
    if master["file"]==OLD and (ROOT/OLD).exists() and sha(ROOT/OLD)!=EXPECTED:
        raise ValueError("Work master changed; do not overwrite or repoint")
    master["file"]=NEW
    if args.rig:
        report=json.loads((ROOT/"Assets/Rigs/Universal_v001/migration_report.json").read_text(encoding="utf-8"))
        if report["status"]!="validated_numeric_pending_visual_review":raise ValueError("Local migration validation missing")
        entries=[{"id":"rig_brickstudio_adult_v001","role":"rig","status":"draft","version":1,"collection":"RIG__BrickStudio_Adult_v001","file":"Assets/Rigs/Universal_v001/Adult.blend","dependencies":["char_assembly_adult_v003"],"note":"Local numeric migration passed; draft pending visual QA and human approval."}]
        for tag in ("Walk","Run"):
            meta=report["clips"][tag]
            entries.append({"id":"anim_brickstudio_adult_"+tag.lower()+"_v001","role":"animation.action","status":"draft","version":1,"file":f"Assets/Animations/Adult/{tag}_v001.blend","actions":[meta["action"]],"fps":meta["fps"],"timeline":meta["frames"],"loop":True,"root_motion_policy":"in-place","dependencies":["rig_brickstudio_adult_v001",f"anim_minifig_{tag.lower()}_v002"],"note":"Converted from approved source; pending visual QA and human approval."})
        for a in entries:
            if not (ROOT/a["file"]).is_file():raise FileNotFoundError(a["file"])
            if a["id"] in by_id:
                prev=by_id[a["id"]]
                if prev.get("file")!=a["file"]:raise ValueError("ID collision: "+a["id"])
            else:assets.append(a)
    out=(json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode()
    if out==raw:return
    backup=ROOT/"Work/QA/RigMigration_v001";backup.mkdir(parents=True,exist_ok=True)
    b=backup/("catalog_before_"+hashlib.sha256(raw).hexdigest()[:12]+".json")
    if not b.exists():b.write_bytes(raw)
    tmp=CAT.with_suffix(".json.tmp");tmp.write_bytes(out);tmp.replace(CAT)
    print("Catalog updated; approved source clips retained. Backup:",b)
if __name__=="__main__":main()
