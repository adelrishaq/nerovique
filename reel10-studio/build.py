#!/usr/bin/env python3
"""Reel v10 'Rewrite a page from facts' (book Ch. 10) in the Nerovique explainer style,
with our own mascot 'Vee' (a code-drawn price tag). Word timings: ElevenLabs Scribe on the
James VO; audio sped 1.08x. Generates index.html + timing.json."""
import json, random

SPEED = 1.08
W = json.load(open("words.json"))
T = lambda i: round(W[i][1] / SPEED, 3)
END = round(W[-1][2] / SPEED + 0.55, 2)

DISP = {44: "16-inch", 59: "33", 67: "35.", 69: "820", 70: "", 71: "", 72: "", 80: "16-inch",
        84: "34.", 100: "25", 106: "20%", 107: "", 127: "12", 129: "12"}
PH = [(0,0,0),(1,1,1),(2,2,2),(3,11,6),(12,13,13),(14,20,16),(21,27,24),(28,31,28),(32,35,34),
      (36,41,38),(42,46,44),(47,51,49),(52,56,52),(57,64,59),(65,67,67),(68,73,69),(74,77,76),
      (78,81,80),(82,84,84),(85,87,86),(88,91,88),(92,95,95),(96,101,100),(102,110,106),(111,115,114),(116,120,119),
      (121,126,125),(127,128,127),(129,130,129),(131,137,135)]

# scenes: 0 adjectives | 1 fix 10 | 2 the page (before -> after -> stock card) | 3 scanning | 4 buy button | 5 end
SC = [0, T(12)-0.1, T(21)-0.1, T(92)-0.1, T(111)-0.1, T(127)-0.1, END]
SC = [round(x, 3) for x in SC]

out, js = [], []
def raw(s): js.append("      " + s)
def J(d): return json.dumps(d)
def fromTo(sel, a, b, t): raw(f'tl.fromTo("{sel}", {J(a)}, {J(b)}, {round(t,3)});')
def to(sel, b, t): raw(f'tl.to("{sel}", {J(b)}, {round(t,3)});')
def set_(sel, b, t): raw(f'tl.set("{sel}", {J(b)}, {round(t,3)});')

# ---------------- background ----------------
rnd = random.Random(10)
stars = []
for i in range(150):
    x, y = rnd.uniform(0, 1080), rnd.uniform(0, 2100)
    r = rnd.choice([1.5, 2, 2, 2.5, 3, 4]); o = rnd.uniform(0.15, 0.6)
    stars.append(f'<i style="left:{x:.0f}px;top:{y:.0f}px;width:{r}px;height:{r}px;opacity:{o:.2f}"></i>')

# ---------------- captions ----------------
cap_html, keys = [], []
HANDLES = '<i class="sh"></i>'
for n, (a, b, k) in enumerate(PH):
    start = round(max(0, T(a) - 0.06), 3)
    stop = round(T(PH[n + 1][0]) - 0.06, 3) if n + 1 < len(PH) else END
    spans = []
    for i in range(a, b + 1):
        txt = DISP.get(i, W[i][0]).replace('"', '&quot;')
        if txt == "":
            continue
        if i == k:
            spans.append(f'<span class="cw key" id="w{i}">{txt}<b class="sel">{HANDLES}</b></span>')
            keys.append(T(i))
        else:
            spans.append(f'<span class="cw" id="w{i}">{txt}</span>')
        fromTo(f"#w{i}", {"opacity": 0, "filter": "blur(6px)"}, {"opacity": 1, "filter": "blur(0px)", "duration": 0.14, "ease": "power2.out"}, max(start, T(i) - 0.03))
        if i == k:
            fromTo(f"#w{i} .sel", {"opacity": 0, "scale": 0.85}, {"opacity": 1, "scale": 1, "duration": 0.22, "ease": "back.out(2)"}, T(i) + 0.02)
            fromTo(f"#w{i} .sh", {"xPercent": -120}, {"xPercent": 320, "duration": 0.6, "ease": "power2.inOut"}, T(i) + 0.08)
    cap_html.append(f'<div class="cap clip" id="p{n}" data-start="{start}" data-duration="{round(stop-start,3)}" data-track-index="5">{" ".join(spans)}</div>')

