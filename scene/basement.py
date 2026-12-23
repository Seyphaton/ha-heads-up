"""The basement seen by a security camera. Own work, modelled in code. blender -b -P basement.py -- dry|wet out.png"""
import bpy, math, random, sys
kind, out = sys.argv[sys.argv.index("--") + 1:]
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, col, rough=.6, metal=0., noise=0., scale=6., bump=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; b = n.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if noise or bump:
        t = n.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 12
        g = n.nodes.new("ShaderNodeTexCoord"); n.links.new(g.outputs["Object"], t.inputs["Vector"])
        r = n.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .75
        r.color_ramp.elements[0].color = (*[c * (1 - noise) for c in col], 1); r.color_ramp.elements[1].color = (*[min(1, c * (1 + noise)) for c in col], 1)
        n.links.new(t.outputs["Fac"], r.inputs["Fac"]); n.links.new(r.outputs["Color"], b.inputs["Base Color"])
        if bump:
            u = n.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; n.links.new(t.outputs["Fac"], u.inputs["Height"]); n.links.new(u.outputs["Normal"], b.inputs["Normal"])
    return m
wall = mat("wall", (.42, .42, .42), .9, noise=.25, scale=2.5, bump=.25); floor = mat("floor", (.30, .30, .30), .8, noise=.4, scale=1.6, bump=.2)
white = mat("white", (.8, .8, .8), .3); dark = mat("dark", (.03, .03, .03), .15); steel = mat("steel", (.6, .6, .6), .3, 1.); copper = mat("copper", (.45, .4, .36), .35, 1.)
card = mat("card", (.42, .33, .24), .85, noise=.12, scale=3); wood = mat("wood", (.35, .27, .2), .7, noise=.3, scale=5); cloth = mat("cloth", (.5, .5, .55), .95, noise=.2, scale=20); black = mat("black", (.05, .05, .05), .6)

def box(loc, size, m, bevel=.01, rot=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=(0, 0, rot)); o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3
    return o
def cyl(a, b, r, m, v=48):
    d = [b[i] - a[i] for i in range(3)]; L = math.sqrt(sum(x * x for x in d))
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=L, vertices=v, location=[(a[i] + b[i]) / 2 for i in range(3)], rotation=(0, math.acos(d[2] / L), math.atan2(d[1], d[0])))
    o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth_by_angle(); return o

# Room 5 x 4.4 x 2.4 m, camera in the corner at (0, 0)
box((2.5, 2.2, -.05), (5.4, 4.8, .1), floor, 0); box((2.5, 4.45, 1.2), (5.4, .1, 2.4), wall, 0); box((5.05, 2.2, 1.2), (.1, 4.8, 2.4), wall, 0)
box((-.05, 2.2, 1.2), (.1, 4.8, 2.4), wall, 0); box((2.5, -.05, 1.2), (5.4, .1, 2.4), wall, 0); box((2.5, 2.2, 2.45), (5.4, 4.8, .1), wall, 0)
for y in (1.2, 2.6): box((2.5, y, 2.33), (5, .12, .16), wood, .005)
# Washer and dryer on the back wall
for i, x in enumerate((2.35, 3.02)):
    box((x, 4.08, .43), (.6, .6, .85), white, .025); box((x, 3.775, .77), (.56, .012, .11), mat(f"p{i}", (.55, .55, .55), .4), .003)
    bpy.ops.mesh.primitive_torus_add(location=(x, 3.77, .41), rotation=(math.pi / 2, 0, 0), major_radius=.185, minor_radius=.03, major_segments=64); bpy.context.object.data.materials.append(steel); bpy.ops.object.shade_smooth()
    cyl((x, 3.785, .41), (x, 3.755, .41), .165, dark); cyl((x + .17, 3.78, .77), (x + .17, 3.745, .77), .03, steel); box((x - .12, 3.766, .77), (.16, .01, .05), dark, .002)
