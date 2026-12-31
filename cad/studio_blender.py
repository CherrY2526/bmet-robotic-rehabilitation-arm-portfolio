"""Usage: blender -b -t 4 -P studio_blender.py -- manifest.json output_dir"""
import bpy, bmesh, math, sys, json
from mathutils import Vector
from pathlib import Path
manifest=json.loads(Path(sys.argv[sys.argv.index("--")+1]).read_text())
out=Path(sys.argv[sys.argv.index("--")+2]);out.mkdir(exist_ok=True)
def look(obj,at):
    obj.rotation_euler=(Vector(at)-obj.location).to_track_quat('-Z','Y').to_euler()
def mat(rgb):
    m=bpy.data.materials.new("CAD finish");m.diffuse_color=(*rgb,1);m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*(v**2.2 for v in rgb),1);bs.inputs["Roughness"].default_value=.48
    return m
def light(name,loc,watts,size,at):
    d=bpy.data.lights.new(name,'AREA');d.energy=watts;d.shape='DISK';d.size=size
    o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc;look(o,at)
def render(rows,name,w,h,view=(1.5,-2.7,1.35),floor=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    objs=[]
    for r in rows:
        bpy.ops.wm.stl_import(filepath=r["mesh"])
        o=bpy.context.object;o.name=r["name"]
        o.scale=(.001,)*3
        # The STL mesh is only used for visualization here; clean duplicates.
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.00001)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
        o.data.materials.append(mat(r["rgb"]))
        objs.append(o)
    bpy.context.view_layer.update()
    corners=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box]
    lo=Vector(tuple(min(c[i] for c in corners) for i in range(3)))
    hi=Vector(tuple(max(c[i] for c in corners) for i in range(3)))
    center=(lo+hi)*.5; extent=max(hi-lo)
    # Ground catches shadows; not part of CAD.
    if floor:
        bpy.ops.mesh.primitive_plane_add(size=extent*15,location=(center.x,center.y,lo.z-.001))
        bpy.context.object.data.materials.append(mat((.86,.9,.92)))
    world=bpy.data.worlds.new("Studio");scene.world=world;world.use_nodes=True;world.node_tree.nodes.get("Background").inputs[0].default_value=(.74,.82,.88,1);world.node_tree.nodes.get("Background").inputs[1].default_value=.45
    camd=bpy.data.cameras.new("Camera");cam=bpy.data.objects.new("Camera",camd);bpy.context.collection.objects.link(cam);scene.camera=cam
    cam.location=center+Vector(view).normalized()*extent*3;look(cam,center);camd.type='ORTHO';camd.clip_start=.00001;camd.clip_end=100
    # Fit projected geometry, not a cubic bounding box.
    inv=cam.rotation_euler.to_matrix().transposed()
    proj=[inv@(c-center) for c in corners]
    xlen=max(p.x for p in proj)-min(p.x for p in proj);ylen=max(p.y for p in proj)-min(p.y for p in proj)
    camd.ortho_scale=max(xlen,ylen*w/h)*1.18
    light("Key",center+Vector((-2,-3,4))*extent,22*extent**2/.04,extent*3,center)
    light("Fill",center+Vector((3,-1,2))*extent,12*extent**2/.04,extent*3,center)
    light("Rim",center+Vector((1,3,3))*extent,20*extent**2/.04,extent*2,center)
    scene.render.engine="CYCLES";scene.cycles.samples=36 if len(rows)>1 else 16;scene.cycles.use_denoising=False
    scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.resolution_percentage=100
    scene.view_settings.view_transform='AgX';scene.view_settings.exposure=-.3;scene.render.image_settings.file_format='PNG'
    scene.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
subset=sys.argv[sys.argv.index("--")+3:]
if not subset:
    render(manifest["home"],"home",1050,880)
    render(manifest["exploded"],"exploded",1050,920)
for i,r in enumerate(manifest["parts"]):
    if not subset or str(i) in subset:render([r],f"part_{i:02d}",400,290,(1.7,-2.7,2.4))