# ---------------- scene helper ----------------
def scene(n, inner):
    s, e = SC[n], SC[n + 1]
    out.append(f'<div id="s{n}" class="scene clip" data-start="{s}" data-duration="{round(e-s,3)}" data-track-index="1"><div class="cam" id="c{n}">{inner}</div></div>')
    if n == 0:
        fromTo(f"#c{n}", {"scale": 1.05}, {"scale": 1, "duration": 0.45, "ease": "expo.out"}, s)
    else:
        fromTo(f"#c{n}", {"scale": 1.07, "opacity": 0, "filter": "blur(10px)"}, {"scale": 1, "opacity": 1, "filter": "blur(0px)", "duration": 0.45, "ease": "expo.out"}, s)
    to(f"#c{n}", {"scale": 1.04, "duration": round(e - s - 0.7, 3), "ease": "none"}, s + 0.45)
    if n < len(SC) - 2:
        to(f"#c{n}", {"scale": 1.14, "opacity": 0, "filter": "blur(12px)", "duration": 0.24, "ease": "power3.in"}, e - 0.24)

def label(id_, x, y, text, side="r", length=40, color="#e9e4d8"):
    if side == "r":
        return (f'<div class="lab" id="{id_}" style="left:{x}px;top:{y-16}px">'
                f'<i class="dot"></i><i class="ln" style="width:{length}px"></i><span style="color:{color}">{text}</span></div>')
    return (f'<div class="lab l" id="{id_}" style="right:{1080-x}px;top:{y-16}px">'
            f'<span style="color:{color}">{text}</span><i class="ln" style="width:{length}px"></i><i class="dot"></i></div>')

def show_label(id_, t):
    fromTo(f"#{id_} .ln", {"scaleX": 0}, {"scaleX": 1, "duration": 0.3, "ease": "power3.out"}, t)
    fromTo(f"#{id_} span", {"opacity": 0, "filter": "blur(6px)"}, {"opacity": 1, "filter": "blur(0px)", "duration": 0.2}, t + 0.15)
    fromTo(f"#{id_} .dot", {"scale": 0}, {"scale": 1, "duration": 0.25, "ease": "back.out(2)"}, t)

def pop(sel, t, ease="back.out(1.8)", d=0.4, s0=0.5):
    fromTo(sel, {"opacity": 0, "scale": s0}, {"opacity": 1, "scale": 1, "duration": d, "ease": ease}, t)

BACKPACK = '''<svg class="abs" id="{id}" style="left:{x}px;top:{y}px" width="{w}" height="{h}" viewBox="0 0 300 340">
 <defs><linearGradient id="{id}g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2f6b56"/><stop offset="1" stop-color="#173d31"/></linearGradient>
 <linearGradient id="{id}p" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b7d66"/><stop offset="1" stop-color="#22503f"/></linearGradient></defs>
 <path d="M118 52 Q118 14 150 14 Q182 14 182 52" fill="none" stroke="#0f2a21" stroke-width="14" stroke-linecap="round"/>
 <path d="M58 92 Q58 50 110 46 L190 46 Q242 50 242 92 L250 296 Q250 326 220 326 L80 326 Q50 326 50 296 Z" fill="url(#{id}g)"/>
 <path d="M70 70 Q150 40 230 70" fill="none" stroke="#c9733d" stroke-width="5" stroke-linecap="round"/>
 <rect x="84" y="186" width="132" height="110" rx="22" fill="url(#{id}p)"/>
 <path d="M96 204 L204 204" stroke="#c9733d" stroke-width="5" stroke-linecap="round"/>
 <rect x="196" y="196" width="10" height="26" rx="4" fill="#f1c89a"/>
 <rect x="226" y="62" width="9" height="24" rx="4" fill="#f1c89a"/>
 <path d="M64 120 Q150 104 236 120" fill="none" stroke="rgba(241,235,223,.12)" stroke-width="3"/>
</svg>'''

LAPTOP = '''<svg class="abs" id="{id}" style="left:{x}px;top:{y}px" width="{w}" height="{h}" viewBox="0 0 220 150">
 <rect x="22" y="6" width="176" height="114" rx="10" fill="#26302c" stroke="#9fb1a8" stroke-width="3"/>
 <rect x="32" y="16" width="156" height="94" rx="4" fill="#0c1f18"/>
 <path d="M40 98 L80 60 L110 84 L140 50 L180 98 Z" fill="#1d5a43" opacity=".8"/>
 <path d="M4 124 L216 124 L206 142 Q204 146 198 146 L22 146 Q16 146 14 142 Z" fill="#3a4741"/>
</svg>'''

