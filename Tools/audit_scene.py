"""Partial numeric/topology audit; run Blender background on a .blend:
blender -b path/to/Character_Candidates.blend --python Tools/audit_scene.py
Or via Blender MCP: exec(compile(open(path, encoding='utf-8').read(), path, 'exec')).
No scene edits. Prints JSON. Check renders separately.
"""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SCALE=1000.0
def collect(root):
    return [o for o in root.children_recursive if o.type=="MESH"]
def bounds(objects):
    dg=bpy.context.evaluated_depsgraph_get(); coords=[]
    for o in objects:
        ev=o.evaluated_get(dg); coords.extend(ev.matrix_world @ Vector(v) for v in ev.bound_box)
    if not coords: return None
    return [[round(f(p[i] for p in coords)*SCALE,4) for i in range(3)] for f in (min,max)]
bpy.context.view_layer.update()
report={"standard":bpy.context.scene.get("standard","unknown"),"figures":[],"objects":[],"warnings":[]}
for o in bpy.context.scene.objects:
    if o.type=="EMPTY" and "figure_age" in o:
        age=o["figure_age"]; b=bounds(collect(o)); expected={"adult":40.0,"child":35.6}.get(age)
        # World-space AABB of visible meshes, including collar / stud.
        height=round(b[1][2]-b[0][2],4) if b else None
        row={"name":o.name,"age":age,"bounds_mm":b,"height_mm":height,"expected_height_mm":expected}
        row["height_pass"]=height is not None and expected is not None and abs(height-expected)<.15
        row["floor_pass"]=b is not None and abs(b[0][2])<.15
        report["figures"].append(row)
        if not row["height_pass"] or not row["floor_pass"]: report["warnings"].append(o.name+" height/floor")
    if o.type!="MESH" or "asset_id" not in o: continue
    bm=bmesh.new(); bm.from_mesh(o.data)
    nonmanifold=sum(not e.is_manifold for e in bm.edges)
    zero_area=sum(p.calc_area()<1e-14 for p in bm.faces)
    open_ok=bool(o.get("open_surface",False))
    bm.free()
    row={"name":o.name,"asset_id":o["asset_id"],"nonmanifold_edges":nonmanifold,"zero_area_faces":zero_area,"open_surface_expected":open_ok,
         "scale_ok":all(abs(s-1)<1e-5 for s in o.scale),"material_ok":bool(o.data.materials)}
    if (nonmanifold and not open_ok) or zero_area or not row["scale_ok"] or not row["material_ok"]:
        report["warnings"].append(o.name+" topology/scale/material")
    report["objects"].append(row)
# Validate role-specific socket locations and shared upper geometry for the generated assembly.
root_candidates=[Path(bpy.data.filepath).parent, *Path(bpy.data.filepath).parents, Path.cwd()] if bpy.data.filepath else [Path.cwd()]
standard_path=next((r/"Standards/geometry.json" for r in root_candidates if (r/"Standards/geometry.json").is_file()),None)
report["socket_checks"]=[]
if standard_path:
    f=json.loads(standard_path.read_text(encoding="utf-8"))["figure"]
    def socket(age, role, parent, expected):
        o=bpy.data.objects.get(age+"/"+role); p=bpy.data.objects.get(age+"/"+parent)
        if o is None or p is None:
            report["warnings"].append(age+"/"+role+" missing"); return
        actual=[round(v*SCALE,4) for v in o.location]
        ok=o.parent==p and all(abs(a-e)<.1 for a,e in zip(actual,expected)) and all(abs(v-1)<1e-5 for v in o.scale)
        report["socket_checks"].append({"figure":age,"role":role,"local_mm":actual,"expected_mm":expected,"pass":ok})
        if not ok: report["warnings"].append(age+"/"+role+" pivot")
    for entry in report["figures"]:
        age=entry["age"]; h=f["hips"]; t=f["torso"]; ax=f["legs"][age+"_axle_height"]
        socket(age,"hips","ROOT",[0,0,ax+h["axle_to_belt_bottom"]])
        socket(age,"torso","hips",[0,0,h["height"]])
        socket(age,"head","torso",[0,0,t["height"]+f["head"]["collar_height"]])
        w=f["arm"]["wrist_from_shoulder_left"]
        for side,sign in [("L",1),("R",-1)]:
            socket(age,"arm."+side,"torso",[sign*t["shoulder_x"],0,t["shoulder_z"]])
            socket(age,"hand."+side,"arm."+side,[sign*w[0],w[1],w[2]])
            socket(age,"leg."+side,"hips",[sign*h["leg_x"],0,-h["axle_to_belt_bottom"]])
    if len(report["figures"])==2 and {f["age"] for f in report["figures"]}=={"adult","child"}:
        report["shared_upper_meshes"]={}
        for role in ["hips","torso","head","arm.L","arm.R","hand.L","hand.R"]:
            a=bpy.data.objects.get("adult/"+role); c=bpy.data.objects.get("child/"+role)
            ok=a is not None and c is not None and {o.data for o in a.children if o.type=="MESH"}=={o.data for o in c.children if o.type=="MESH"}
            report["shared_upper_meshes"][role]=ok
            if not ok: report["warnings"].append(role+" not shared")
