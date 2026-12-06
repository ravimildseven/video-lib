# Headless Blender test: a keyframed bouncing ball with squash & stretch, a tumbling cube, an orbiting camera.
# blender -b -P blender_test.py -- <out_prefix> <engine: CYCLES|BLENDER_EEVEE> <frames>
import sys, math, bpy

out, engine, frames = sys.argv[sys.argv.index("--") + 1:][:3]
frames = int(frames)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = engine
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 50
sc.frame_start, sc.frame_end, sc.render.fps = 1, frames, 24
if engine == "CYCLES":
    sc.cycles.device = "CPU"; sc.cycles.samples = 16; sc.cycles.use_denoising = False; sc.cycles.samples = 32
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = out + "_####"

def mat(name, rgb, rough=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    return m

bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(mat("floor", (0.95, 0.9, 0.8), 0.9))
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0, 1), segments=48, ring_count=24); ball = bpy.context.object
bpy.ops.object.shade_smooth(); ball.data.materials.append(mat("ball", (0.85, 0.33, 0.17), 0.3))
bpy.ops.mesh.primitive_cube_add(size=1.4, location=(3, 2, 0.7)); cube = bpy.context.object; cube.data.materials.append(mat("cube", (0.12, 0.3, 0.55)))

# bounce: 3 bounces, decaying height, squash on contact
period = frames // 3
for k in range(3):
    f0 = 1 + k * period; h = 6 * (0.6 ** k)
    for f, z, s in [(f0, 1, (1.25, 1.25, 0.7)), (f0 + period // 2, 1 + h, (0.9, 0.9, 1.15)), (f0 + period, 1, (1.25, 1.25, 0.7))]:
        ball.location.z = z; ball.scale = s
        ball.keyframe_insert("location", index=2, frame=f); ball.keyframe_insert("scale", frame=f)
for fc in ball.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = "QUAD"; kp.easing = "EASE_IN_OUT"
cube.rotation_euler = (0, 0, 0); cube.keyframe_insert("rotation_euler", frame=1)
cube.rotation_euler = (math.pi / 2, 0, math.pi); cube.keyframe_insert("rotation_euler", frame=frames)

bpy.ops.object.light_add(type="SUN", location=(4, -4, 10)); sun = bpy.context.object; sun.data.energy = 4; sun.rotation_euler = (0.6, 0.3, 0.8)
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
bpy.ops.object.empty_add(location=(1, 0.5, 2)); target = bpy.context.object
c = cam.constraints.new("TRACK_TO"); c.target = target; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
for f in (1, frames):
    a = math.radians(-70 + 40 * (f - 1) / max(1, frames - 1))
    cam.location = (14 * math.cos(a), 14 * math.sin(a), 6); cam.keyframe_insert("location", frame=f)
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.9, 0.86, 0.8, 1)
bpy.ops.render.render(animation=True)
