"""The opening scene (intro) and six matching device scenes for the channel overview. blender -b -P devices.py -- <name> <outdir> [frame ...]   (no frame: all)"""
import mathutils
from pathlib import Path
import sys
name, outdir, *only = sys.argv[sys.argv.index("--") + 1:]
sys.argv = ["x", "--", "x", "x"]
src = Path(__file__).with_name("basement.py").read_text(); exec(src[:src.index("# Room 5 x")])
WORK = Path(__file__).parent.parent / "work"; V = mathutils.Vector; N = {"speech": 105, "intro": 315}.get(name, 75)
def linear(h): return tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5))
desk = mat("desk", linear("#7a5234"), .38); paint = mat("wall2", linear("#24476b"), .9, noise=.06, scale=2, bump=.05)
ink = mat("ink", (.012, .013, .016), .28); alu = mat("alu", (.55, .57, .6), .32, 1.); ceramic = mat("ceramic", linear("#e8e2d6"), .3); leaf = mat("leaf", linear("#2f7d4f"), .55); terracotta = mat("terra", linear("#c0643c"), .8); fabric = mat("fabric", linear("#39424f"), .95, noise=.35, scale=90, bump=.5)
# Walnut grain
n = desk.node_tree; w = n.nodes.new("ShaderNodeTexNoise"); mp = n.nodes.new("ShaderNodeMapping"); co = n.nodes.new("ShaderNodeTexCoord"); mp.inputs["Scale"].default_value = (.6, 9, 9); w.inputs["Scale"].default_value = 2.2; w.inputs["Detail"].default_value = 10
rp = n.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = .3; rp.color_ramp.elements[1].position = .72; rp.color_ramp.elements[0].color = (*linear("#4d2f1c"), 1); rp.color_ramp.elements[1].color = (*linear("#94643e"), 1)
n.links.new(co.outputs["Object"], mp.inputs[0]); n.links.new(mp.outputs[0], w.inputs["Vector"]); n.links.new(w.outputs["Fac"], rp.inputs[0]); n.links.new(rp.outputs[0], n.nodes["Principled BSDF"].inputs["Base Color"])

def glow(nm, col, e):
    m = bpy.data.materials.new(nm); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = e; return m
def screen_mat(path, seq=0):
    m = bpy.data.materials.new("screen"); m.use_nodes = True; k = m.node_tree; b = k.nodes["Principled BSDF"]; t = k.nodes.new("ShaderNodeTexImage"); im = bpy.data.images.load(str(path)); t.image = im; t.extension = "EXTEND"
    if seq: im.source = "SEQUENCE"; t.image_user.frame_duration = seq; t.image_user.frame_start = 1; t.image_user.use_auto_refresh = True
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Roughness"].default_value = .12; b.inputs["Specular IOR Level"].default_value = .25; k.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.; return m
def parent(objs, loc, rot):
    e = bpy.data.objects.new("e", None); sc.collection.objects.link(e)
    for o in objs: o.parent = e
    e.location = loc; e.rotation_euler = rot; return e
def slab(w, h, d, r, m, y=0):  # a rounded plate in the xz plane, its front at y
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y + d / 2, h / 2)); o = bpy.context.object; o.scale = (w, d, h); bpy.ops.object.transform_apply(location=False, rotation=False)
    b = o.modifiers.new("b", "BEVEL"); b.limit_method = "ANGLE"; b.width = r; b.segments = 10; b.affect = "EDGES"; o.data.materials.append(m)
    bw = o.data.attributes.new("bevel_weight_edge", "FLOAT", "EDGE")
    for e in o.data.edges: v1, v2 = (o.data.vertices[i].co for i in e.vertices); bw.data[e.index].value = 1. if abs(v1.y - v2.y) > 1e-6 else 0.
    b.limit_method = "WEIGHT"; b2 = o.modifiers.new("b2", "BEVEL"); b2.width = min(.012, d * .3); b2.segments = 3; b2.limit_method = "ANGLE"; bpy.ops.object.shade_smooth_by_angle(); return o
def face(w, h, m, z, y, r=0):
    import bmesh
    me = bpy.data.meshes.new("f"); o = bpy.data.objects.new("f", me); sc.collection.objects.link(o); bm = bmesh.new(); pts = []
    for cx, cz, a0 in ((w / 2 - r, h - r, 0), (-w / 2 + r, h - r, 90), (-w / 2 + r, r, 180), (w / 2 - r, r, 270)):
        for i in range(13 if r else 1): a = math.radians(a0 + i * 7.5); pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    f = bm.faces.new([bm.verts.new((x, y, z + q)) for x, q in pts]); uv = bm.loops.layers.uv.new()
    for l, (x, q) in zip(f.loops, pts): l[uv].uv = (x / w + .5, q / h)
    bm.normal_update()
    if f.normal.y > 0: f.normal_flip()
    bm.to_mesh(me); bm.free(); me.materials.append(m); return o
