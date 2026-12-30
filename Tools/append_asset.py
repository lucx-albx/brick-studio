"""Append a declared technical PART or SKELETON only. Never append finished characters."""
from pathlib import Path
import json,bpy
def append_asset(project_root,asset_id,*,allow_draft=False,parent_collection=None):
    root=Path(project_root).resolve()
    d=json.loads((root/"Assets/CATALOG.json").read_text(encoding="utf-8"))
    matches=[r for r in d["assets"] if r["id"]==asset_id]
    if len(matches)!=1:raise ValueError("Unknown or duplicate technical ID: "+asset_id)
    r=matches[0]
    scope=r.get("scope")
    base={"part":"Parts","skeleton":"Rigs"}.get(scope)
    if not base:raise ValueError("Only technical parts/skeletons may be appended; use apply_rig_action for Actions")
    if r["status"]!="approved" and not (allow_draft and r["status"] in {"draft","validated"}):raise ValueError("Asset not approved: "+asset_id)
    path=(root/r["file"]).resolve()
    if not path.is_relative_to((root/"Assets"/base).resolve()) or not path.is_file():raise FileNotFoundError(path)
    name=r["collection"]
    with bpy.data.libraries.load(str(path),link=False) as (source,dest):
        if name not in source.collections:raise ValueError("Collection missing: "+name)
        dest.collections=[name]
    col=dest.collections[0]
    if col is None:raise RuntimeError("Append failed")
    objs=list(col.all_objects)
    if scope=="skeleton" and (len(objs)!=1 or objs[0].type!="ARMATURE"):raise RuntimeError("Skeleton contains more than armature")
    if scope=="part" and (any(o.get("figure_age") or o.type=="ARMATURE" for o in objs) or len([o for o in objs if o.parent is None])!=1):
        raise RuntimeError("Part library contains complete figure or invalid roots")
    (parent_collection or bpy.context.scene.collection).children.link(col)
    col["catalog_asset_id"]=asset_id;col["catalog_status"]=r["status"]
    return col
