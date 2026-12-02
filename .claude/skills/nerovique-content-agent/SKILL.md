---
name: nerovique-content-agent
description: Use when asked to run the Nerovique content agent, make "today's reel", or run any step of the daily content loop (research, hooks, topic, script, fact check, style, video, frame check, cover/caption, approval, posting, replies, analytics, lessons).
---

# Nerovique content agent (daily reel loop)

One reel per day for Nerovique (e-commerce conversion playbook, $59.90). Every step reads and writes the files in `content/` so the loop gets smarter over time. Reply to Adel in Levantine Arabic; video content is English.

Read first: `.agents/product-marketing.md` (product, audience, honesty rules), `content/content-map.md`, `content/hook-bank.md`, `content/lessons.md`, `content/post-log.md`.

## The agents (run in order; each one writes its output before the next starts)

1. **Research agent.** Look at the last ~30 reels of 5-10 accounts in the niche (e-commerce / Shopify / CRO / AI-for-stores; list in `content/watchlist.md`). Use public pages only, through the approved browser (Adel's Edge via the Claude extension, never Chrome) or web search. Find outliers: reels with about 10x the account's usual views. Log them in `content/research/YYYY-MM-DD.md` (account, link, views vs usual, first line/visual).
2. **Hook agent.** For each outlier, write down exactly how the first 1-3 s work (words + visual). Add the strongest to `content/hook-bank.md` with the source link and the pattern name (number, contrarian, question, before/after, "stop doing X"...).
3. **Strategy agent.** Pick today's topic from `content/content-map.md`: a buyer question/chapter we haven't covered, matched to a winning hook pattern. Prefer what `lessons.md` says works for us.
4. **Script agent.** 25-45 s script, one idea per 1-3 s beat, hook on frame 0, CTA "link in bio" (or comment keyword once DM automation exists). Use only facts from the book (`/mnt/project-files/nerovique/book-v2/render-source/book/index.html`).
5. **Fact-check agent.** Every number/claim must trace to the book or a named study. Fictional book examples get "Fictional example from the book · Ch. NN"; studies get "One retailer studied · not a rule" + source. No guaranteed lift, fake urgency, fake testimonials, invented sales. Anything unbacked goes back to step 4.
6. **Style agent.** Pick one engine: `world-studio/` (2D character in a 3D world), `reel10-studio/` / `explainer-studio/` (HyperFrames explainer), `remotion-studio/` (React), `manim-studio/` (math/charts), `blender-studio/` (Cycles 3D stills/hero shots). Rotate styles; log which one in `post-log.md`.
7. **Video agent.** Voiceover: ElevenLabs "James" (see `nerovique-motion-video` skill). New VO spends Adel's credits: reuse an existing take when possible, otherwise state the credit estimate in the approval card. Build, render, captions timed to the words, -14 LUFS, 1080x1920 30 fps.
8. **Frame-check agent.** Render a contact sheet (1 frame/s) and LOOK at it: text in the safe band, nothing cut off, no overlaps, no broken shapes, book cover never with a white edge. Fix and re-render.
9. **Cover + caption agent.** Pick the best frame as cover. Write the caption: hook line, 2-3 lines of value, "link in bio", max 5 hashtags for IG/TikTok. Save to `/mnt/project-files/nerovique/marketing/posts/YYYY-MM-DD-<slug>-captions.md`.
10. **Approval.** Post the video + caption to Adel in the thread and wait for his yes. Never publish without it.
11. **Posting.** At the time Adel picks (default 19:00 Jerusalem): YouTube + X through his Edge (warm-up ≥15 min per platform first); Instagram + TikTok Adel posts from his phone (AI label on, ≤5 hashtags). Log links in `content/post-log.md`.
12. **Reply agent.** When asked: read new comments through the browser, draft replies in our voice, show them to Adel before sending. (Automatic DM-on-keyword needs a tool like ManyChat; not set up.)
13. **Analytics agent.** 3 days after posting: read views, shares, saves, follows per platform; write them in `post-log.md` with the ratio vs our usual.
14. **Lesson agent.** Hit (≥3x usual): plan 3 new hooks on the same topic. Flop (≤0.5x): write ONE lesson in `content/lessons.md` (e.g. "question hooks beat list hooks for us") and update `content-map.md`. Then the loop starts again.

## Rules
- Budget $0: no paid tools; ElevenLabs credits only with Adel's OK.
- Browser: only Adel's Edge (Claude extension). Never Chrome.
- Files a person must drag/upload: open Explorer with the file selected first.
