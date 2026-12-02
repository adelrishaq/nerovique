---
name: manim-video
description: Use for math/data animations (charts, funnels, equations, number grids) rendered with Manim Community for Nerovique reels or inserts.
---
# Manim (Community Edition, free, MIT)

Studio: `manim-studio/` (example `test_scene.py`, vertical 1080x1920 config at the top).
Install in a cloud container: `apt-get install -y libpango1.0-dev` then `python3 -m venv /tmp/mvenv && /tmp/mvenv/bin/pip install manim` (system pip fails on the `srt` wheel).
Render: `/tmp/mvenv/bin/manim -qh --format mp4 -o name.mp4 file.py SceneName` -> `media/videos/<file>/1920p30/`.
Brand: bg #0b1712, paper #f1ebdf, copper #c9733d, mint #8fe3b8, font Inter. Label fictional numbers "Fictional example". Use the clip inside HyperFrames/Remotion edits or alone.
