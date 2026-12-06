# HasthiPeel mascot as a soft 3D clay toy, built and animated from code in headless Blender (EEVEE).
#   blender -b -P clay_elephant.py -- still <out.png> <frame> [res%]
#   blender -b -P clay_elephant.py -- anim  <out_prefix> [res%] [frame_step]
# The little elephant looks down at a plum cake, turns to camera, blinks, raises his trunk and waves.
import sys, math, bpy, bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
MODE, OUT = argv[0], argv[1]
FRAME = int(argv[2]) if MODE == "still" else 1
RES = int(argv[3] if MODE == "still" and len(argv) > 3 else (argv[2] if MODE == "anim" and len(argv) > 2 else 100))
FPS, N = 24, 240

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, RES
sc.render.fps, sc.frame_start, sc.frame_end = FPS, 1, N
ee = sc.eevee
ee.taa_render_samples = 32
ee.use_gtao, ee.gtao_distance, ee.gtao_factor = True, 0.6, 1.2
ee.use_soft_shadows = True
ee.shadow_cube_size, ee.shadow_cascade_size = "2048", "2048"
ee.use_bloom, ee.bloom_intensity, ee.bloom_threshold = True, 0.03, 1.6
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"

def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1,)

# ---------- clay material: matte, a little subsurface, fingerprint-ish bumps ----------
def clay(name, hexc, rough=0.62, sss=0.08, bump=0.12, emit=None, emit_strength=0.0, spec=0.25):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(hexc)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (0.25, 0.12, 0.08)
    b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = srgb(emit); b.inputs["Emission Strength"].default_value = emit_strength
    if bump:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 9; n1.inputs["Detail"].default_value = 6
        vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 38
        mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "ADD"
        sc1 = nt.nodes.new("ShaderNodeMath"); sc1.operation = "MULTIPLY"; sc1.inputs[1].default_value = 0.35
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.02
        nt.links.new(tc.outputs["Object"], n1.inputs["Vector"]); nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
        nt.links.new(vo.outputs["Distance"], sc1.inputs[0])
        nt.links.new(n1.outputs["Fac"], mx.inputs[0]); nt.links.new(sc1.outputs[0], mx.inputs[1])
        nt.links.new(mx.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

M = dict(
    skin=clay("skin", "#93A4B9", sss=0.12),
    skin_d=clay("skin_d", "#8495AA", sss=0.1),
    inner=clay("inner_ear", "#E7B3AC", sss=0.15),
    blush=clay("blush", "#E9A9A0", rough=0.8, bump=0.05),
    eye=clay("eye", "#1E1A24", rough=0.12, sss=0, bump=0, spec=0.6),
    white=clay("hi", "#FFFFFF", rough=0.3, sss=0, bump=0, emit="#FFFFFF", emit_strength=2.5),
    tusk=clay("tusk", "#FBF1DE", rough=0.45, sss=0.1),
    apron=clay("apron", "#F7F2E8", rough=0.75, sss=0.05),
    orange=clay("orange", "#E98B32", rough=0.5),
    floor=clay("floor", "#E3B48A", rough=0.85, sss=0, bump=0.04),
    plate=clay("plate", "#F4EBDD", rough=0.4, bump=0.03),
    cake=clay("cake", "#4C2B1D", rough=0.7, bump=0.25),
    icing=clay("icing", "#FFF8EC", rough=0.5, bump=0.05),
    cherry=clay("cherry", "#B8302A", rough=0.25, bump=0.02),
    lantern=clay("lantern", "#F4A043", rough=0.6, sss=0.3, emit="#FFB860", emit_strength=0.9, bump=0.03),
    string=clay("string", "#3A2A20", bump=0),
)

def smooth(o, levels=2):
    for p in o.data.polygons: p.use_smooth = True
    if levels:
        mod = o.modifiers.new("sub", "SUBSURF"); mod.levels = mod.render_levels = levels

def sphere(name, loc, scale, mat, r=1.0, rot=(0, 0, 0), sub=2):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=16, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(mat); smooth(o, sub); return o

def cyl(name, loc, r, depth, mat, rot=(0, 0, 0), verts=48, sub=1):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object; o.name = name; o.data.materials.append(mat)
    if sub:
        bev = o.modifiers.new("bev", "BEVEL"); bev.width = min(r, depth) * 0.18; bev.segments = 4
    for p in o.data.polygons: p.use_smooth = True
    return o

def world_loc(o):  # at setup time nothing is rotated or scaled, so world position = sum of locations
    v = Vector(o.location)
    while o.parent: o = o.parent; v += Vector(o.location)
    return v
def parent(child, par):
    from mathutils import Matrix
    child.parent = par; child.matrix_parent_inverse = Matrix.Translation(world_loc(par)).inverted()

# ---------- backdrop: a curved cyclorama ----------
prof = [(-10, 0)] + [(4 + 3 * math.sin(a), 3 - 3 * math.cos(a)) for a in [i * math.pi / 2 / 12 for i in range(13)]] + [(7, 14)]
me = bpy.data.meshes.new("cyc"); bm = bmesh.new()
rows = [[bm.verts.new((x, y, z)) for (y, z) in prof] for x in (-14, 14)]
for i in range(len(prof) - 1):
    bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
bm.to_mesh(me); bm.free()
cycl = bpy.data.objects.new("cyc", me); sc.collection.objects.link(cycl); cycl.data.materials.append(M["floor"])
for p in me.polygons: p.use_smooth = True

# ---------- the elephant ----------
root = bpy.data.objects.new("root", None); sc.collection.objects.link(root)
body = sphere("body", (0, 0, 0.86), (1.0, 0.9, 0.95), M["skin"], r=0.86)
parts_body = [body]
# legs: front legs come down to stubby feet; hind legs stick out to the sides (sitting)
for s in (-1, 1):
    parts_body.append(sphere(f"fleg{s}", (s * 0.38, -0.42, 0.42), (0.26, 0.3, 0.4), M["skin"]))
    parts_body.append(sphere(f"ffoot{s}", (s * 0.40, -0.62, 0.18), (0.27, 0.3, 0.2), M["skin"]))
    parts_body.append(sphere(f"hfoot{s}", (s * 0.74, -0.28, 0.2), (0.3, 0.36, 0.22), M["skin"]))
    for k, dx in enumerate((-0.11, 0, 0.11)):
        parts_body.append(sphere(f"nail{s}{k}", (s * 0.40 + dx, -0.9, 0.14), (0.06, 0.035, 0.05), M["tusk"], sub=1))
    parts_body.append(sphere(f"arm{s}", (s * 0.78, -0.3, 1.0), (0.2, 0.22, 0.34), M["skin"], rot=(0, s * -0.5, 0)))

# apron: a shell of the body sphere, trimmed to a front panel, plus a bib and neck strap
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.86, location=(0, 0, 0.86), segments=160, ring_count=80)
apr = bpy.context.object; apr.name = "apron"; apr.scale = (1.025, 0.93, 0.975)
bpy.ops.object.transform_apply(scale=True)
bm = bmesh.new(); bm.from_mesh(apr.data)
kill = [f for f in bm.faces if not (f.calc_center_median().y < -0.18 and abs(f.calc_center_median().x) < 0.5 - 0.12 * (f.calc_center_median().z - 0.9) and 0.25 < f.calc_center_median().z < 1.5)]
bmesh.ops.delete(bm, geom=kill, context="FACES"); bm.to_mesh(apr.data); bm.free()
apr.data.materials.append(M["apron"]); sol = apr.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.035
smo = apr.modifiers.new("smo", "SMOOTH"); smo.factor = 1.0; smo.iterations = 12
smooth(apr, 1); parts_body.append(apr)
bpy.ops.mesh.primitive_torus_add(major_radius=0.36, minor_radius=0.035, location=(0, -0.08, 1.6), rotation=(math.radians(70), 0, 0))
strap = bpy.context.object; strap.data.materials.append(M["apron"]); smooth(strap, 1); parts_body.append(strap)
# pocket star
bpy.ops.curve.primitive_bezier_circle_add(radius=0.1)
star = bpy.context.object
sp = star.data.splines[0]; star.data.splines.remove(sp)
pts = []
for i in range(10):
    a = math.pi / 2 + i * math.pi / 5; rr = 0.11 if i % 2 == 0 else 0.048
    pts.append((rr * math.cos(a), rr * math.sin(a), 0))