# ---------------- mascot "Vee" ----------------
VEE = '''<div id="vee" class="abs" style="left:110px;top:1262px;width:230px;height:290px">
<svg id="veesvg" width="230" height="290" viewBox="0 -20 240 310" style="overflow:visible">
 <defs><linearGradient id="vb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ec9a5e"/><stop offset="1" stop-color="#b65e2a"/></linearGradient></defs>
 <ellipse cx="120" cy="284" rx="78" ry="10" fill="rgba(0,0,0,.45)"/>
 <g id="veeIn">
  <path d="M120 42 C 100 -4, 60 -14, 30 6" fill="none" stroke="#f1ebdf" stroke-width="3" stroke-linecap="round" opacity=".85"/>
  <g id="armL"><path d="M54 176 Q30 196 26 224" fill="none" stroke="#8f4a1f" stroke-width="12" stroke-linecap="round"/><circle cx="26" cy="228" r="11" fill="#ec9a5e"/></g>
  <g id="armR"><path d="M186 176 Q210 196 214 224" fill="none" stroke="#8f4a1f" stroke-width="12" stroke-linecap="round"/><circle cx="214" cy="228" r="11" fill="#ec9a5e"/></g>
  <ellipse cx="92" cy="276" rx="20" ry="9" fill="#5e2f12"/><ellipse cx="148" cy="276" rx="20" ry="9" fill="#5e2f12"/>
  <path d="M50 74 Q50 62 60 55 L110 18 Q120 10 130 18 L180 55 Q190 62 190 74 L190 248 Q190 270 168 270 L72 270 Q50 270 50 248 Z" fill="url(#vb)" stroke="#f3c08e" stroke-width="3"/>
  <circle cx="120" cy="44" r="10" fill="#07120d" stroke="#f1ebdf" stroke-width="3"/>
  <ellipse cx="84" cy="176" rx="13" ry="8" fill="#ff8f8f" opacity=".35"/><ellipse cx="156" cy="176" rx="13" ry="8" fill="#ff8f8f" opacity=".35"/>
  <ellipse cx="96" cy="134" rx="17" ry="21" fill="#fbf6ec"/><ellipse cx="144" cy="134" rx="17" ry="21" fill="#fbf6ec"/>
  <g id="pupils"><circle cx="97" cy="137" r="8.5" fill="#161616"/><circle cx="145" cy="137" r="8.5" fill="#161616"/>
   <circle cx="100" cy="133" r="3" fill="#fff"/><circle cx="148" cy="133" r="3" fill="#fff"/></g>
  <g id="lids"><ellipse id="lidL" cx="96" cy="134" rx="18" ry="22" fill="#d57d44"/><ellipse id="lidR" cx="144" cy="134" rx="18" ry="22" fill="#d57d44"/></g>
  <path id="browL" d="M80 104 L110 102" stroke="#4a230b" stroke-width="6" stroke-linecap="round"/>
  <path id="browR" d="M130 102 L160 104" stroke="#4a230b" stroke-width="6" stroke-linecap="round"/>
  <path id="mSmile" d="M100 188 Q120 206 140 188" fill="none" stroke="#3a1606" stroke-width="6" stroke-linecap="round"/>
  <path id="mGrin" d="M96 184 Q120 222 144 184 Z" fill="#3a1606" stroke="#3a1606" stroke-width="4" stroke-linejoin="round"/>
  <ellipse id="mO" cx="120" cy="194" rx="11" ry="13" fill="#3a1606"/>
  <path id="mFlat" d="M104 194 L136 194" stroke="#3a1606" stroke-width="6" stroke-linecap="round"/>
  <path id="mFrown" d="M100 200 Q120 184 140 200" fill="none" stroke="#3a1606" stroke-width="6" stroke-linecap="round"/>
  <circle cx="120" cy="240" r="7" fill="#f3c08e" opacity=".8"/>
 </g>
 <g id="vq"><path d="M200 6 Q200 -16 222 -16 Q244 -16 244 4 Q244 20 224 28 L224 42" fill="none" stroke="#ffc94a" stroke-width="10" stroke-linecap="round"/><circle cx="224" cy="60" r="7" fill="#ffc94a"/></g>
 <path id="vsweat" d="M198 92 Q206 106 198 114 Q190 106 198 92 Z" fill="#8fd3ff"/>
 <g id="vstar" fill="#ffc94a"><path d="M214 20 L220 34 L234 36 L223 45 L226 59 L214 51 L202 59 L205 45 L194 36 L208 34 Z"/></g>
 <g id="vcheck"><circle cx="216" cy="40" r="22" fill="#8fe3b8"/><path d="M205 40 L213 48 L228 31" fill="none" stroke="#0b1712" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></g>
</svg></div>'''