def tablet(m): return [slab(3.36, 2.16, .09, .13, ink), face(3.2, 2.0, m, .08, -.004, .03)]
def phone(m): return [slab(1.18, 2.18, .09, .17, alu), face(1.15, 2.15, ink, .015, -.003, .16), face(1.08, 2.1, m, .04, -.006, .13)]
def laptop(m):
    lid = parent([slab(3.5, 2.28, .05, .1, alu), face(3.44, 2.22, ink, .03, -.003, .08), face(3.3, 2.0625, m, .13, -.006, .03)], (0, 0, .09), (math.radians(-14), 0, 0))
    o = [lid, box((0, -1.15, .045), (3.5, 2.3, .07), alu, .03), box((0, -.85, .083), (3.0, 1.0, .006), ink, .003), box((0, -1.8, .083), (1.1, .7, .004), mat("pad", (.4, .42, .45), .35, 1.), .002)]
    for r in range(5):
        for c in range(14): o.append(box((-1.4 + c * .2154, -.45 - r * .2, .09), (.185, .165, .012), mat("key", (.03, .03, .035), .5) if not (r or c) else bpy.data.materials["key"], .006))
    return o
def plant(x, y, s=1.):
    cyl((x, y, 0), (x, y, .5 * s), .27 * s, terracotta); random.seed(3)
    for i in range(34):
        a = i * 2.4; t = random.uniform(.35, 1.); L = random.uniform(.55, .95) * s
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=16, ring_count=8); o = bpy.context.object; o.scale = (.075 * s, .012 * s, L / 2); o.data.materials.append(leaf); bpy.ops.object.shade_smooth()
        d = V((math.cos(a) * t, math.sin(a) * t, 1.15)).normalized(); o.location = V((x, y, .48 * s)) + d * L / 2; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
def mug(x, y): cyl((x, y, 0), (x, y, .42), .2, ceramic, 64); cyl((x, y, .421), (x, y, .423), .178, mat("coffee", (.03, .015, .008), .1), 64); bpy.ops.mesh.primitive_torus_add(location=(x + .22, y, .21), rotation=(math.pi / 2, 0, 0), major_radius=.12, minor_radius=.028); bpy.context.object.data.materials.append(ceramic); bpy.ops.object.shade_smooth()
def lamp(x, y):
    cyl((x, y, 0), (x, y, .06), .3, ink); cyl((x, y, 0), (x, y, 1.1), .025, ink); bpy.ops.mesh.primitive_cone_add(radius1=.48, radius2=.3, depth=.6, location=(x, y, 1.35), vertices=64, end_fill_type="NOTHING"); bpy.context.object.data.materials.append(glow("shade", (1., .6, .3), 1.05)); bpy.ops.object.shade_smooth()
    l = bpy.data.lights.new("l", "POINT"); l.energy = 60 if name != "intro" else 130; l.color = (1, .62, .33); l.shadow_soft_size = .25; o = bpy.data.objects.new("l", l); o.location = (x, y, 1.3); sc.collection.objects.link(o)
