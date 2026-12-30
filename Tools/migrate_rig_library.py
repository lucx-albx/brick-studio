"""Transfer the user's existing object-pivot Walk/Run onto a single rigid armature.
Run in a NEW Blender process, with Blender version capable of reading its source files.
No source .blend is ever saved. Output folders must not exist; backup old catalog before
using the separate guarded catalog merge helper. No extra characters or new motion.
"""
from pathlib import Path
import json
import bpy
from mathutils import Matrix

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT/"Assets/Characters/Adult/Classic_v003/Character_Classic_v003.blend"
SOURCES = ROOT/"Assets/Rigs/Animations/Minifig_Separate_v002"
RIG_DIR = ROOT/"Assets/Rigs/Universal_v001"
ANIM_DIR = ROOT/"Assets/Animations/Adult"
ROLES = {"ROOT":None,"hips":"ROOT","torso":"hips","head":"torso","arm.L":"torso","hand.L":"arm.L","arm.R":"torso","hand.R":"arm.R","leg.L":"hips","leg.R":"hips"}
CLIPS = {"Walk":(24,"Minifig_Walk"),"Run":(16,"Minifig_Run")}
EPS = 1e-6 # 0.001 mm in project Blender units

def open_source(path):
    if not path.is_file(): raise FileNotFoundError(path)
    bpy.ops.wm.open_mainfile(filepath=str(path))

def pivots(prefix):
    s=bpy.context.scene
    p={r:s.objects.get(prefix+"/"+r) for r in ROLES}
    if not all(p.values()) or any(o.type!="EMPTY" for o in p.values()):
        raise RuntimeError("Canonical pivot objects missing: "+prefix)
    for r,parent in ROLES.items():
        if p[r].parent != (p[parent] if parent else None):
            raise RuntimeError("Pivot hierarchy differs: "+r)
    return p

def sample_clip(name,n,action_name):
    open_source(SOURCES/f"Character_{name}.blend")
    s=bpy.context.scene; p=pivots("rig")
    if s.render.fps/s.render.fps_base!=24 or (s.frame_start,s.frame_end)!=(1,n):
        raise RuntimeError("Source timeline changed: "+name)
    if not any(o.animation_data and o.animation_data.action and o.animation_data.action.name==action_name for o in p.values()):
        raise RuntimeError("Expected source Action missing: "+action_name)
    frames=[]
    for f in range(1,n+2):
        s.frame_set(f); bpy.context.view_layer.update()
        frames.append({r:o.matrix_world.copy() for r,o in p.items()})
    if max(mxerr(frames[0]["leg.L"],f["leg.L"]) for f in frames)<0.05:
        raise RuntimeError("Source animation does not move leg.L: "+name)
    return frames

def mxerr(a,b):
    return max(abs(a[i][j]-b[i][j]) for i in range(4) for j in range(4))

def curves(action,arm):
    # Blender <=4.3 legacy and Blender >=4.4 slotted Actions.
    if hasattr(action,"layers") and len(action.layers):
        slot=getattr(arm.animation_data,"action_slot",None)
        for layer in action.layers:
            for strip in layer.strips:
                bag=strip.channelbag(slot) if slot else None
                if bag:
                    yield from bag.fcurves
    elif hasattr(action,"fcurves"):
        yield from action.fcurves

def bind_action(arm,action):
    arm.animation_data_create()
    arm.animation_data.action=action
    slots=getattr(action,"slots",[])
    if len(slots)==1 and hasattr(arm.animation_data,"action_slot"):
        arm.animation_data.action_slot=slots[0]
    elif len(slots)>1:
        raise RuntimeError("Expected single armature slot")
    
