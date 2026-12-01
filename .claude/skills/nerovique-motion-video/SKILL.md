---
name: nerovique-motion-video
description: Use for ANY Nerovique video, reel, short or motion-graphics request. House standards on top of HyperFrames (brand, voice, safe zones, honesty, render and delivery steps).
---

# Nerovique motion video (house standard)

Engine: **HyperFrames** (HeyGen, Apache-2.0, free). Load `/hyperframes` first, then follow this file.
Reference build: `video-studio/` in this repo (reel v9 PRO remake, 47 s). Copy it as the starting point.

## Format
- 1080x1920, 30 fps, H.264 + AAC 48 kHz, final loudness -14 LUFS (`ffmpeg -af loudnorm=I=-14:TP=-1.5:LRA=11`).
- All words inside the shared safe band: y 288-1248, x 120-888 (x <= 780 below y 840). Run `npx hyperframes check --json`; fix every error.
- Frame 0 = the hook, already on screen (a surprising sourced number or a bold claim). Never a black frame, logo or slow fade.
- One idea per 1-3 s beat. Vary title entrances (blur-in, slam, rise, grey-to-ink, slot roll). Transitions must have a cause (whip, iris, colour flood, zoom through an object, object becomes the world). Arrivals ease-out long tail, exits 40-50% shorter.

## Brand
- Colours: ink #0b1712, green #123a2c / #1d5a43, paper #f1ebdf, copper #c9733d / #f1c89a; accents red #d9432f, mint #8fe3b8, amber #ffc94a.
- Type: Anton (display, `assets/fonts/anton.woff2`), Inter (UI), JetBrains Mono (labels), EB Garamond italic (questions), Caveat (handwriting).
- Book cover: dark drop shadow on green. NEVER a white border, white background or white "sticker" edge around the cover.

## Voice and sound
- Narrator: ElevenLabs "James" voice_id c1rY2UegY9FCAFayo2PO, model eleven_v4, natural continuous delivery. Generating spends Adel's credits: reuse existing takes when possible; new VO needs his OK.
- No music by default (Adel adds trending sound in-app). Subtle synthesized SFX on visible actions (whoosh, thump, tick, pop), mixed under the VO.
- The container cannot download from elevenlabsusercontent.com or huggingface.co: fetch VO on Adel's PC, then stage it in.

## Honesty
- Worked numbers from the book are labelled "Fictional example from the book · Ch. NN". Studies get "One retailer studied · not a rule" + the source. No fake testimonials, sales numbers, guaranteed lift or fake urgency.

## Work loop
1. Script/beats -> 2. build HTML -> 3. `check --json` -> 4. `snapshot --at ...` and LOOK at the contact sheet -> 5. fix -> 6. `render -o renders/x.mp4` (~3-4 min for 47 s) -> 7. loudnorm -> 8. verify with ffprobe + sampled frames.
- Deliver: copy to `/mnt/project-files/nerovique/marketing/reels/` and to Adel's PC `Desktop\Digital Proudct\Nerovique-Marketing\Videos\`. Never publish without Adel: TikTok/IG he posts from his phone.
- Skip HyperFrames telemetry/usage events and HeyGen paid features (`/reverse-any-video`, `/style-sampling`, cloud render are Pro/paid). Budget is zero.
