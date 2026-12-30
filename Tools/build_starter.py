"""Generate candidate modular assets from the project standard using Blender bpy.
Run in a NEW Blender process (does not touch a running Blender MCP scene).
blender -b --factory-startup --python Tools/build_starter.py -- --output Work/Generated/starter_v005 --age adult
One adult by default. --age child produces one child; --age both only for an explicitly requested comparison. Optional --preview renders front, side, rear and three-quarter PNGs.
No external packages. Never overwrites an existing output directory.
"""
import argparse, json, math, sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
S = json.loads((ROOT / "Standards/geometry.json").read_text(encoding="utf-8"))
F = S["figure"]
MM = S["units"]["mm_to_blender_units"]
ARGS = argparse.ArgumentParser()
ARGS.add_argument("--output", default="Work/Generated/starter_v005")
ARGS.add_argument("--age", choices=("adult","child","both"), default="adult", help="One figure by default; both only when explicitly requested")
ARGS.add_argument("--preview", action="store_true")
opts = ARGS.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
OUT = (ROOT / opts.output).resolve()
if not OUT.is_relative_to(ROOT / "Work" / "Generated") and not OUT.is_relative_to(ROOT / "Assets" / "Staging"):
    raise ValueError("Output must be in Work/Generated or Assets/Staging")
if OUT.exists():
    raise FileExistsError(f"Refusing to overwrite: {OUT}")
# This generator is intended for a dedicated fresh background process.
# When called with exec from an existing Blender instance, fail safely.
if not bpy.app.background:
    raise RuntimeError("Run as a separate background Blender process, not in the live MCP scene.")
OUT.mkdir(parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'MILLIMETERS'
parts, catalog = {}, []
def vmm(v): return Vector(v)*MM
def linear(c): return c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4
def material(name, hex_code, roughness):
    rgb = [linear(int(hex_code[i:i+2],16)/255) for i in (1,3,5)]
    m=bpy.data.materials.new(name); m.use_nodes=True
    m.diffuse_color=(*rgb,1)
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*rgb,1); bs.inputs["Roughness"].default_value=roughness
    bs.inputs["Metallic"].default_value=0
    return m
MAT = {n:material(n,d["srgb_hex"],d["roughness"]) for n,d in S["materials"].items()}
def create_collection(name):
    c=bpy.data.collections.new(name); scene.collection.children.link(c); return c
def new_part(asset_id,kind,folder):
    c=create_collection("ASSET__"+asset_id)
    root=bpy.data.objects.new(asset_id+"__pivot",None); c.objects.link(root)
    root.empty_display_size=.0007; root["asset_id"]=asset_id; root["role"]=kind; root["standard"]=S["standard"]
    root["status"]="draft"; parts[kind]=(root,c)
    catalog.append({"id":asset_id,"role":kind,"status":"draft","version":int(asset_id.rsplit("_v",1)[1]),"collection":c.name,"file":str((OUT/folder/(asset_id+".blend")).relative_to(ROOT)).replace("\\","/")})
    return root,c
def mesh_obj(root,c,role,verts,faces,mat,smooth=False,bevel=0,open_surface=False):
    mesh=bpy.data.meshes.new(root["asset_id"]+"__"+role)
    mesh.from_pydata([tuple(vmm(v)) for v in verts],[],faces); mesh.update()
    bm=bmesh.new(); bm.from_mesh(mesh)
    if not open_surface: bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh); bm.free()
    o=bpy.data.objects.new(mesh.name,mesh); c.objects.link(o); o.parent=root
    o["asset_id"]=root["asset_id"]; o["surface_role"]=role; o["open_surface"]=open_surface
    o.data.materials.append(MAT[mat])
    for p in mesh.polygons: p.use_smooth=smooth
    if bevel:
        b=o.modifiers.new("Micro edge rounds","BEVEL"); b.width=bevel*MM; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=.45; b.harden_normals=True
        if not smooth:
            w=o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL"); w.keep_sharp=True
    return o
def lathe(root,c,role,profile,mat,segments=64):
    verts=[(r*math.cos(2*math.pi*i/segments),r*math.sin(2*math.pi*i/segments),z) for r,z in profile for i in range(segments)]
    faces=[]
    for j in range(len(profile)-1):
        for i in range(segments):
            n=(i+1)%segments; a=j*segments; b=(j+1)*segments
            faces.append((a+i,a+n,b+n,b+i))
    faces += [tuple(reversed(range(segments))),tuple((len(profile)-1)*segments+i for i in range(segments))]
    o=mesh_obj(root,c,role,verts,faces,mat,True)
    o.data.polygons[-1].use_smooth=False; o.data.polygons[-2].use_smooth=False
    return o