def area(loc, at, e, size, col): 
    l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new("a", l); o.visible_glossy = False; o.location = loc; o.rotation_euler = (V(at) - V(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
def speaker(x, y, s=1.):
    cyl((x, y, .02 * s), (x, y, 1.25 * s), .52 * s, fabric, 96); o = bpy.context.object; b = o.modifiers.new("b", "BEVEL"); b.width = .14 * s; b.segments = 10; cyl((x, y, 1.2 * s), (x, y, 1.262 * s), .36 * s, ink, 96)
    bpy.ops.mesh.primitive_torus_add(location=(x, y, 1.262 * s), major_radius=.33 * s, minor_radius=.022 * s, major_segments=96); bpy.context.object.data.materials.append(glow("ring", (.0, .55, 1.), 6)); bpy.ops.object.shade_smooth()
def book(x, y, z, c, r): box((x, y, z), (1.1, .78, .12), mat("bk" + c, linear(c), .6), .012, r)

box((0, 0, -.1), (16, 7, .2), desk, .03); box((0, 2.6, 3), (16, .1, 8), paint, 0)
seqs = WORK / "seq"; clips = WORK / "clips"; focus = V((0, 0, 1.1))
if name == "banner":  # on the wall
    parent(tablet(screen_mat(seqs / "in_banner/0001.jpg", 130)), (0, 2.45, .95), (0, 0, 0)); plant(-2.75, 1.7, 1.25); lamp(2.7, 1.7); mug(1.75, 1.35); book(-1.15, 1.75, .06, "#c0643c", .1); book(-1.12, 1.75, .18, "#e8e2d6", -.05)
    A, B, at0, at1 = (1.9, -3.6, 2.5), (-.62, .02, 2.12), (0, 2.4, 1.75), (-.62, 2.4, 2.16); focus = V((-.4, 2.4, 2))
elif name in ("popup", "email"):
    laptop(screen_mat(seqs / "in_popup/0001.jpg", 130) if name == "popup" else screen_mat(clips / "mail.png")); plant(-2.9, .9, 1.15); lamp(2.85, 1.0); mug(2.35, -.9)
    A, B, at0, at1 = ((-2.6, -5.0, 2.7), (-.12, -3.0, 1.45), (0, 0, 1.0), (0, .2, 1.27)) if name == "popup" else ((2.8, -5.0, 2.6), (.75, -3.75, 1.75), (0, 0, 1.0), (.3, .2, 1.22))
elif name in ("push", "inbox"):
    e = parent(phone(screen_mat(clips / ("push_lock.png" if name == "push" else "inbox_open.png"))), (0, 0, .1), (math.radians(-12), 0, 0)); box((0, .3, .06), (.8, .8, .12), alu, .05); box((0, .42, .5), (.4, .06, .9), alu, .02)
    if name == "push": plant(-2.0, 1.2, 1.2); lamp(2.1, 1.3); mug(1.35, -.2)
    else: lamp(-2.1, 1.3); plant(2.2, 1.3, 1.2); book(1.45, .2, .06, "#0fa3a3", .3); book(1.42, .2, .18, "#e8e2d6", .1)
    s = 1 if name == "push" else -1
    A, B, at0, at1 = (2.2 * s, -4.4, 2.3), (.35 * s, -2.7, 1.5), (0, 0, 1.1), (0, 0, 1.18)
elif name == "intro":  # the evening home: wall tablet, phone, speaker on the right, room for the title on the left
    parent(tablet(screen_mat(clips / "in_banner/00000.jpg")), (1.75, 2.45, 1.15), (0, 0, 0)); lamp(3.75, 1.35); plant(-.75, 1.75, 1.15); mug(2.75, .1); book(3.3, .75, .06, "#c0643c", .15); book(3.27, .75, .18, "#e8e2d6", -.05)
    e = parent(phone(screen_mat(clips / "lock_empty.png")), (0, 0, .1), (math.radians(-12), 0, 0)); st = parent([e, box((0, .3, .06), (.8, .8, .12), alu, .05), box((0, .42, .5), (.4, .06, .9), alu, .02)], (1.7, .1, 0), (0, 0, math.radians(10))); st.scale = (.64,) * 3
    speaker(.2, .75, .82); glow_ring = bpy.data.materials["ring"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; glow_ring.default_value = 1.2
    A, B, at0, at1 = (-1.0, -7.1, 2.75), (-.25, -6.45, 2.35), (-.3, 1, 1.5), (-.2, 1, 1.5); focus = V((1.5, .8, 1.3))
elif name == "speech":
    speaker(0, 0)
    ring = bpy.data.materials["ring"]
    st = ring.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f in range(1, N + 1, 5): st.default_value = 4 + 5 * abs(math.sin(f * .19)) * (f > 12); st.keyframe_insert("default_value", frame=f)
    plant(-2.3, 1.3, 1.25); lamp(2.5, 1.4); mug(1.25, .1); book(-1.35, .5, .06, "#c0643c", .25); book(-1.3, .5, .18, "#e8e2d6", .05)
    A, B, at0, at1 = (-2.2, -4.6, 2.5), (.75, -3.7, 1.75), (0, 0, .8), (.55, 0, .95); focus = V((0, -.4, 1.))
area((-4, -5, 5.5), (0, 0, 1), 330 if name != "intro" else 210, 3.5, (.62, .78, 1.)); area((4.5, -3, 4), (0, 0, 1), 110, 2, (1, .8, .62)); area((0, 1.2, 5), (0, 2.4, 1.5), 60, 3, (.4, .6, 1.))
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.lens = 34
cd.dof.use_dof = True; cd.dof.aperture_fstop = .9 if name != "banner" else 2.
ez = lambda x: x * x * x * (x * (6 * x - 15) + 10)
for f in range(1, N + 1):
    u = min(1, max(0, (f - 4) / 66)); k = ez(u) if name != "intro" else 1 - (1 - (f - 1) / N) ** 1.6; d = (f - 1) / N
    p = V(A).lerp(V(B), k); a = V(at0).lerp(V(at1), k); cam.location = p; cam.rotation_euler = (a - p).to_track_quat("-Z", "Y").to_euler(); cd.dof.focus_distance = (focus - p).length
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); cd.dof.keyframe_insert("focus_distance", frame=f)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.012, .02, .04, 1)
sc.render.engine = "CYCLES"; sc.cycles.samples = 28; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .06; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.use_persistent_data = True; sc.render.use_motion_blur = False
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices()
for d in p.devices: d.use = d.type == "METAL"
sc.cycles.device = "GPU"; sc.cycles.denoising_use_gpu = True
sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if name == "intro" else (1280, 800); sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 94
sc.frame_start, sc.frame_end = 1, N; Path(outdir).mkdir(parents=True, exist_ok=True)
if only:
    for f in map(int, only): sc.frame_set(f); sc.render.filepath = f"{outdir}/t{f:04d}.jpg"; bpy.ops.render.render(write_still=True)
else: sc.render.filepath = f"{outdir}/"; bpy.ops.render.render(animation=True)