MOUTHS = ["mSmile", "mGrin", "mO", "mFlat", "mFrown"]
def mouth(t, name):
    for m in MOUTHS:
        set_(f"#{m}", {"opacity": 1 if m == name else 0}, t)
def look(t, x, y, d=0.25):
    to("#pupils", {"x": x, "y": y, "duration": d, "ease": "power2.out"}, t)
def brows(t, kind, d=0.2):
    r = {"neutral": (0, 0, 0), "up": (-8, 8, -8), "worried": (14, -14, -4), "angry": (-14, 14, 4), "bored": (0, 0, 7)}[kind]
    to("#browL", {"rotation": r[0], "y": r[2], "svgOrigin": "95 103", "duration": d}, t)
    to("#browR", {"rotation": r[1], "y": r[2], "svgOrigin": "145 103", "duration": d}, t)
def lids(t, v, d=0.2):  # 0 open .. 1 closed (half-lidded = .45)
    to("#lidL,#lidR", {"scaleY": v, "duration": d, "ease": "power2.out"}, t)
def blink(t, base=0):
    to("#lidL,#lidR", {"scaleY": 1, "duration": 0.07, "ease": "power1.in"}, t)
    to("#lidL,#lidR", {"scaleY": base, "duration": 0.1, "ease": "power1.out"}, t + 0.09)
def hop(t, h=26):
    to("#veeIn", {"y": -h, "duration": 0.18, "ease": "power2.out"}, t)
    to("#veeIn", {"y": 0, "duration": 0.32, "ease": "bounce.out"}, t + 0.18)
def arm(t, side, rot, d=0.3, ease="back.out(1.6)"):
    o = "54 176" if side == "L" else "186 176"
    to(f"#arm{side}", {"rotation": rot, "svgOrigin": o, "duration": d, "ease": ease}, t)
def wave(t, n=3):
    arm(t, "R", -150, 0.25)
    for k in range(n):
        to("#armR", {"rotation": -120, "svgOrigin": "186 176", "duration": 0.16, "ease": "sine.inOut"}, t + 0.25 + k * 0.32)
        to("#armR", {"rotation": -155, "svgOrigin": "186 176", "duration": 0.16, "ease": "sine.inOut"}, t + 0.41 + k * 0.32)
    arm(t + 0.3 + n * 0.32, "R", 0, 0.3, "power2.inOut")
def prop(sel, t_on, t_off):
    pop(sel, t_on, "back.out(2.2)", 0.35, 0.2)
    to(sel, {"opacity": 0, "scale": 0.6, "duration": 0.2}, t_off)
def tilt(t, r, d=0.3):
    to("#veeIn", {"rotation": r, "svgOrigin": "120 270", "duration": d, "ease": "power2.out"}, t)

# ---------------- S0 adjectives ----------------
adj = [("PREMIUM", 250, 640, -5), ("STYLISH", 380, 800, 4), ("VERSATILE", 300, 960, -3)]
s0 = '<div class="glowpad" style="left:240px;top:1060px;width:600px;height:160px"></div>'
for k, (w_, x, y, r) in enumerate(adj):
    s0 += (f'<div class="adj disp" id="adj{k}" style="left:{x}px;top:{y}px;transform:rotate({r}deg)">'
           f'<span>{w_}</span><i class="xline"></i></div>')
s0 += label("l0a", 760, 1140, "CHECKABLE? <em style=\"color:#ff8a76\">NO</em>", "l", 30)
scene(0, s0)
for k in range(3):
    pop(f"#adj{k} span", T(k) - 0.05, "back.out(2)", 0.4, 0.6)
for k in range(3):
    fromTo(f"#adj{k} .xline", {"scaleX": 0}, {"scaleX": 1, "duration": 0.2, "ease": "power3.out"}, T(5) + k * 0.12)
    to(f"#adj{k} span", {"opacity": 0.35, "duration": 0.3}, T(5) + k * 0.12)
show_label("l0a", T(6))

# ---------------- S1 fix 10 ----------------
s1 = '''<div class="chip3d" id="chip"><div class="chipin"><span class="mono" style="font-size:30px;color:#f1c89a;letter-spacing:.4em">FIX</span>
<span class="disp" style="font-size:300px;line-height:.9;color:#c9733d">10</span>
<span class="mono" style="font-size:24px;color:#9fb1a8">PRODUCT PAGE COPY</span></div></div>'''
scene(1, s1)
fromTo("#chip", {"rotationY": -35, "rotationX": 18, "y": 80}, {"rotationY": 12, "rotationX": 6, "y": 0, "duration": 1.0, "ease": "expo.out"}, SC[1])
to("#chip", {"rotationY": -6, "duration": round(SC[2] - SC[1] - 1.0, 2), "ease": "sine.inOut"}, SC[1] + 1.0)

