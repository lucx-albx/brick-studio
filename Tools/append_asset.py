"""Small reusable Blender MCP helper; no reset / downloads / new process.
Example in bpy:
    ns = {}
    exec(compile(open(path, encoding="utf-8").read(), path, "exec"), ns)
    col = ns["append_asset"](r"C:\\Projects\\LEGO", "char_head_classic_v001", allow_draft=True)
Uses exact ID and collection as registered in Assets/CATALOG.json. For approved
assets, omit allow_draft. Does not reposition the part (use the socket contract).
"""
from pathlib import Path
import json
import bpy

def append_asset(project_root, asset_id, *, allow_draft=False, parent_collection=None):
    root=Path(project_root).resolve()
    catalog=json.loads((root/"Assets/CATALOG.json").read_text(encoding="utf-8"))
    matches=[r for r in catalog["assets"] if r["id"]==asset_id]
    if len(matches)!=1:
        raise ValueError(f"Expected exactly one catalog entry: {asset_id}")
    r=matches[0]
    if r["status"]!="approved" and not (allow_draft and r["status"] in {"draft","validated"}):
        raise ValueError(f"Asset not approved: {asset_id}, status={r['status']}")
    path=(root/r["file"]).resolve()
    if not path.is_relative_to(root/"Assets") or not path.is_file():
        raise FileNotFoundError(path)
    name=r["collection"]
    with bpy.data.libraries.load(str(path), link=False) as (source,dest):
        if name not in source.collections:
            raise ValueError(f"Collection not found: {name}")
        dest.collections=[name]
    col=dest.collections[0]
    if col is None: raise RuntimeError("Blender could not append collection")
    (parent_collection or bpy.context.scene.collection).children.link(col)
    col["catalog_asset_id"]=asset_id
    col["catalog_status"]=r["status"]
    return col
