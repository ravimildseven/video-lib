# Load the MCP for Blender add-on from a file and start its socket server (run inside Blender with a display).
import bpy, importlib.util, sys
path = sys.argv[sys.argv.index("--") + 1]
spec = importlib.util.spec_from_file_location("blendermcp_addon", path)
mod = importlib.util.module_from_spec(spec); sys.modules["blendermcp_addon"] = mod; spec.loader.exec_module(mod)
mod.register()
def go():
    bpy.ops.blendermcp.start_server(); print("BOOT: server running =", bpy.context.scene.blendermcp_server_running, flush=True)
bpy.app.timers.register(go, first_interval=1.0)