else:
    report["warnings"].append("Project standard not found; socket checks skipped")
# Count explicitly requested figures, including hidden roots, not merely rendered models.
scene=bpy.context.scene
required=scene.get("requested_figure_count")
age_request=scene.get("requested_age")
actual_ages=[e["age"] for e in report["figures"]]
expected_ages={"adult":["adult"],"child":["child"],"both":["adult","child"]}.get(age_request)
report["figure_count"]={"requested":required,"actual":len(actual_ages),"requested_age":age_request,"actual_ages":actual_ages,
    "pass":None if required is None else len(actual_ages)==required and (expected_ages is None or sorted(actual_ages)==sorted(expected_ages))}
if report["figure_count"]["pass"] is False: report["warnings"].append("Requested figure count or age mismatch")
# Evaluated wrist surfaces in millimeters: BVH triangle overlap plus axial gap and bore depth.
def evaluated_world_mm(o):
    dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); mesh=ev.to_mesh()
    try:
        mesh.calc_loop_triangles()
        verts=[ev.matrix_world@v.co*SCALE for v in mesh.vertices]
        triangles=[tuple(t.vertices) for t in mesh.loop_triangles]
        return verts, BVHTree.FromPolygons(verts,triangles,all_triangles=True,epsilon=0.0)
    finally:
        ev.to_mesh_clear()
