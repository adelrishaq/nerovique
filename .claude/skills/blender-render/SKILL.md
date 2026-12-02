---
name: blender-render
description: Use for real 3D scenes (Cycles) for Nerovique reels, either headless Blender in the cloud container (bpy scripts) or Blender MCP on Adel's PC.
---
# Blender

- Cloud: `apt-get install -y --no-install-recommends blender` (4.0). Run `blender -b -P script.py`. Use CYCLES; this build has NO OpenImageDenoise, so set `use_denoising=False` and raise samples. Speed: ~11 s per 540x960 frame at 64 samples (4 CPU). Full 1080x1920 animation is slow (hours): render stills/hero shots or short loops, or animate stills in HyperFrames.
- Example: `blender-studio/test_scene.py` (Nishita sunset sky, bevelled objects, AgX).
- PC (Blender MCP, ahujasid/blender-mcp): Blender + uv installed, addon enabled, Claude desktop config has `"blender": {"command":"uvx","args":["blender-mcp"]}`. To use: open Blender, press N, tab "BlenderMCP", "Connect to Claude", then chat in the Claude desktop app.