box((2.68, 4.05, .90), (.42, .3, .07), cloth, .03, .15); box((3.1, 4.1, .97), (.13, .1, .2), mat("det", (.7, .7, .75), .4), .02)
# Water heater, with pipes that cross the back wall
cyl((4.45, 3.95, .15), (4.45, 3.95, 1.65), .29, white, 64); cyl((4.45, 3.95, 1.65), (4.45, 3.95, 1.70), .25, steel, 64); box((4.33, 3.68, .55), (.18, .04, .14), dark)
for dx in (-.1, .1): cyl((4.45 + dx, 3.95, 1.68), (4.45 + dx, 3.95, 2.1), .017, copper)
for z, dx in ((2.1, -.1), (2.02, .1)):
    cyl((.3, 4.34, z), (4.45 + dx, 4.34, z), .02, copper); cyl((4.45 + dx, 4.34, z), (4.45 + dx, 3.95, z), .017, copper)
    for x in (.8, 1.8, 2.8, 3.8): box((x, 4.37, z), (.03, .08, .06), steel, .003)
cyl((1.7, 4.34, 2.1), (1.7, 4.34, .5), .02, copper); cyl((1.7, 4.34, 1.15), (1.7, 4.2, 1.15), .014, steel); cyl((1.7, 4.23, 1.15), (1.7, 4.19, 1.15), .045, steel)
cyl((.55, 4.3, 0), (.55, 4.3, 2.4), .055, mat("drain", (.33, .33, .34), .5))
# Shelf with boxes on the right wall
for x, y in ((4.95, 1.15), (4.95, 2.75), (4.55, 1.15), (4.55, 2.75)): box((x, y, .95), (.035, .035, 1.9), steel, .003)
for z in (.25, .8, 1.35, 1.88): box((4.75, 1.95, z), (.44, 1.64, .025), wood, .003)
for z in (.265, .815, 1.365):
    y = 1.3
    while y < 2.6:
        w, h = random.uniform(.22, .38), random.uniform(.2, .4); box((4.74 + random.uniform(-.02, .02), y + w / 2, z + h / 2), (.33, w, h), random.choice((card, card, white, black, wood)), .006, random.uniform(-.08, .08)); y += w + random.uniform(.03, .1)
# Boxes on the floor, a basket, a bicycle wheel at the wall, a stepladder
box((1.05, 3.95, .19), (.5, .42, .38), card, .006, .12); box((1.02, 3.97, .51), (.4, .36, .26), card, .006, -.1); box((3.55, 2.55, .15), (.46, .34, .3), card, .006, .5)
cyl((1.75, 3.45, 0), (1.75, 3.45, .34), .21, mat("basket", (.6, .6, .58), .8)); cyl((1.75, 3.45, .3), (1.75, 3.45, .39), .18, cloth)
for y in (3.0, 3.35): cyl((.12, y, 0), (.05, y, 1.75), .018, steel)
for z in (.3, .6, .9, 1.2, 1.5): cyl((.10, 3.0, z), (.10, 3.35, z), .014, steel)

