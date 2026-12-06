import bpy, math
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete()
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 50
sc.frame_start, sc.frame_end = 1, 36
def mat(n, rgb, metal=0.0, rough=0.4):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough; return m
bpy.ops.mesh.primitive_cylinder_add(radius=1.6, depth=0.25, vertices=96, location=(0, 0, 1.2), rotation=(math.pi/2, 0, 0))
coin = bpy.context.object; coin.data.materials.append(mat("gold", (0.95, 0.7, 0.25), 1.0, 0.25))
coin.rotation_euler.z = 0; coin.keyframe_insert("rotation_euler", frame=1)
coin.rotation_euler.z = 4 * math.pi; coin.keyframe_insert("rotation_euler", frame=36)
coin.location.z = 1.2; coin.keyframe_insert("location", frame=1); coin.location.z = 3.2; coin.keyframe_insert("location", frame=18); coin.location.z = 1.2; coin.keyframe_insert("location", frame=36)
bpy.ops.object.text_add(location=(0, 0, -1.4)); tx = bpy.context.object; tx.data.body = "RUPEE TALES"; tx.data.align_x = "CENTER"
tx.data.extrude = 0.08; tx.data.size = 0.75; tx.rotation_euler = (math.pi/2, 0, 0); tx.data.materials.append(mat("ink", (0.12, 0.14, 0.2)))
bpy.ops.object.light_add(type="AREA", location=(3, -5, 6)); l = bpy.context.object; l.data.energy = 1500; l.data.size = 5; l.rotation_euler = (0.9, 0, 0.5)
bpy.ops.object.camera_add(location=(0, -11, 0.8), rotation=(math.pi/2, 0, 0)); sc.camera = bpy.context.object
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.95, 0.92, 0.86, 1)
sc.view_settings.view_transform = "Standard"
sc.render.filepath = "/tmp/claude-0/-home-user-video-lib/4c442814-cb1e-5263-8f10-3bbb07e5d40c/scratchpad/out/bmcp/f_####"; sc.render.image_settings.file_format = "PNG"
bpy.ops.render.render(animation=True)
result = {"frames": sc.frame_end, "out": sc.render.filepath}