# ---------------- S2 the page (before -> after -> stock card) ----------------
s2 = f'''
<div class="glowpad" style="left:260px;top:1120px;width:560px;height:120px"></div>
<div class="card" id="card">
  <div class="cimg">{BACKPACK.format(id="bp", x=120, y=10, w=170, h=193)}
    <div class="dim" id="dim"><i></i><b>35 cm</b></div>
    <div class="wtag mono" id="wtag">820 g</div>
  </div>
  <div class="ctitle disp">Rail Bag <small class="mono">FICTIONAL</small></div>
  <div class="ccopy" id="before">Premium everyday backpack crafted for modern life. Stylish, durable and versatile.</div>
  <div class="ccopy after" id="after">
    <div class="chead" id="chead">Commuter backpack for laptops up to 33&nbsp;cm wide in their case.</div>
    <div class="cb" id="cb1"><em>•</em> Sleeve opening 35&nbsp;cm <i class="ok">✓</i></div>
    <div class="cb" id="cb2"><em>•</em> 820&nbsp;g empty <i class="ok">✓</i></div>
    <div class="cb" id="cb3"><em>•</em> Not for 16″ laptops wider than 34&nbsp;cm in a case <i class="ok">✓</i></div>
  </div>
  <div class="selbox red" id="selB">{HANDLES}</div>
  <div class="selbox" id="selH">{HANDLES}</div>
  <div class="selbox mint" id="sel3">{HANDLES}</div>
</div>
<div class="sticker" id="noans" style="left:520px;top:960px">NO ANSWER</div>
{LAPTOP.format(id="lap", x=620, y=640, w=170, h=116)}
<div class="lab" id="lapq" style="left:640px;top:588px"><span style="color:#ffc94a">16″ ?</span></div>
<div class="tagline mono" id="stock">MATCHES THE STOCK CARD</div>
<div class="note">Fictional example from the book · Ch. 10</div>
'''
scene(2, s2)
fromTo("#card", {"y": 120, "rotationX": 18}, {"y": 0, "rotationX": 0, "duration": 0.9, "ease": "expo.out"}, SC[2])
fromTo("#bp", {"y": 30, "opacity": 0}, {"y": 0, "opacity": 1, "duration": 0.6, "ease": "back.out(1.6)"}, T(24))
fromTo("#before", {"opacity": 0}, {"opacity": 1, "duration": 0.4}, T(28))
set_("#after", {"opacity": 0}, SC[2])
for s in ["#selB", "#selH", "#sel3", "#noans", "#lap", "#lapq", "#dim", "#wtag", "#stock"]:
    set_(s, {"opacity": 0}, SC[2])