if kind == "wet":
    m = bpy.data.materials.new("water"); m.use_nodes = True; n = m.node_tree; N, L = n.nodes, n.links; N.remove(N["Principled BSDF"])
    # Wet floor: what is below gets darker, on top a clear reflection.
    td = N.new("ShaderNodeBsdfTransparent"); td.inputs[0].default_value = (.36, .37, .39, 1); gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .035
    fr = N.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.6; m1 = N.new("ShaderNodeMixShader"); L.new(fr.outputs[0], m1.inputs[0]); L.new(td.outputs[0], m1.inputs[1]); L.new(gl.outputs[0], m1.inputs[2])
    tc = N.new("ShaderNodeBsdfTransparent"); m2 = N.new("ShaderNodeMixShader"); L.new(tc.outputs[0], m2.inputs[1]); L.new(m1.outputs[0], m2.inputs[2]); L.new(m2.outputs[0], N["Material Output"].inputs[0])
    co = N.new("ShaderNodeTexCoord"); ge = N.new("ShaderNodeNewGeometry")
    ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 1.5; ns.inputs["Detail"].default_value = 1.5; L.new(ge.outputs["Position"], ns.inputs["Vector"])
    vd = N.new("ShaderNodeVectorMath"); vd.operation = "DISTANCE"; vd.inputs[1].default_value = (2.35, 3.1, 0.004); L.new(ge.outputs["Position"], vd.inputs[0])
    ma = N.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = 1.9; L.new(ns.outputs["Fac"], ma.inputs[0]); L.new(vd.outputs["Value"], ma.inputs[2])
    rp = N.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = .0; rp.color_ramp.elements[0].color = (1, 1, 1, 1); rp.color_ramp.elements[1].position = 1; rp.color_ramp.elements[1].color = (0, 0, 0, 1)
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 2.52; mr.inputs["From Max"].default_value = 2.60; L.new(ma.outputs[0], mr.inputs["Value"]); L.new(mr.outputs[0], rp.inputs["Fac"]); L.new(rp.outputs["Color"], m2.inputs[0])
    wv = N.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.rings_direction = "SPHERICAL"; wv.inputs["Scale"].default_value = 3.2; wv.inputs["Distortion"].default_value = .6
    mp = N.new("ShaderNodeVectorMath"); mp.operation = "SUBTRACT"; mp.inputs[1].default_value = (1.72, 3.05, 0); L.new(ge.outputs["Position"], mp.inputs[0]); L.new(mp.outputs[0], wv.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .05; bp.inputs["Distance"].default_value = .02; L.new(wv.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], gl.inputs["Normal"]); L.new(bp.outputs["Normal"], fr.inputs["Normal"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(2.5, 2.2, .004)); o = bpy.context.object; o.scale = (4.9, 4.3, 1); o.data.materials.append(m)
    spray = mat("spray", (.9, .9, .9), .1); spray.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (.8, .85, .9, 1); spray.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .25
    for j in range(12):  # the joint at the valve sprays: thin arcs that fall into the puddle
        vx, vy, vz = random.uniform(-.35, .4), random.uniform(-1.5, -.9), random.uniform(-.1, .7); p = (1.7, 4.2, 1.15); tt = 0
        while p[2] > .01:
            tt += .03; q = (1.7 + vx * tt, 4.2 + vy * tt, 1.15 + vz * tt - 4.9 * tt * tt)
            if random.random() < .82: cyl(p, q, random.uniform(.002, .0045), spray, 8)
            p = q

cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.lens = 23; cam.location = (.7, .6, 2.12)
import mathutils
cam.rotation_euler = (mathutils.Vector((2.5, 3.5, .62)) - cam.location).to_track_quat("-Z", "Y").to_euler()
def light(kind_, loc, e, size=.1):
    l = bpy.data.lights.new("l", kind_); l.energy = e
    if kind_ == "AREA": l.size = size
    o = bpy.data.objects.new("l", l); o.location = loc; sc.collection.objects.link(o); return o
ir = light("SPOT", (.6, .42, 2.27), 330); ir.data.spot_size = math.radians(118); ir.data.spot_blend = .9; ir.data.shadow_soft_size = .05; ir.rotation_euler = cam.rotation_euler
light("AREA", (2.5, 2.2, 2.38), 9, 1.6)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.01, .01, .01, 1)
sc.render.engine = "CYCLES"; sc.cycles.samples = 96; sc.cycles.use_denoising = True
try:
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices()
    for d in p.devices: d.use = True
    sc.cycles.device = "GPU"
except Exception as e: print("cpu", e)
sc.render.resolution_x, sc.render.resolution_y = 1600, 900; sc.view_settings.view_transform = "AgX"; sc.render.filepath = out; sc.render.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