def main():
    if not bpy.app.background: raise RuntimeError("Use a separate Blender background process")
    if RIG_DIR.exists() or ANIM_DIR.exists(): raise FileExistsError("Output exists; preserve it and choose a new version")
    clips={name:sample_clip(name,n,action_name) for name,(n,action_name) in CLIPS.items()}
    for name,frames in clips.items():
        if any(mxerr(frames[0][r],frames[-1][r])>EPS for r in ROLES):
            raise RuntimeError("Source loop fails: "+name)
    open_source(MASTER)
    scene=bpy.context.scene; scene.frame_set(1); bpy.context.view_layer.update()
    p=pivots("adult")
    rest={r:o.matrix_world.copy() for r,o in p.items()}
    for name,frames in clips.items():
        if any(mxerr(frames[0][r],rest[r])>EPS for r in ROLES):
            raise RuntimeError("Source first frame differs from approved neutral master: "+name)
    if any(max(abs(s-1.0) for s in m.to_scale())>1e-5 for m in rest.values()):
        raise RuntimeError("Non-unit scale in master pivots")
    if rest["ROOT"].translation.length>EPS:
        raise RuntimeError("Master root must be at origin")
    inventory=[]
    for o in list(scene.objects):
        if o.type!="MESH": continue
        ancestor=o.parent
        while ancestor and ancestor not in p.values(): ancestor=ancestor.parent
        if ancestor is None: raise RuntimeError("Unexpected mesh outside figure: "+o.name)
        if o.modifiers and any(m.type=="ARMATURE" for m in o.modifiers): raise RuntimeError("Already rigged mesh")
        role=next(r for r,v in p.items() if v==ancestor)
        world=o.matrix_world.copy()
        ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); mesh=ev.to_mesh()
        try:
            ids=list(range(0,len(mesh.vertices),max(1,len(mesh.vertices)//32)))
            points=[ev.matrix_world@mesh.vertices[i].co for i in ids]
            count=len(mesh.vertices)
        finally: ev.to_mesh_clear()
        inventory.append((o,role,world,ids,points,count))
    if not inventory: raise RuntimeError("No character meshes")
    col=bpy.data.collections.new("RIG__BrickStudio_Adult_v001"); scene.collection.children.link(col)
    data=bpy.data.armatures.new("BrickStudio_Adult_Skeleton_v001")
    arm=bpy.data.objects.new("RIG_Adult_v001",data); col.objects.link(arm)
    arm["rig_id"]="rig_brickstudio_adult_v001"; arm["figure_age"]="adult"; arm["rig_contract"]="BrickStudio-rigid-v001"
    arm.show_in_front=True
    bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); bpy.context.view_layer.objects.active=arm
    bpy.ops.object.mode_set(mode="EDIT")
    for role,parent in ROLES.items():
        b=data.edit_bones.new(role); b.length=0.003
        b.matrix=rest[role]
        b.length=0.003
        if parent: b.parent=data.edit_bones[parent]
        b.use_connect=False; b.use_deform=True
    bpy.ops.object.mode_set(mode="OBJECT")
    for role in ROLES:
        if mxerr(data.bones[role].matrix_local,rest[role])>EPS:
            raise RuntimeError("Rest matrix changed: "+role)
        arm.pose.bones[role].rotation_mode="QUATERNION"
    sample_data=[]
    for o,role,world,ids,points,count in inventory:
        o.data=o.data.copy()
        o.animation_data_clear()
        if o.vertex_groups: raise RuntimeError("Pre-existing weights on "+o.name)
        o.parent=arm; o.matrix_parent_inverse=Matrix.Identity(4); o.matrix_world=world
        vg=o.vertex_groups.new(name=role); vg.add(list(range(len(o.data.vertices))),1.0,"REPLACE")
        mod=o.modifiers.new("Rigid joint","ARMATURE"); mod.object=arm; mod.use_vertex_groups=True; mod.use_bone_envelopes=False
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
        sample_data.append((o,role,ids,points,count))
    # Drop only prior pivots/cameras/lights in the NEW output scene, not source files.
    for o in list(p.values()): bpy.data.objects.remove(o,do_unlink=True)
    for o in list(scene.objects):
        if o.type in {"CAMERA","LIGHT"}: bpy.data.objects.remove(o,do_unlink=True)
    for c in list(scene.collection.children):
        if c!=col and not c.all_objects: scene.collection.children.unlink(c)
    scene.render.fps=24; scene.render.fps_base=1; scene.frame_start=1
    report={"source_master":str(MASTER.relative_to(ROOT)),"rig_id":arm["rig_id"],"clips":{},"rig_bones":list(ROLES),"rest_matrices":{role:[list(row) for row in rest[role]] for role in ROLES}}
    actions={}
    for name,frames in clips.items():
        arm.animation_data_clear()
        prev={}
        for f,mat in enumerate(frames,1):
            scene.frame_set(f)
            for role,parent in ROLES.items():
                pb=arm.pose.bones[role]
                basis=rest[role].inverted() @ (rest[parent] @ mat[parent].inverted() if parent else Matrix.Identity(4)) @ mat[role]
                loc,q,scale=basis.decompose()
                if max(abs(x-1) for x in scale)>1e-5: raise RuntimeError("Source contains scaling")
                if role in prev and q.dot(prev[role])<0: q.negate()
                prev[role]=q.copy()
                pb.location=loc; pb.rotation_quaternion=q; pb.scale=(1,1,1)
                pb.keyframe_insert(data_path="location",frame=f,group=role)
                pb.keyframe_insert(data_path="rotation_quaternion",frame=f,group=role)
        act=arm.animation_data.action
        act.name="BrickStudio_Adult_"+name+"_v001"; act.use_fake_user=True
        act["rig_id"]=arm["rig_id"]; act["fps"]=24; act["cycle_frames"]=CLIPS[name][0]; act["loop"]=True; act["in_place"]=True
        fcs=list(curves(act,arm))
        if not fcs: raise RuntimeError("Cannot access generated Action channels")
        for fc in fcs:
            for kp in fc.keyframe_points: kp.interpolation="LINEAR"
        max_error=0.; max_geometry_error=0.; min_foot=1e9
        for f,mat in enumerate(frames,1):
            scene.frame_set(f); bpy.context.view_layer.update()
            for role in ROLES:
                max_error=max(max_error,mxerr(arm.pose.bones[role].matrix,mat[role]))
            dg=bpy.context.evaluated_depsgraph_get()
            for o,role,ids,points,count in sample_data:
                ev=o.evaluated_get(dg); mesh=ev.to_mesh()
                try:
                    if len(mesh.vertices)!=count: raise RuntimeError("Evaluated topology changed: "+o.name)
                    delta=mat[role]@rest[role].inverted()
                    for i,point in zip(ids,points):
                        max_geometry_error=max(max_geometry_error,(ev.matrix_world@mesh.vertices[i].co-delta@point).length)
                    if role in {"leg.L","leg.R"}:
                        min_foot=min(min_foot,min((ev.matrix_world@v.co).z for v in mesh.vertices))
                finally: ev.to_mesh_clear()
        if max_geometry_error>EPS: raise RuntimeError(f"Geometry moved differently: {name}, {max_geometry_error}")
        if min_foot < -.0005: raise RuntimeError(f"Foot penetration >0.5 mm: {name}, {min_foot*1000:.3f} mm")
        if max_error>EPS: raise RuntimeError(f"Transferred bone matrices differ: {name}, {max_error}")
        actions[name]=act
        report["clips"][name]={"source":str((SOURCES/f"Character_{name}.blend").relative_to(ROOT)),"action":act.name,"fps":24,"frames":[1,CLIPS[name][0]],"closing_key":CLIPS[name][0]+1,"max_bone_matrix_error":max_error,"max_sampled_geometry_error_mm":max_geometry_error*1000,"min_foot_z_mm":min_foot*1000}
    # Neutral rig contains two retained Actions and no active pose.
    arm.animation_data_clear()
    for b in arm.pose.bones: b.matrix_basis=Matrix.Identity(4)
    scene.frame_set(1); scene.frame_end=24; bpy.context.view_layer.update()
    for o,role,_,_,_ in sample_data:
        if any(len(v.groups)!=1 or abs(v.groups[0].weight-1)>1e-6 for v in o.data.vertices):
            raise RuntimeError("Nonrigid weights: "+o.name)
    scene["rig_id"]=arm["rig_id"]; scene["asset_status"]="draft"
    scene["requested_age"]="adult"; scene["requested_figure_count"]=1
    RIG_DIR.mkdir(parents=True,exist_ok=False); ANIM_DIR.mkdir(parents=True,exist_ok=False)
    for name,act in actions.items():
        bpy.data.libraries.write(str(ANIM_DIR/f"{name}_v001.blend"),{act},fake_user=True,compress=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(RIG_DIR/"Adult.blend"),compress=True)
    report["status"]="validated_numeric_pending_visual_review"; report["note"]="Original sources untouched. Source pose matrices reproduced at integer frames. Validate visual motion, foot contact and Godot export locally."
    (RIG_DIR/"migration_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("MIGRATION COMPLETE:",json.dumps(report))
if __name__=="__main__": main()