# question: laptop flies in
fromTo("#lap", {"opacity": 0, "x": 260, "rotation": 12}, {"opacity": 1, "x": 0, "rotation": -6, "duration": 0.7, "ease": "expo.out"}, T(42))
fromTo("#lapq", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0, "duration": 0.3}, T(44))
to("#lap", {"y": -10, "rotation": 4, "duration": 1.0, "ease": "sine.inOut", "yoyo": True, "repeat": 1}, T(45))
# never answers
fromTo("#selB .sh", {"xPercent": -120}, {"xPercent": 320, "duration": 0.7, "ease": "power2.inOut"}, T(47) + 0.1)
fromTo("#selB", {"opacity": 0, "scale": 1.12}, {"opacity": 1, "scale": 1, "duration": 0.25, "ease": "expo.out"}, T(47))
fromTo("#noans", {"opacity": 0, "scale": 2.2, "rotation": -14}, {"opacity": 1, "scale": 1, "rotation": -6, "duration": 0.35, "ease": "back.out(1.6)"}, T(49))
# after
to("#selB,#noans,#lap,#lapq", {"opacity": 0, "duration": 0.25}, T(52) - 0.1)
to("#before", {"opacity": 0, "y": -10, "filter": "blur(6px)", "duration": 0.3}, T(52) - 0.1)
set_("#after", {"opacity": 1}, T(52))
fromTo("#chead", {"opacity": 0, "y": 14}, {"opacity": 1, "y": 0, "duration": 0.4, "ease": "power2.out"}, T(53))
fromTo("#selH .sh", {"xPercent": -120}, {"xPercent": 320, "duration": 0.7, "ease": "power2.inOut"}, T(56) + 0.1)
fromTo("#selH", {"opacity": 0, "scale": 1.1}, {"opacity": 1, "scale": 1, "duration": 0.25, "ease": "expo.out"}, T(56))
to("#selH", {"opacity": 0, "duration": 0.2}, T(65) - 0.1)
set_("#cb1,#cb2,#cb3", {"opacity": 0}, SC[2])
fromTo("#cb1", {"opacity": 0, "x": -20}, {"opacity": 1, "x": 0, "duration": 0.3}, T(65))
fromTo("#dim", {"opacity": 0, "scaleX": 0}, {"opacity": 1, "scaleX": 1, "duration": 0.45, "ease": "power3.out"}, T(66))
fromTo("#cb2", {"opacity": 0, "x": -20}, {"opacity": 1, "x": 0, "duration": 0.3}, T(68))
pop("#wtag", T(69))
fromTo("#cb3", {"opacity": 0, "x": -20}, {"opacity": 1, "x": 0, "duration": 0.3}, T(76) + 0.1)
fromTo("#sel3 .sh", {"xPercent": -120}, {"xPercent": 320, "duration": 0.7, "ease": "power2.inOut"}, T(76) + 0.1)
fromTo("#sel3", {"opacity": 0, "scale": 1.1}, {"opacity": 1, "scale": 1, "duration": 0.25, "ease": "expo.out"}, T(76))
to("#sel3", {"opacity": 0, "duration": 0.2}, T(85) - 0.1)
# stock card checks
set_(".ok", {"opacity": 0}, SC[2])
for k in range(3):
    pop(f"#cb{k+1} .ok", T(88) + k * 0.18, "back.out(2.4)", 0.3, 0.2)
to("#s2 .note", {"opacity": 0, "duration": 0.2}, T(86) - 0.2)
fromTo("#stock", {"opacity": 0, "y": 12}, {"opacity": 1, "y": 0, "duration": 0.3}, T(86))
# small camera beats inside the long scene
to("#card", {"scale": 1.04, "duration": 0.5, "ease": "power2.out"}, T(52))
to("#card", {"scale": 1.0, "duration": 0.6, "ease": "power2.inOut"}, T(85))

# ---------------- S3 scanning ----------------
bars = ""
rr = random.Random(4)
gold = {2, 7, 11}
for k in range(14):
    w = rr.choice([78, 86, 92, 70, 95, 60])
    bars += f'<i class="sb{" g" if k in gold else ""}" id="sb{k}" style="top:{k*22}px;width:{w}%"></i>'
s3 = f'''
<div class="bigp disp" id="bigp">~<b id="pct">0</b>%</div>
<div class="mono sub" id="pctl" style="left:240px;width:600px;top:842px;font-size:28px;color:#9fb1a8">OF THE WORDS ACTUALLY READ</div>
<div class="sheet" id="sheet">{bars}<div class="scan" id="scan"></div></div>
<div class="note">One old study · 25 users · not a rule · Nielsen (2008)</div>
'''
scene(3, s3)
fromTo("#sheet", {"y": 100, "opacity": 0}, {"y": 0, "opacity": 1, "duration": 0.6, "ease": "expo.out"}, SC[3] + 0.1)
fromTo("#scan", {"y": -40}, {"y": 500, "duration": 2.2, "ease": "none", "repeat": 2}, T(95))
for k in sorted(gold):
    fromTo(f"#sb{k}", {"background": "rgba(233,228,216,.16)"}, {"background": "rgba(255,201,74,.95)", "duration": 0.25}, T(102) + 0.12 * list(sorted(gold)).index(k))
raw(f'(()=>{{const o={{v:0}};tl.to(o,{{v:20,duration:1.6,ease:"power2.out",onUpdate:()=>{{document.getElementById("pct").textContent=Math.round(o.v)}}}},{T(102)+0.05})}})();')
pop("#bigp", T(102), "back.out(1.6)", 0.4, 0.7)
fromTo("#pctl", {"opacity": 0}, {"opacity": 1, "duration": 0.3}, T(105))