pl = star.data.splines.new("POLY"); pl.points.add(len(pts) - 1)
for p, c in zip(pl.points, pts): p.co = (*c, 1)
pl.use_cyclic_u = True; star.data.dimensions = "2D"; star.data.extrude = 0.02; star.data.bevel_depth = 0.008; star.data.fill_mode = "BOTH"
star.location = (0, -0.84, 0.86); star.rotation_euler = (math.radians(80), 0, 0); star.data.materials.append(M["orange"])
parts_body.append(star)

for o in parts_body: parent(o, root)

# head and face, parented to a neck pivot so the head can turn
neck = bpy.data.objects.new("neck", None); sc.collection.objects.link(neck); neck.location = (0, -0.05, 1.45)
parent(neck, root)
HZ = 2.18
head = sphere("head", (0, -0.08, HZ), (1.08, 0.96, 0.98), M["skin"], r=0.8)
face = [head]
for s in (-1, 1):
    ear = sphere(f"ear{s}", (s * 0.93, 0.1, HZ - 0.02), (0.44, 0.1, 0.5), M["skin"], rot=(0, s * 0.28, s * -0.42))
    inner = sphere(f"inner{s}", (s * 0.92, 0.02, HZ - 0.03), (0.31, 0.05, 0.36), M["inner"], rot=(0, s * 0.28, s * -0.42))
    ear_piv = bpy.data.objects.new(f"earpiv{s}", None); sc.collection.objects.link(ear_piv); ear_piv.location = (s * 0.66, 0.05, HZ + 0.12)
    parent(ear, ear_piv); parent(inner, ear_piv); face.append(ear_piv)
    eye = sphere(f"eye{s}", (s * 0.29, -0.75, HZ + 0.1), (0.15, 0.08, 0.18), M["eye"])
    hi1 = sphere(f"hi{s}", (s * 0.29 - 0.05, -0.82, HZ + 0.17), (0.045, 0.02, 0.045), M["white"], sub=1)
    hi2 = sphere(f"hj{s}", (s * 0.29 + 0.05, -0.82, HZ + 0.02), (0.02, 0.01, 0.02), M["white"], sub=1)
    eye_piv = bpy.data.objects.new(f"eyepiv{s}", None); sc.collection.objects.link(eye_piv); eye_piv.location = (s * 0.29, -0.75, HZ + 0.1)
    for o in (eye, hi1, hi2): parent(o, eye_piv)
    face.append(eye_piv)
    face.append(sphere(f"cheek{s}", (s * 0.5, -0.66, HZ - 0.18), (0.13, 0.04, 0.09), M["blush"], rot=(0, 0, s * 0.45)))
    bpy.ops.mesh.primitive_cone_add(radius1=0.06, radius2=0.012, depth=0.16, location=(s * 0.2, -0.74, HZ - 0.38),
                                    rotation=(math.radians(-150), s * math.radians(25), 0))
    tusk = bpy.context.object; tusk.data.materials.append(M["tusk"]); smooth(tusk, 2); face.append(tusk)
