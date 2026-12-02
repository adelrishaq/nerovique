# World-style reel studio (2D character in a 3D world)

Original Nerovique style inspired by "2D character inside a 3D world" reels. three.js scene + a code-drawn 2D character (canvas texture) + HTML overlays, rendered frame by frame with Playwright.

- `index.html` exposes `window.renderAt(t)` (deterministic, seconds).
- `node render.cjs frames 30 0 30.6` renders JPEG frames (~5 min for 30 s in the cloud container).
- `python3 sfx.py` writes `assets/sfx.wav`; VO = existing James take (reel v10, 0 credits) trimmed into `assets/vo.wav`.
- Encode: see the ffmpeg line in the thread notes (amix VO+SFX, loudnorm -14 LUFS, H.264 1080x1920 30 fps).
- Setup: `npm i` (three@0.170.0).