# ---------------- S4 facts first + buy button ----------------
s4 = f'''
<div class="phone" id="ph4"><div class="scr">
  <div class="pt">Rail Bag</div>
  <div class="chips" id="chips"><b>33 cm case</b><b>35 cm sleeve</b><b>820 g</b></div>
  <div class="pimg" style="height:150px;margin-top:10px;position:relative">{BACKPACK.format(id="bp2", x=120, y=8, w=118, h=134)}</div>
  <div class="qa" id="qa"><span class="mono">FITS A 16″ LAPTOP?</span>Not if it's wider than 34&nbsp;cm in a case.</div>
  <div class="pbtn" id="pbtn">ADD TO CART</div>
</div></div>
<div class="selbox" id="selF">{HANDLES}</div>
{label("l4a", 350, 720, "FACTS", "l", 24)}
{label("l4b", 350, 950, "TOP Q", "l", 24, "#ffc94a")}
'''
scene(4, s4)
fromTo("#ph4", {"y": 300, "rotationX": 25}, {"y": 0, "rotationX": 8, "duration": 0.9, "ease": "expo.out"}, SC[4])
to("#ph4", {"rotationX": 0, "duration": 1.6, "ease": "power1.inOut"}, SC[4] + 0.9)
set_("#selF", {"opacity": 0}, SC[4])
fromTo("#selF .sh", {"xPercent": -120}, {"xPercent": 320, "duration": 0.7, "ease": "power2.inOut"}, T(114) + 0.1)
fromTo("#selF", {"opacity": 0, "scale": 1.12}, {"opacity": 1, "scale": 1, "duration": 0.25, "ease": "expo.out"}, T(114))
show_label("l4a", T(114) + 0.05)
fromTo("#qa", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": 0.35, "ease": "power2.out"}, T(116) - 0.3)
show_label("l4b", T(119))
fromTo("#pbtn", {"boxShadow": "0 0 0px rgba(201,115,61,0)"}, {"boxShadow": "0 0 40px rgba(201,115,61,.95)", "duration": 0.4}, T(125))

# ---------------- S5 end card ----------------
s5 = '''<div class="halo"></div>
<img id="cov" class="cover" src="assets/img/cover.png" alt="Book cover"/>
<div class="cta disp" id="cta">LINK IN BIO</div>
<div class="mono sub" style="left:160px;width:620px;top:1205px;font-size:20px;color:#9fb1a8">NEROVIQUE · THE CONVERSION PLAYBOOK</div>'''
scene(5, s5)
fromTo("#cov", {"y": 160, "rotationY": -25, "opacity": 0}, {"y": 0, "rotationY": -8, "opacity": 1, "duration": 1.0, "ease": "expo.out"}, SC[5])
to("#cov", {"rotationY": 4, "duration": round(END - SC[5] - 1.0, 2), "ease": "power1.inOut"}, SC[5] + 1.0)
fromTo("#cta", {"opacity": 0, "scale": 0.6}, {"opacity": 1, "scale": 1, "duration": 0.45, "ease": "back.out(1.8)"}, T(131))

# ---------------- Vee performance ----------------
for p in ["#vq", "#vsweat", "#vstar", "#vcheck"]:
    set_(p, {"opacity": 0, "transformOrigin": "50% 50%"}, 0)
mouth(0, "mFlat"); set_("#lidL,#lidR", {"scaleY": 0.45, "transformOrigin": "50% 0%"}, 0)
set_("#browL", {"y": 7}, 0); set_("#browR", {"y": 7}, 0)
fromTo("#veeIn", {"y": 0}, {"y": 0, "duration": 0.01}, 0)
look(0.2, 0, -6, 0.4)                                   # bored, looking up at the words
look(T(1), 5, -6); look(T(2), -4, -4)
tilt(T(3), -6); blink(T(4) - 0.2, 0.45)
mouth(T(5), "mFrown"); brows(T(5), "angry"); arm(T(5), "L", 40); arm(T(5), "R", -40)   # shrug-ish
arm(T(9), "L", 0); arm(T(9), "R", 0); tilt(T(9), 0)
# Fix ten: pops up happy
lids(T(12) - 0.1, 0, 0.15); brows(T(12), "up"); mouth(T(12), "mGrin"); hop(T(12)); look(T(12), 6, -4)
prop("#vstar", T(13), T(14) + 0.6)
mouth(T(14) + 0.4, "mSmile"); brows(T(16), "neutral")
# looks at backpack (up-right)
look(T(21), 7, -7); blink(T(23) + 0.1)
tilt(T(28), 4); brows(T(29), "bored"); lids(T(29), 0.4); mouth(T(30), "mFlat")
blink(T(33), 0.4)
# question
lids(T(36), 0, 0.15); brows(T(36), "worried"); tilt(T(36), 0); mouth(T(38), "mO"); look(T(42), 8, -8)
prop("#vq", T(42), T(51) + 0.2); arm(T(43), "R", -60)
# never answers: frown, head shake
mouth(T(48), "mFrown"); arm(T(48), "R", 0)
for k in range(3):
    to("#veeIn", {"rotation": 7 if k % 2 == 0 else -7, "svgOrigin": "120 270", "duration": 0.13, "ease": "sine.inOut"}, T(49) + k * 0.14)
tilt(T(49) + 0.45, 0, 0.15)
# after: delighted
brows(T(52), "up"); mouth(T(52), "mGrin"); hop(T(52), 20); look(T(53), 6, -2)
blink(T(58)); mouth(T(60), "mSmile")
for i_ in (66, 69):
    to("#veeIn", {"y": -10, "duration": 0.12, "yoyo": True, "repeat": 1, "ease": "power1.out"}, T(i_))   # nods
look(T(65), 7, 2); look(T(69), 7, -4)
# honest line: thumbs-up arm + star
brows(T(76), "neutral"); look(T(78), 6, 6); arm(T(80), "R", -130); prop("#vstar", T(80), T(84) + 0.4)
arm(T(84) + 0.5, "R", 0)
# stock card check
prop("#vcheck", T(88), T(91) + 0.3); hop(T(88), 14); mouth(T(88), "mGrin")
# scanning: eyes dart, sweat
mouth(T(92), "mO"); brows(T(92), "worried")
for k in range(10):
    look(T(93) + k * 0.36, -8 if k % 2 == 0 else 8, -2, 0.12)
prop("#vsweat", T(96), T(108))
mouth(T(106), "mFlat"); look(T(106), 0, 0)
# facts first: points up at the page
brows(T(111), "up"); mouth(T(111), "mSmile"); arm(T(112), "R", -125); look(T(112), 7, -7)
arm(T(116), "R", -95); look(T(119), 8, -3)
arm(T(126) - 0.2, "R", 0)
# end: big grin + wave
mouth(T(127), "mGrin"); hop(T(127), 22); brows(T(127), "up"); look(T(127), 6, -4)
wave(T(131), 4)
blink(T(129) + 0.2); blink(T(136))
# natural blinks
for t_ in (8.6, 20.4, 26.8, 31.6, 46.0, 49.6, 53.4):
    if SC[0] < t_ < END - 0.3:
        blink(t_, 0)
# idle breathing on the outer element
raw(f'tl.fromTo("#vee", {{y:0}}, {{y:-7, duration:1.1, ease:"sine.inOut", yoyo:true, repeat:{int(END/1.1)}}}, 0);')

# continuous background drift
raw(f'tl.fromTo("#stars", {{y:0}}, {{y:-200, duration:{END}, ease:"none"}}, 0);')
raw(f'tl.fromTo("#floor", {{backgroundPositionY:"0px"}}, {{backgroundPositionY:"640px", duration:{END}, ease:"none"}}, 0);')

CSS = open("style.css").read()
html = f'''<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
{CSS}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920">
  <div id="bg"><div id="stars">{"".join(stars)}</div><div id="floor"></div><div id="vig"></div></div>
  {"".join(out)}
  {VEE}
  {"".join(cap_html)}
  <audio id="vo" class="clip" data-start="0" data-duration="56.44" data-track-index="20" data-volume="1" src="assets/audio/vo.wav"></audio>
  <audio id="sfx" class="clip" data-start="0" data-duration="{END}" data-track-index="21" data-volume="0.4" src="assets/audio/sfx.wav"></audio>
</div>
<script>
      const tl = gsap.timeline({{ paused: true }});
      function fitBox(boxId, targetId, padX, padY) {{
        const b = document.getElementById(boxId), t = document.getElementById(targetId), host = b.offsetParent;
        let el = t, x = 0, y = 0;
        while (el && el !== host) {{ x += el.offsetLeft; y += el.offsetTop; el = el.offsetParent; }}
        b.style.left = (x - padX) + "px"; b.style.top = (y - padY) + "px";
        b.style.width = (t.offsetWidth + 2 * padX) + "px"; b.style.height = (t.offsetHeight + 2 * padY) + "px";
      }}
      function fitAll() {{ fitBox("selB", "before", 10, 8); fitBox("selH", "chead", 10, 6); fitBox("sel3", "cb3", 10, 4); fitBox("selF", "chips", 10, 6); }}
      fitAll(); if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitAll);

{chr(10).join(js)}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
      tl.seek(0);
</script>
</body>
</html>
'''
open("index.html", "w").write(html)
json.dump({"scenes": SC, "keys": keys, "end": END}, open("timing.json", "w"))
print("ok", END, SC)