# snout (fills the trunk root)
face.append(sphere("snout", (0, -0.7, HZ - 0.2), (0.27, 0.22, 0.27), M["skin"]))

# trunk: a bevelled bezier curve, thick at the root, keyed point by point
tc = bpy.data.curves.new("trunk", "CURVE"); tc.dimensions = "3D"; tc.bevel_depth = 1.0; tc.bevel_resolution = 6
tc.use_fill_caps = True; tc.resolution_u = 24
spl = tc.splines.new("BEZIER"); spl.bezier_points.add(3)
radii = (0.2, 0.16, 0.12, 0.105)
for bp_, r in zip(spl.bezier_points, radii):
    bp_.handle_left_type = bp_.handle_right_type = "AUTO"; bp_.radius = r
trunk = bpy.data.objects.new("trunk", tc); sc.collection.objects.link(trunk); tc.materials.append(M["skin"])
tip_cap = sphere("tipcap", (0, 0, 0), (0.1, 0.1, 0.1), M["skin_d"], sub=1)
face.append(trunk)
for o in face: parent(o, neck)

REST = [(0, -0.82, HZ - 0.18), (0, -1.04, HZ - 0.5), (0.02, -1.08, HZ - 0.82), (0.1, -1.2, HZ - 0.95)]
SNIFF = [(0, -0.82, HZ - 0.18), (0, -1.12, HZ - 0.42), (0, -1.36, HZ - 0.62), (0, -1.58, HZ - 0.58)]
WAVE = [(0, -0.82, HZ - 0.18), (0.12, -1.12, HZ - 0.48), (0.62, -1.08, HZ - 0.42), (0.82, -0.98, HZ + 0.12)]