report["arm_profile_checks"]=[]
report["wrist_checks"]=[]
report["hand_profile_checks"]=[]
if standard_path:
    ws=f["arm"].get("wrist_socket")
    if ws:
        for entry in report["figures"]:
            age=entry["age"]
            for side in ("L","R"):
                ar=bpy.data.objects.get(age+"/arm."+side); ha=bpy.data.objects.get(age+"/hand."+side)
                if ar is None or ha is None: continue
                def find(root,role):
                    return next((o for o in root.children if o.type=="MESH" and o.get("surface_role")==role),None)
                sleeve=find(ar,"curved_sleeve"); clamp=find(ha,"clamp"); stem=find(ha,"wrist_stem")
                if any(o is None for o in (sleeve,clamp,stem)):
                    report["warnings"].append(age+"/"+side+" missing sleeve/clamp/stem"); continue
                # Measure the actual centerline from ordered sweep rings.
                # Old v001-v003 are rejected; do not infer a 45-degree bend from metadata alone.
                profile=f["arm"].get("elbow_profile")
                if profile:
                    dg=bpy.context.evaluated_depsgraph_get(); ev=sleeve.evaluated_get(dg); mesh=ev.to_mesh()
                    try:
                        coords=[(ar.matrix_world.inverted() @ (ev.matrix_world@v.co))*SCALE for v in mesh.vertices]
                        n=int(sleeve.get("profile_ring_segments",0)); m=int(sleeve.get("profile_outer_ring_count",0))
                        centers=[]
                        if n>=32 and m>=20 and n*m<=len(coords):
                            for i in range(m):
                                ctr=sum(coords[i*n:(i+1)*n],Vector((0,0,0)))/n
                                centers.append(ctr)
                    finally: ev.to_mesh_clear()
                    if not centers:
                        report["arm_profile_checks"].append({"figure":age,"side":side,"pass":False,"reason":"No measurable v004 ordered sweep rings; inspect custom mesh manually."})
                        report["warnings"].append(age+"/arm."+side+" missing researched profile topology")
                    else:
                        def at_depth(depth): return min(centers,key=lambda v:abs(v.z+depth))
                        def side_tilt(a,b): return math.degrees(math.atan2(b.y-a.y, max(1e-8,a.z-b.z)))
                        sh=at_depth(.2); up=at_depth(1.9); low=at_depth(5.5); end=at_depth(8.7)
                        elbow=max([v for v in centers if -6<=v.z<=-1.6],key=lambda v:v.y)
                        rear=side_tilt(sh,up); forward=-side_tilt(low,end); total=rear+forward
                        def between(v,interval): return interval[0]<=v<=interval[1]
                        ax=Vector(profile["stem_axis_left"]); ax.x*=1 if side=="L" else -1
                        ax.normalize()
                        real_ax=(ar.matrix_world.to_3x3().inverted() @ (ha.matrix_world.to_3x3()@Vector((0,0,1)))).normalized()
                        axis_error=math.degrees(real_ax.angle(ax))
                        good=(between(rear,profile["upper_rear_tilt_deg"]) and
                              between(forward,profile["lower_forward_tilt_deg"]) and
                              between(total,profile["allowed_side_bend_deg"]) and
                              between(elbow.y,profile["max_elbow_y_mm"]) and abs(elbow.x)>=profile["min_elbow_abs_x_mm"] and
                              axis_error<1.0)
                        report["arm_profile_checks"].append({"figure":age,"side":side,"upper_rear_deg":round(rear,2),"lower_forward_deg":round(forward,2),"side_bend_deg":round(total,2),"elbow_xyz_mm":[round(v,4) for v in elbow],"wrist_axis_error_deg":round(axis_error,4),"pass":good})
                        if not good: report["warnings"].append(age+"/arm."+side+" bend/axis outside research-based bounds")
                sv,sb=evaluated_world_mm(sleeve); cv,cb=evaluated_world_mm(clamp); tv,tb=evaluated_world_mm(stem)
                inv=ha.matrix_world.inverted()
                def local_z(v): return (inv@(v/SCALE)).z*SCALE
                # Measure real evaluated clamp depth in local grip axis Y, independent of wrist tilt.
                hs=f["hand"]
                hand_coords=[(inv@(v/SCALE))*SCALE for v in cv]
                lo=min(v.y for v in hand_coords); hi=max(v.y for v in hand_coords)
                thickness=hi-lo; center=(hi+lo)/2
                tol=hs.get("thickness_tolerance_mm",.1)
                grip_ok=abs(thickness-hs["thickness"])<=tol and abs(center-hs.get("depth_center_y_mm",-.2))<=tol
                report["hand_profile_checks"].append({"figure":age,"side":side,"grip_depth_mm":round(thickness,4),"target_mm":hs["thickness"],"depth_center_y_mm":round(center,4),"pass":grip_ok})
                if not grip_ok: report["warnings"].append(age+"/hand."+side+" grip depth/center outside standard")
                # Neutral grip must not intersect other body meshes. The canonical stem/clamp
                # attachment is intentional; the cuff and stem have their own wrist checks below.
                other_overlaps=[]
                figure_root=bpy.data.objects.get(entry["name"])
                if figure_root:
                    for part in collect(figure_root):
                        if part in (clamp,stem,sleeve): continue
                        _,body_bvh=evaluated_world_mm(part)
                        if cb.overlap(body_bvh): other_overlaps.append(part.name)
                report["hand_profile_checks"][-1]["other_body_intersections"]=other_overlaps
                if other_overlaps:
                    report["hand_profile_checks"][-1]["pass"]=False
                    report["warnings"].append(age+"/hand."+side+" intersects other body parts")
                cuff_z=min(local_z(v) for v in sv)
                clamp_z=max(local_z(v) for v in cv)
                gap=cuff_z-clamp_z
                clamp_overlap=len(sb.overlap(cb)); stem_overlap=len(sb.overlap(tb))
                # Probe actual hole with rays parallel to shaft at central and offset points.
                direction=(ha.matrix_world.to_3x3()@Vector((0,0,1))).normalized()
                hits=[]
                for x,y in [(0,0),(.8,0),(-.8,0),(0,.8),(0,-.8)]:
                    origin=(ha.matrix_world@Vector((x/SCALE,y/SCALE,0)))*SCALE
                    _,_,_,distance=sb.ray_cast(origin,direction,4.0)
                    hits.append(None if distance is None else round(distance,4))
                bore_ok=all(d is not None and abs(d-ws["socket_top_above_wrist_mm"])<.10 for d in hits)
                ok=(gap>=ws["minimum_neutral_clamp_clearance_mm"]-.001 and abs(cuff_z-ws["cuff_above_wrist_mm"])<.10 and clamp_overlap==0 and stem_overlap==0 and bore_ok)
                report["wrist_checks"].append({"figure":age,"side":side,"cuff_z_mm":round(cuff_z,4),"clamp_top_mm":round(clamp_z,4),"clearance_mm":round(gap,4),"sleeve_clamp_triangle_overlaps":clamp_overlap,"sleeve_stem_triangle_overlaps":stem_overlap,"bore_depth_probes_mm":hits,"pass":ok})
                if not ok: report["warnings"].append(age+"/hand."+side+" wrist clearance/intersection/bore")
report["note"]="Partial check only. Visual fidelity, evaluated modifier topology outside the wrist, other collisions, curvature beyond measured sections and full articulation must be verified separately. Count requires scene metadata; role/socket checks target starter naming. Wrist measurements expect a neutral pose."
print(json.dumps(report,indent=2))
