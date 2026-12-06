# Blender, headless

Tested with Blender 4.0.2 (Ubuntu package) on a 4-CPU Linux container with no GPU.

```bash
# keyframed bounce (squash & stretch), tumbling cube, orbiting camera
blender -b -P example_bounce.py -- out/cy CYCLES 48          # ~3.3 s/frame at 540x960, 32 samples, CPU
blender -b -P example_bounce.py -- out/ee BLENDER_EEVEE 4    # EEVEE works headless on Linux too
```

- Ubuntu's Blender is built without OpenImageDenoiser: set `scene.cycles.use_denoising = False` or Cycles errors.
- The default "Filmic"/"AgX" view transform washes out flat brand colours: use
  `scene.view_settings.view_transform = "Standard"` for graphic looks.
- Devanagari in Blender text objects was not tested. Blender 4.0 is not known to shape complex scripts, so
  check it before relying on it, or bring Hindi text in as an image.

## MCP for Blender (ahujasid/mcp-for-blender), without the GUI

The add-on refuses to start under `blender -b`, so run Blender with a virtual display:

```bash
DISABLE_TELEMETRY=true BLENDERMCP_NO_UPDATE_CHECK=1 \
  xvfb-run -a blender -P mcp_boot.py -- /path/to/mcp-for-blender/addon.py &
python3 mcp_client.py example_coin_code.py    # ping, get_scene_info, execute_code (renders 36 EEVEE frames)
```

`mcp_client.py` speaks the add-on's own socket protocol (TCP 9876, one JSON command per request), the same
thing the MCP server sends. The add-on needs `requests` inside Blender's Python (`apt install python3-requests`
for the Ubuntu build). See VETTING-7.md for the licence and telemetry details before installing the MCP server.