# ---------- props: plum cake and star lantern ----------
cx, cy = 1.45, -0.75
cyl("plate", (cx, cy, 0.03), 0.48, 0.06, M["plate"])
cyl("cake", (cx, cy, 0.25), 0.33, 0.38, M["cake"])
cyl("icing", (cx, cy, 0.45), 0.345, 0.05, M["icing"])
for i in range(9):
    a = i / 9 * 2 * math.pi + 0.3
    sphere(f"drip{i}", (cx + 0.34 * math.cos(a), cy + 0.34 * math.sin(a), 0.38 + 0.03 * (i % 3)), (0.05, 0.05, 0.08 + 0.03 * (i % 2)), M["icing"], sub=1)
for i in range(14):
    a = i * 2.39; rr = 0.33
    sphere(f"raisin{i}", (cx + rr * math.cos(a), cy + rr * math.sin(a), 0.12 + (i % 5) * 0.045), (0.03, 0.03, 0.03), M["cherry"] if i % 4 == 0 else M["eye"], sub=0)
sphere("cherry", (cx, cy, 0.53), (0.07, 0.07, 0.07), M["cherry"])

lpiv = bpy.data.objects.new("lantern_pivot", None); sc.collection.objects.link(lpiv); lpiv.location = (-1.15, 1.2, 6.0)
lan = bpy.data.curves.new("lstar", "CURVE"); lan.dimensions = "2D"; lan.extrude = 0.12; lan.bevel_depth = 0.04; lan.fill_mode = "BOTH"
pl = lan.splines.new("POLY"); pl.points.add(9)
for i, p in enumerate(pl.points):
    a = math.pi / 2 + i * math.pi / 5; rr = 0.55 if i % 2 == 0 else 0.24
    p.co = (rr * math.cos(a), rr * math.sin(a), 0, 1)
pl.use_cyclic_u = True
lstar = bpy.data.objects.new("lantern", lan); sc.collection.objects.link(lstar); lan.materials.append(M["lantern"])
lstar.location = (-1.15, 1.2, 3.55); lstar.rotation_euler = (math.radians(90), 0, math.radians(12))
cyl("lstring", (-1.15, 1.2, 4.8), 0.012, 2.4, M["string"], sub=0)
st = bpy.context.object
bpy.ops.object.light_add(type="POINT", location=(-1.15, 1.7, 3.55)); ll = bpy.context.object
ll.data.energy, ll.data.color, ll.data.shadow_soft_size = 60, (1.0, 0.62, 0.3), 0.3
for o in (lstar, st, ll): parent(o, lpiv)
for i in range(3):
    cyl(f"tassel{i}", (-1.15 + (i - 1) * 0.12, 1.2, 2.85), 0.012, 0.55, M["lantern"], sub=0); parent(bpy.context.object, lpiv)

# ---------- lights, world, camera ----------
def area(name, loc, rot, size, energy, color):
    bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot); l = bpy.context.object
    l.data.size, l.data.energy, l.data.color = size, energy, color; return l
area("key", (-3.2, -4.5, 5.2), (math.radians(52), 0, math.radians(-35)), 4.5, 900, (1.0, 0.88, 0.76))
area("fill", (4.0, -3.5, 2.5), (math.radians(70), 0, math.radians(48)), 5, 260, (0.78, 0.86, 1.0))
area("rim", (1.5, 3.0, 5.0), (math.radians(-40), 0, math.radians(160)), 3, 500, (1.0, 0.9, 0.8))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = srgb("#F1D7BC"); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35

bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.lens, cam.data.sensor_fit = 50, "VERTICAL"; cam.data.sensor_height = 36
cam.data.dof.use_dof, cam.data.dof.aperture_fstop = True, 2.4
tgt = bpy.data.objects.new("tgt", None); sc.collection.objects.link(tgt); tgt.location = (0.25, -0.6, 1.55)
cam.data.dof.focus_object = tgt
c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

# ---------- animation, keyed on every frame ----------
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def win(f, a, b): return sm((f - a) / (b - a))
def lerp3(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

for f in range(1, N + 1):
    t = (f - 1) / FPS
    turn = win(f, 58, 92)
    # neck: look down-right at the cake, then turn to camera with a little head tilt
    neck.rotation_euler = (math.radians(12 * (1 - turn) + 2 * math.sin(t * 1.4)),
                           math.radians(7 * win(f, 88, 112) * (1 - 0.4 * win(f, 150, 190))),
                           math.radians(30 * (1 - turn)))
    neck.keyframe_insert("rotation_euler", frame=f)
    # body: breathing, and a small happy bounce when the wave starts
    hop = math.sin(math.pi * min(1, max(0, (f - 112) / 14))) if 112 <= f <= 126 else 0
    root.scale = (1 - 0.03 * hop, 1 - 0.03 * hop, 1 + 0.015 * math.sin(t * 2.6) + 0.05 * hop)
    root.keyframe_insert("scale", frame=f)
    # blinks
    for s in (-1, 1):
        ep = bpy.data.objects[f"eyepiv{s}"]
        bl = 1.0
        for a in (40, 100, 196):
            if a <= f <= a + 6: bl = min(bl, 1 - 0.9 * math.sin(math.pi * (f - a) / 6))
        ep.scale = (1, 1, bl); ep.keyframe_insert("scale", frame=f)
        # ears: gentle flap, bigger and faster while waving
        ap = bpy.data.objects[f"earpiv{s}"]
        wv = win(f, 112, 132)
        ap.rotation_euler = (0, 0, s * math.radians(4 * math.sin(t * 2.2) + wv * 9 * math.sin(t * 7.5)))
        ap.keyframe_insert("rotation_euler", frame=f)
    # trunk: sniffs the cake, rests, rises and waves
    sniff = win(f, 6, 26) * (1 - win(f, 50, 70))
    pose = [lerp3(REST[i], SNIFF[i], sniff * (0.85 + 0.15 * math.sin(t * 9))) for i in range(4)]
    up = win(f, 112, 134)
    wav = math.sin((f - 126) / FPS * 2 * math.pi * 1.2) if f > 126 else 0
    W = [WAVE[0], WAVE[1], (WAVE[2][0] + 0.04 * wav, WAVE[2][1], WAVE[2][2] + 0.03 * wav),
         (WAVE[3][0] + 0.12 * wav, WAVE[3][1], WAVE[3][2] - 0.12 * wav)]
    pose = [lerp3(pose[i], W[i], up) for i in range(4)]
    for bp_, co in zip(spl.bezier_points, pose):
        bp_.co = co; bp_.keyframe_insert("co", frame=f)
    tip_cap.location = pose[3]; tip_cap.keyframe_insert("location", frame=f)
    # lantern sway, camera push-in
    lpiv.rotation_euler = (math.radians(3 * math.sin(t * 1.3)), math.radians(5 * math.sin(t * 1.9 + 0.6)), 0)
    lpiv.keyframe_insert("rotation_euler", frame=f)
    cam.location = (0.35, -8.6 + 0.9 * sm(t / 10), 2.05 - 0.05 * sm(t / 10)); cam.keyframe_insert("location", frame=f)
parent(tip_cap, neck)

sc.render.image_settings.file_format = "PNG"
if MODE == "still":
    sc.frame_set(FRAME); sc.render.filepath = OUT
    bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = OUT
    sc.frame_step = int(argv[3]) if len(argv) > 3 else 1   # 2 = "on twos", the classic stop-motion rate
    sc.render.use_overwrite = False                         # resume: skip frames already rendered
    bpy.ops.render.render(animation=True)