def box_frustum(root,c,role,w0,d0,w1,d1,z0,z1,mat,bevel=.18):
    verts=[(x*w/2,y*d/2,z) for w,d,z in [(w0,d0,z0),(w1,d1,z1)] for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    return mesh_obj(root,c,role,verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,bevel=bevel)
def disk_print(root,c,role,cx,cz,r):
    # Wrap decal on cylindrical section. x below is arc length.
    def project(x,z):
        rr=F["head"]["diameter"]/2+.014
        return (rr*math.sin(x/rr),-rr*math.cos(x/rr),z)
    verts=[project(cx,cz)]+[project(cx+r*math.cos(2*math.pi*i/40),cz+r*math.sin(2*math.pi*i/40)) for i in range(40)]
    faces=[(0,i+1,(i+1)%40+1) for i in range(40)]
    return mesh_obj(root,c,role,verts,faces,"Print_Black",open_surface=True)
def smile_print(root,c):
    verts=[]; faces=[]; n=32
    for i in range(n+1):
        x=-1.52+3.04*i/n
        z=3.0+.30*(x/1.52)**2
        # taper at ends for a soft round printed stroke
        w=.20*max(.18, min(1, math.sqrt(max(0,1-(abs(x)/1.55)**12))))
        r=F["head"]["diameter"]/2+.016
        for dz in (-w,w): verts.append((r*math.sin(x/r),-r*math.cos(x/r),z+dz))
    for i in range(n): faces.append((2*i,2*i+2,2*i+3,2*i+1))
    return mesh_obj(root,c,"print_smile",verts,faces,"Print_Black",open_surface=True)
def sweep(root,c,role,sections,mat,n=48):
    # sections = [(x,y,z, radius, depth_ratio), ...]; frame follows the centerline
    verts=[]; faces=[]
    pts=[Vector(s[:3]) for s in sections]
    for j,(p,sec) in enumerate(zip(pts,sections)):
        t=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
        u=t.cross(Vector((0,1,0))).normalized(); w=t.cross(u).normalized()
        for i in range(n):
            a=2*math.pi*i/n
            q=p+u*(sec[3]*math.cos(a))+w*(sec[3]*sec[4]*math.sin(a))
            verts.append(tuple(q))
    for j in range(len(pts)-1):
        for i in range(n):
            k=(i+1)%n; a=j*n; b=(j+1)*n
            faces.append((a+i,a+k,b+k,b+i))
    faces.extend([tuple(reversed(range(n))),tuple((len(pts)-1)*n+i for i in range(n))])
    o=mesh_obj(root,c,role,verts,faces,mat,True)
    o.data.polygons[-1].use_smooth=False; o.data.polygons[-2].use_smooth=False
    return o
def arm_v004_socket(root,c,sign,n=64):
    """Research-based classic arm: approx. 45° side bend, oriented real wrist bore.
    Analytic surfaces independently built with bpy, not an imported LDraw mesh.
    Source shape rationale: Standards/ARM_REFERENCE.md.
    """
    arm=F["arm"]; sock=arm["wrist_socket"]; profile=arm["elbow_profile"]
    W=Vector(arm["wrist_from_shoulder_left"]); axis=Vector(profile["stem_axis_left"]).normalized()
    C=W+axis*sock["cuff_above_wrist_mm"]
    E=C+axis*profile["lower_centerline_length_mm"]
    S0=Vector(profile["shoulder_center_left_mm"])
    U=(E-S0).normalized(); V=-axis
    h=profile["elbow_fillet_length_mm"]; A=E-U*h; B=E+V*h
    cap=profile["shoulder_cap_length_mm"]
    upper_r=Vector(profile["shoulder_cross_section_radii_mm"])
    elbow_r=Vector(profile["elbow_cross_section_radii_mm"])
    lower_r=Vector(profile["forearm_cross_section_radii_mm"])
    cuff_r=sock["outer_radius_mm"]
    rings=[]
    def add(center,tangent,rx,ry):
        rings.append((Vector(center),Vector(tangent).normalized(),float(rx),float(ry)))
    def smooth(u): return u*u*(3-2*u)
    # Shoulder dome blended to the upper arm. Its section is oval, not a sphere glued on.
    for i in range(25):
        q=i/24
        # Sample near dome tip with extra ring density; round at the shoulder.
        f=math.sqrt(max(.004,1-(1-q)**2))
        add(S0-U*cap*(1-q),U,upper_r.x*f,upper_r.y*f)
    for i in range(1,33):
        q=i/32; r=upper_r.lerp(elbow_r,smooth(q)*.6)
        add(S0.lerp(A,q),U,r.x,r.y)
    # A single broad fillet, tangent-continuous at both ends; no hinge lump or S curve.
    for i in range(1,43):
        q=i/42
        P=(1-q)**2*A+2*(1-q)*q*E+q*q*B
        T=2*(1-q)*(E-A)+2*q*(B-E)
        mix=smooth(q); r=upper_r.lerp(elbow_r,.6+.4*mix)
        add(P,T,r.x,r.y)
    # Blend forearm to a circular cuff along the ACTUAL shaft axis.
    # A circular rim and socket keep the original wrist clearance in the local hand frame.
    for i in range(1,51):
        q=i/50
        pos=B.lerp(C+axis*.135,q)
        if q<.62:
            r=elbow_r.lerp(lower_r,smooth(q/.62))
        else:
            r=lower_r.lerp(Vector((cuff_r+.09,cuff_r+.09)),smooth((q-.62)/.38))
        add(pos,V,r.x,r.y)
    add(C+axis*.06,V,cuff_r+.05,cuff_r+.05)
    add(C,V,cuff_r,cuff_r)
    outer_count=len(rings)
    # Blind bore: all inner rings normal to stem axis, no intersections.
    inner=sock["inner_radius_mm"]; roof=W+axis*sock["socket_top_above_wrist_mm"]
    add(C,V,inner,inner)
    add(C+axis*.09,V,inner,inner)
    add(roof-axis*.06,V,inner,inner)
    add(roof,V,inner-.06,inner-.06)
    verts=[]; faces=[]; bands=len(rings)
    for center,tangent,rx,ry in rings:
        # Project X onto the section plane. This frame is stable for both limbs.
        ux=Vector((1,0,0)); ux=(ux-tangent*ux.dot(tangent)).normalized()
        uy=tangent.cross(ux).normalized()
        for i in range(n):
            angle=2*math.pi*i/n
            p=center+ux*(rx*math.cos(angle))+uy*(ry*math.sin(angle))
            verts.append((sign*p.x,p.y,p.z))
    for j in range(bands-1):
        for i in range(n):
            k=(i+1)%n; faces.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    faces += [tuple(reversed(range(n))),tuple((bands-1)*n+i for i in range(n))]
    o=mesh_obj(root,c,"curved_sleeve",verts,faces,"ABS_Red",True)
    annulus=(outer_count-1)*n
    for i in range(annulus,annulus+n): o.data.polygons[i].use_smooth=False
    o.data.polygons[-1].use_smooth=False
    o.data.polygons[-2].use_smooth=False
    o["wrist_profile_revision"]=4; o["arm_profile_revision"]=4
    o["profile_ring_segments"]=n; o["profile_outer_ring_count"]=outer_count
    o["cuff_above_wrist_mm"]=sock["cuff_above_wrist_mm"]
    return o
def extruded_profile(root,c,role,profile,width,mat,bevel=.16):
    # extrude side profile in YZ along X
    verts=[(x,y,z) for x in [-width/2,width/2] for y,z in profile]
    n=len(profile)
    faces=[tuple(reversed(range(n))),tuple(n+i for i in range(n))]
    faces.extend((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n))
    return mesh_obj(root,c,role,verts,faces,mat,bevel=bevel)
def hand_arc(root,c):
    h=F["hand"]; ri=h["inner_diameter"]/2; ro=h["outer_diameter"]/2; dep=h["thickness"]/2
    zc=h["clamp_center_z"]; start=-90+h["opening_deg"]/2; end=270-h["opening_deg"]/2
    n=72; verts=[]; faces=[]
    for i in range(n+1):
        a=math.radians(start+(end-start)*i/n)
        for r,y in [(ro,-dep),(ri,-dep),(ri,dep),(ro,dep)]:
            verts.append((r*math.cos(a),y+h["depth_center_y_mm"],zc+r*math.sin(a)))
    for i in range(n):
        for j in range(4): faces.append((4*i+j,4*i+(j+1)%4,4*(i+1)+(j+1)%4,4*(i+1)+j))
    faces += [(3,2,1,0),tuple(range(4*n,4*n+4))]
    o=mesh_obj(root,c,"clamp",verts,faces,"ABS_Yellow",bevel=.16)
    o["hand_profile_revision"]=2
    # Smooth cylindrical inner/outer strips only, preserve planar end faces
    for i,p in enumerate(o.data.polygons[:-2]): p.use_smooth=(i%4 in (1,3))
    return o
# Character parts
r,c=new_part("char_head_classic_v001","head","Characters/Heads")
h=F["head"]; R=h["diameter"]/2; H=h["body_height"]; sr=h["stud_diameter"]/2
lathe(r,c,"body",[(3.7,0),(4.25,.12),(4.75,.4),(5.16,.85),(5.43,1.35),(R,1.75),(R,H-1.6),(5.43,H-1.15),(5.16,H-.7),(4.75,H-.27),(4.25,H-.08),(3.8,H)],"ABS_Yellow")
cr=h["collar_diameter"]/2
lathe(r,c,"neck_collar",[(cr-.14,-h["collar_height"]),(cr,-h["collar_height"]+.12),(cr,-.03),(cr-.1,.06)],"ABS_Yellow")
lathe(r,c,"stud",[(sr-.12,H-.03),(sr,H+.12),(sr,H+h["stud_height"]-.15),(sr-.14,H+h["stud_height"])],"ABS_Yellow")
disk_print(r,c,"print_eye_L",1.58,4.95,.58); disk_print(r,c,"print_eye_R",-1.58,4.95,.58); smile_print(r,c)
r,c=new_part("char_torso_classic_v001","torso","Characters/Torsos")
t=F["torso"]
box_frustum(r,c,"shell",t["bottom_width"],t["bottom_depth"],t["top_width"],t["top_depth"],0,t["height"],"ABS_Red",.27)
for side,sign in [("L",1),("R",-1)]:
    r,c=new_part(f"char_arm_{side.lower()}_v004","arm."+side,"Characters/Arms")
    arm_v004_socket(r,c,sign)
    catalog[-1].update({"supersedes_candidate":f"char_arm_{side.lower()}_v003","wrist_profile_revision":4,"arm_profile_revision":4,
                        "note":"Research-based moderate 45-degree bend, compact shoulder, coaxial tilted blind wrist socket; unchanged pivot positions."})
r,c=new_part("char_hand_c_grip_v002","hand","Characters/Hands")
catalog[-1].update({"supersedes_candidate":"char_hand_c_grip_v001","hand_profile_revision":2,"note":"Only grip axial depth widened to 4.0 mm; v004 arm, C opening, stem, pivot and neutral pose unchanged."})
hand_arc(r,c); stem=F["hand"]["wrist_stem_diameter"]/2
lathe(r,c,"wrist_stem",[(stem-.12,.1),(stem,.23),(stem,1.5),(stem-.12,1.62)],"ABS_Yellow",48)
r,c=new_part("char_hips_classic_v001","hips","Characters/Hips")
hip=F["hips"]
box_frustum(r,c,"belt",hip["width"],hip["depth"],hip["width"],hip["depth"],0,hip["height"],"ABS_Blue",.14)
box_frustum(r,c,"center_connector",.45,4.8,.45,4.8,-3.9,.1,"ABS_Blue",.06)
for age in ("adult","child"):
    leg=F["legs"]; axle=leg[age+"_axle_height"]; foot=leg["foot_height"]
    r,c=new_part(f"char_leg_{age}_v001","leg."+age,"Characters/Legs/"+age.title())
    # Equivalent short leg, same curved hip and same foot: only shin length changes
    profile=[(-2.95,.2),(-2.65,1.28),(-1.75,2.1),(-.65,2.48),(1.4,2.5),(2.6,2.05),(3.1,1.13),
             (3.15,-axle),(-4.15,-axle),(-4.15,-axle+foot),(-2.7,-axle+foot),(-2.7,-1.5)]
    extruded_profile(r,c,"hip_shin_foot",profile,leg["width_each"],"ABS_Blue",.13)
# Brick candidates, original geometry (body with real open-bottom cavity)
G=S["brick_grid"]
def brick_body(root,c,kind,n,m):
    pitch=G["pitch"]; W=n*pitch-G["planar_clearance"]; D=m*pitch-G["planar_clearance"]
    height=G["brick_height"] if kind=="brick" else G["plate_height"]; wall=G["wall_thickness"]
    # ring sequence outer bottom, outer top, inner bottom, inner cavity top
    rings=[(W,D,0),(W,D,height),(W-2*wall,D-2*wall,0),(W-2*wall,D-2*wall,height-G["top_thickness"])]
    verts=[(x*w/2,y*d/2,z) for w,d,z in rings for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    faces=[(4,5,6,7),(15,14,13,12)]
    for i in range(4):
        j=(i+1)%4
        faces += [(i,j,4+j,4+i),(j,i,8+i,8+j),(8+j,8+i,12+i,12+j)]
    mesh_obj(root,c,"hollow_body",verts,faces,"ABS_Red",bevel=.10)
    if kind=="tile": return
    radius=G["stud_diameter"]/2
    for i in range(n):
        for j in range(m):
            stud=lathe(root,c,f"stud_{i}_{j}",[(radius-.07,height-.025),(radius,height+.07),(radius,height+G["stud_height"]-.1),(radius-.1,height+G["stud_height"])],"ABS_Red",48)
            # offset geometry, not origin of the entire part
            dx=(i-(n-1)/2)*pitch*MM; dy=(j-(m-1)/2)*pitch*MM
            for v in stud.data.vertices: v.co.x+=dx; v.co.y+=dy
for kind,n,m in [("brick",1,1),("brick",1,2),("brick",2,2),("brick",2,4),("plate",2,4),("tile",1,2)]:
    role=f"{kind}.{n}x{m}"
    r,c=new_part(f"brick_{kind}_{n}x{m}_v001",role,"Bricks/"+{"brick":"Bricks","plate":"Plates","tile":"Tiles"}[kind])
    brick_body(r,c,kind,n,m)
    catalog[-1].update({"stud_grid":[n,m],"nominal_body_height_mm":G["brick_height"] if kind=="brick" else G["plate_height"]})
# Write each isolated library collection. Append the named collection rather than opening as a scene.
for record in catalog:
    r,c=parts[record["role"]]
    fp=ROOT/record["file"]; fp.parent.mkdir(parents=True,exist_ok=True)
    bpy.data.libraries.write(str(fp),{c},fake_user=True,compress=True)
    scene.collection.children.unlink(c)
# Assemble characters from the exact same mesh datablocks.
def instantiate(role,key,col,parent,offset):
    base,col_source=parts[role]; r=base.copy(); col.objects.link(r)
    r.name=key; r["assembly_role"]=key.split("/")[-1]; r.parent=parent; r.location=vmm(offset)
    for o in base.children:
        cl=o.copy(); cl.data=o.data; col.objects.link(cl); cl.parent=r; cl.location=o.location.copy()
        cl.name=key+"__"+o["surface_role"]
    return r
def assemble(age,x):
    col=create_collection("FIGURE__"+age.upper())
    root=bpy.data.objects.new(age+"/ROOT",None); col.objects.link(root); root.location=vmm((x,0,0))
    root.empty_display_size=.001; root["figure_age"]=age
    a=F["legs"][age+"_axle_height"]; hip=F["hips"]; t=F["torso"]; h=F["head"]
    hips=instantiate("hips",age+"/hips",col,root,(0,0,a+hip["axle_to_belt_bottom"]))
    torso=instantiate("torso",age+"/torso",col,hips,(0,0,hip["height"]))
    instantiate("head",age+"/head",col,torso,(0,0,t["height"]+h["collar_height"]))
    for s,sign in [("L",1),("R",-1)]:
        arm=instantiate("arm."+s,age+"/arm."+s,col,torso,(sign*t["shoulder_x"],0,t["shoulder_z"]))
        w=F["arm"]["wrist_from_shoulder_left"]
        hand=instantiate("hand",age+"/hand."+s,col,arm,(sign*w[0],w[1],w[2]))
        ax=Vector(F["arm"]["elbow_profile"]["stem_axis_left"]); ax.x*=sign
        hand.rotation_mode='QUATERNION'
        hand.rotation_quaternion=Vector((0,0,1)).rotation_difference(ax.normalized())
        instantiate("leg."+age,age+"/leg."+s,col,hips,(sign*hip["leg_x"],0,-hip["axle_to_belt_bottom"]))
    bpy.context.view_layer.update()
    return root,col
ages=("adult","child") if opts.age=="both" else (opts.age,)
figures={age:assemble(age,(-13 if age=="adult" else 13) if opts.age=="both" else 0) for age in ages}
assert sum("figure_age" in o for o in scene.objects)==len(ages)
scene["requested_age"]=opts.age
scene["requested_figure_count"]=len(ages)
# Show the candidate assemblies in material viewport on open.
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=="VIEW_3D":
            sp=area.spaces.active; sp.clip_start=.0001; sp.clip_end=100
            sp.shading.color_type='MATERIAL'; sp.region_3d.view_distance=.10; sp.region_3d.view_location=vmm((0,0,20))
            sp.region_3d.view_rotation=Vector((.45,-1,.28)).to_track_quat('Z','Y')
# Scene metadata
scene["standard"]=S["standard"]; scene["asset_status"]="draft"
scene["notice"]="Candidate geometry only. Review in four views, then approve or revise."
(OUT/"catalog_candidate.json").write_text(json.dumps({"schema_version":1,"standard":S["standard"],"assets":catalog},indent=2),encoding="utf-8")
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"Character_Candidates.blend"),compress=True)
if opts.preview:
    # Render requested figures only; do not save render setup in master.
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'; scene.cycles.samples=32; scene.cycles.use_denoising=False
    scene.render.resolution_x=800; scene.render.resolution_y=600; scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new("QA World"); scene.world.use_nodes=True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value=(.24,.24,.24,1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value=.35
    scene.view_settings.view_transform='AgX'; scene.view_settings.exposure=-1.3
    def area(name,location,power,size,target=(0,0,20)):
        d=bpy.data.lights.new(name,'AREA'); o=bpy.data.objects.new(name,d); scene.collection.objects.link(o)
        o.location=vmm(location); d.energy=power; d.shape='DISK'; d.size=size*MM
        o.rotation_euler=(vmm(target)-o.location).to_track_quat('-Z','Y').to_euler()
    area("Key",(-40,-65,80),.16,45); area("Fill",(45,-30,45),.07,40); area("Rim",(10,40,65),.18,40)
    camera_data=bpy.data.cameras.new("QA Camera"); camera=bpy.data.objects.new("QA Camera",camera_data); scene.collection.objects.link(camera)
    camera_data.type='ORTHO'; camera_data.ortho_scale=.068 if opts.age=="both" else .066; camera_data.clip_start=.0001; camera_data.clip_end=2; scene.camera=camera
    for name,position in [("front",(0,-125,19)),("side",(125,-.01,19)),("back",(0,125,19)),("threequarter",(72,-120,62))]:
        camera.location=vmm(position); camera.rotation_euler=(vmm((0,0,19))-camera.location).to_track_quat('-Z','Y').to_euler()
        # side renders one figure because the two overlap from exact lateral camera
        if opts.age=="both": figures["child"][1].hide_render=(name=="side")
        target=(-13 if name=="side" and opts.age=="both" else 0,0,20 if opts.age in ("adult","both") else 17.8)
        camera.rotation_euler=(vmm(target)-camera.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(OUT/("QA_"+name+".png"))
        bpy.ops.render.render(write_still=True)
    # Dedicated visual QA crops from the actual requested figure, not another figure.
    age=ages[0]; ax=F["legs"][age+"_axle_height"]; hip=F["hips"]; torso=F["torso"]
    sx=-13 if opts.age=="both" else 0
    arm_z=ax+hip["axle_to_belt_bottom"]+hip["height"]+torso["shoulder_z"]
    wx,wy,wz=F["arm"]["wrist_from_shoulder_left"]
    if opts.age=="both": figures["child"][1].hide_render=True
    for name,target,offset,scale in [
        ("wrist_closeup",(sx+torso["shoulder_x"]+wx,wy,arm_z+wz-.35),(24,-34,6),.013),
        ("shoulder_closeup",(sx+torso["shoulder_x"]+.5,0,arm_z-.45),(24,-34,6),.013),
        ("arm_side_closeup",(sx+torso["shoulder_x"]+2.8,.5,arm_z-4.1),(40,0,0),.021)
    ]:
        camera_data.ortho_scale=scale
        camera.location=vmm(tuple(t+o for t,o in zip(target,offset)))
        camera.rotation_euler=(vmm(target)-camera.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(OUT/("QA_"+name+".png"))
        bpy.ops.render.render(write_still=True)
print("Created candidate library:",OUT)
