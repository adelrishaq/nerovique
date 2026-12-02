#!/usr/bin/env python3
"""Generates index.html for the Nerovique 'explainer' style reel (v9 topic).
Word timings: ElevenLabs Scribe on the original James VO; audio sped 1.08x."""
import json, random

SPEED = 1.08
W = json.load(open("words.json"))
T = lambda i: round(W[i][1] / SPEED, 3)          # word start (film time)
E = lambda i: round(W[i][2] / SPEED, 3)          # word end
END = 46.6

# display overrides (numbers as digits; '' = not shown)
DISP = {24: "$48", 25: "dollars,", 27: "$5", 31: "$52,", 44: "$21", 45: "dollars",
        49: "$24.", 51: "", 52: "100", 56: "", 57: "", 58: "", 59: "115…",
        99: "12", 101: "12", 1: "shipping…", 32: "with"}
# phrases: (first, last, key)
PH = [(0,1,0),(2,3,3),(4,8,6),(9,13,12),(14,15,15),(16,21,19),
      (22,23,23),(24,25,24),(26,28,27),(29,30,30),(31,34,31),(35,40,40),
      (41,47,44),(48,49,49),(50,59,59),(60,63,63),(64,70,70),
      (71,77,74),(78,82,82),(83,86,86),(87,94,90),
      (95,96,95),(97,98,97),(99,100,99),(101,102,101),(103,104,104),(105,109,107)]

# scene boundaries
SC = [0, T(9)-0.08, T(22)-0.08, T(35)-0.08, T(50)-0.08, T(64)-0.08, T(78)-0.08, T(95)-0.08, T(99)-0.08, END]
SC = [round(x, 3) for x in SC]

out = []
js = []
def tw(s): js.append("      " + s)

# ---------------- background: stars + grid floor ----------------
rnd = random.Random(7)
stars = []
for i in range(150):
    x, y = rnd.uniform(0, 1080), rnd.uniform(0, 2100)
    r = rnd.choice([1.5, 2, 2, 2.5, 3, 4])
    o = rnd.uniform(0.15, 0.6)
    stars.append(f'<i style="left:{x:.0f}px;top:{y:.0f}px;width:{r}px;height:{r}px;opacity:{o:.2f}"></i>')

# ---------------- captions ----------------
cap_html = []
for n, (a, b, k) in enumerate(PH):
    start = round(max(0, T(a) - 0.06), 3)
    stop = round(T(PH[n + 1][0]) - 0.06, 3) if n + 1 < len(PH) else END
    # don't let a caption cross a scene cut by much: fine either way
    spans = []
    for i in range(a, b + 1):
        txt = DISP.get(i, W[i][0])
        if txt == "":
            continue
        if i == k:
            spans.append(f'<span class="cw key" id="w{i}">{txt}<b class="sel"><u class="h tl"></u><u class="h tr"></u><u class="h bl"></u><u class="h br"></u></b></span>')
        else:
            spans.append(f'<span class="cw" id="w{i}">{txt}</span>')
        tw(f'tl.fromTo("#w{i}", {{opacity:0, filter:"blur(6px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.14, ease:"power2.out"}}, {max(start, T(i)-0.03)});')
        if i == k:
            tw(f'tl.fromTo("#w{i} .sel", {{opacity:0, scale:1.12}}, {{opacity:1, scale:1, duration:0.18, ease:"expo.out"}}, {T(i)+0.02});')
    cap_html.append(f'<div class="cap clip" id="p{n}" data-start="{start}" data-duration="{round(stop-start,3)}" data-track-index="5">{" ".join(spans)}</div>')

# ---------------- scenes ----------------
def scene(n, inner):
    s, e = SC[n], SC[n + 1]
    out.append(f'<div id="s{n}" class="scene clip" data-start="{s}" data-duration="{round(e-s,3)}" data-track-index="1" data-track-kind="graphics"><div class="cam" id="c{n}">{inner}</div></div>')
    # camera: settle in, slow push, push out
    if n == 0:
        tw(f'tl.fromTo("#c{n}", {{scale:1.05}}, {{scale:1, duration:0.45, ease:"expo.out"}}, {s});')
    else:
        tw(f'tl.fromTo("#c{n}", {{scale:1.07, opacity:0, filter:"blur(10px)"}}, {{scale:1, opacity:1, filter:"blur(0px)", duration:0.45, ease:"expo.out"}}, {s});')
    tw(f'tl.to("#c{n}", {{scale:1.05, duration:{round(e-s-0.7,3)}, ease:"none"}}, {round(s+0.45,3)});')
    if n < len(SC) - 2:
        tw(f'tl.to("#c{n}", {{scale:1.16, opacity:0, filter:"blur(12px)", duration:0.24, ease:"power3.in"}}, {round(e-0.24,3)});')

def label(id_, x, y, text, side="r", length=90, color="#e9e4d8"):
    """Tracked caps label with a thin leader line and a node dot. (x,y)=point it labels."""
    if side == "r":
        return (f'<div class="lab" id="{id_}" style="left:{x}px;top:{y-16}px">'
                f'<i class="dot"></i><i class="ln" style="width:{length}px"></i><span style="color:{color}">{text}</span></div>')
    return (f'<div class="lab l" id="{id_}" style="right:{1080-x}px;top:{y-16}px">'
            f'<span style="color:{color}">{text}</span><i class="ln" style="width:{length}px"></i><i class="dot"></i></div>')

def show_label(id_, t):
    tw(f'tl.fromTo("#{id_} .ln", {{scaleX:0}}, {{scaleX:1, duration:0.3, ease:"power3.out"}}, {t});')
    tw(f'tl.fromTo("#{id_} span", {{opacity:0, filter:"blur(6px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.2}}, {round(t+0.15,3)});')
    tw(f'tl.fromTo("#{id_} .dot", {{scale:0}}, {{scale:1, duration:0.25, ease:"back.out(2)"}}, {t});')

BOX = '''<svg class="abs" id="{id}" style="left:{x}px;top:{y}px" width="{w}" height="{h}" viewBox="0 0 420 380">
 <defs><linearGradient id="{id}t" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e8bd84"/><stop offset="1" stop-color="#c9925a"/></linearGradient>
 <linearGradient id="{id}l" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9824a"/><stop offset="1" stop-color="#8a5a2e"/></linearGradient>
 <linearGradient id="{id}r" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9c6838"/><stop offset="1" stop-color="#6b4321"/></linearGradient></defs>
 <polygon points="210,20 400,110 210,200 20,110" fill="url(#{id}t)"/>
 <polygon points="20,110 210,200 210,370 20,280" fill="url(#{id}l)"/>
 <polygon points="400,110 210,200 210,370 400,280" fill="url(#{id}r)"/>
 <polygon points="115,65 305,155 305,180 115,90" fill="#f3dfb8" opacity="0.85"/>
 <polyline points="20,110 210,200 400,110" fill="none" stroke="#f7d9a8" stroke-width="2" opacity="0.6"/>
</svg>'''

# S0 parcel ----------------------------------------------------------
s0 = f'''
<div class="glowpad" style="left:240px;top:1010px;width:600px;height:170px"></div>
{BOX.format(id="box0", x=330, y=700, w=420, h=380)}
<div class="sticker" id="stk">FREE SHIPPING<i id="stkx"></i></div>
<svg class="abs" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920">
  <path id="arc0a" class="gold" d="M560 760 C 600 600, 720 560, 790 640"/>
  <path id="arc0b" class="gold" d="M600 790 C 660 650, 760 640, 800 680"/>
  <path id="arc0c" class="gold" d="M520 750 C 580 560, 740 520, 785 610"/>
</svg>
<div class="coin" id="coin0" style="left:740px;top:600px">$5</div>
{label("l0a", 340, 985, "PARCEL", "l", 28)}
{label("l0b", 800, 700, "CARRIER", "r", 0)}
'''
scene(0, s0)
tw(f'tl.fromTo("#box0", {{y:30}}, {{y:0, duration:1.2, ease:"power2.out"}}, 0);')
show_label("l0a", 0.5)
tw(f'tl.fromTo("#stkx", {{scaleX:0}}, {{scaleX:1, duration:0.22, ease:"power3.out"}}, {T(3)});')
for i, a in enumerate(["arc0a", "arc0b", "arc0c"]):
    tw(f'tl.fromTo("#{a}", {{strokeDashoffset:420, opacity:0}}, {{strokeDashoffset:0, opacity:1, duration:0.7, ease:"power2.out"}}, {round(T(6)+i*0.08,3)});')
    tw(f'tl.to("#{a}", {{strokeDashoffset:-420, duration:2.2, ease:"none"}}, {round(T(6)+0.7+i*0.08,3)});')
tw(f'tl.fromTo("#coin0", {{opacity:0, scale:0.4, y:20}}, {{opacity:1, scale:1, y:0, duration:0.5, ease:"back.out(1.8)"}}, {T(6)+0.25});')
show_label("l0b", T(8))

# S1 fix six -----------------------------------------------------------
s1 = f'''
<div class="chip3d" id="chip"><div class="chipin"><span class="mono" style="font-size:30px;color:#f1c89a;letter-spacing:.4em">FIX</span><span class="disp" style="font-size:300px;line-height:.9;color:#c9733d">06</span><span class="mono" style="font-size:24px;color:#9fb1a8">FREE SHIPPING</span></div></div>
<svg class="abs" id="bask1" style="left:390px;top:1000px" width="300" height="200" viewBox="0 0 300 200">
  <path d="M30 70 L270 70 L240 190 L60 190 Z" fill="#183a2d" stroke="#8fe3b8" stroke-width="5" stroke-linejoin="round"/>
  <path d="M90 70 C 90 10, 210 10, 210 70" fill="none" stroke="#8fe3b8" stroke-width="6"/>
  <g stroke="#8fe3b8" stroke-width="3" opacity=".6"><line x1="100" y1="90" x2="105" y2="175"/><line x1="150" y1="90" x2="150" y2="175"/><line x1="200" y1="90" x2="195" y2="175"/></g>
</svg>
<div class="tag" id="tag1" style="left:650px;top:1010px">TOTAL ?</div>
'''
scene(1, s1)
tw(f'tl.fromTo("#chip", {{rotationY:-35, rotationX:18, y:40}}, {{rotationY:-14, rotationX:10, y:0, duration:{round(SC[2]-SC[1],2)}, ease:"power1.out"}}, {SC[1]});')
tw(f'tl.fromTo("#bask1", {{opacity:0, y:-60}}, {{opacity:1, y:0, duration:0.5, ease:"expo.out"}}, {T(19)});')
tw(f'tl.fromTo("#tag1", {{opacity:0, scale:0.5, rotation:-12}}, {{opacity:1, scale:1, rotation:-6, duration:0.4, ease:"back.out(2)"}}, {T(21)});')

# S2 baskets A / B ------------------------------------------------------
def basket(id_, x, y, col):
    return f'''<svg class="abs" id="{id_}" style="left:{x}px;top:{y}px" width="260" height="180" viewBox="0 0 300 200">
  <path d="M30 70 L270 70 L240 190 L60 190 Z" fill="#132a22" stroke="{col}" stroke-width="6" stroke-linejoin="round"/>
  <path d="M90 70 C 90 10, 210 10, 210 70" fill="none" stroke="{col}" stroke-width="6"/>
  <rect x="80" y="40" width="60" height="50" rx="6" fill="#c9925a"/><rect x="150" y="30" width="70" height="60" rx="6" fill="#e8bd84"/></svg>'''
s2 = f'''
<div class="glowpad" style="left:120px;top:880px;width:360px;height:120px"></div>
<div class="glowpad" style="left:600px;top:880px;width:360px;height:120px"></div>
{basket("ba", 170, 720, "#f1ebdf")}
{basket("bb", 650, 720, "#8fe3b8")}
<div class="bigl" id="na" style="left:140px">A</div><div class="bigl" id="nb" style="left:620px;color:#8fe3b8">B</div>
<div class="rows" id="ra" style="left:150px"><div id="ra1"><span>ITEMS</span><b>$48</b></div><div id="ra2"><span>SHIPPING</span><b>+$5</b></div><div id="ra3" class="tot"><span>TOTAL</span><b>$53</b></div></div>
<div class="rows" id="rb" style="left:570px"><div id="rb1"><span>ITEMS</span><b>$52</b></div><div id="rb2"><span>SHIPPING</span><b style="color:#8fe3b8">FREE</b></div><div id="rb3" class="tot"><span>TOTAL</span><b>$52</b></div></div>
<div class="note">Fictional example from the book · Ch. 06</div>
'''
scene(2, s2)
for idn, t in [("ba", T(22)), ("na", T(22)), ("bb", T(29)), ("nb", T(29))]:
    tw(f'tl.fromTo("#{idn}", {{opacity:0, y:50}}, {{opacity:1, y:0, duration:0.5, ease:"expo.out"}}, {t});')
for idn, t in [("ra1", T(24)), ("ra2", T(27)), ("ra3", T(28)+0.2), ("rb1", T(31)), ("rb2", T(33)), ("rb3", T(34)+0.15)]:
    tw(f'tl.fromTo("#{idn}", {{opacity:0, x:-20}}, {{opacity:1, x:0, duration:0.3, ease:"expo.out"}}, {t});')
tw(f'tl.set("#ra,#rb", {{opacity:1}}, {SC[2]});')

# S3 coins / margin ---------------------------------------------------------
coins = "".join(f'<i class="cn" id="cn{i}" style="top:{1130 - i*17}px"></i>' for i in range(24))
s3 = f'''
<div class="tag mint" id="less" style="left:330px;top:640px;font-size:76px;padding:6px 34px">−$1</div>
<div class="mono sub" id="lessl" style="left:330px;top:760px;width:240px">FOR THE CUSTOMER</div>
<div class="glowpad" style="left:300px;top:1110px;width:480px;height:120px"></div>
<div class="stack" id="stack">{coins}</div>
<svg class="abs" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920">
  <path id="arc3" class="gold" d="M560 740 C 640 560, 760 560, 800 640"/>
</svg>
<div class="mono sub" id="l3a" style="left:240px;width:600px;top:560px;font-size:32px;color:#e9e4d8">YOU KEEP <em id=keepn style="font-style:normal;color:#ffc94a">$24</em> / ORDER</div>
{label("l3b", 800, 650, "CARRIER", "r", 0)}
<div class="note">Fictional example from the book · Ch. 06</div>
'''
scene(3, s3)
tw(f'tl.fromTo("#less", {{opacity:0, scale:0.5}}, {{opacity:1, scale:1, duration:0.4, ease:"back.out(1.8)"}}, {T(39)});')
tw(f'tl.fromTo("#lessl", {{opacity:0}}, {{opacity:1, duration:0.3}}, {T(39)});')
tw(f'tl.to("#less,#lessl", {{opacity:0, y:-30, filter:"blur(8px)", duration:0.25}}, {T(43)-0.25});')
tw(f'tl.fromTo("#cn23,#cn22,#cn21,#cn20,#cn19,#cn18,#cn17,#cn16,#cn15,#cn14,#cn13,#cn12,#cn11,#cn10,#cn9,#cn8,#cn7,#cn6,#cn5,#cn4,#cn3,#cn2,#cn1,#cn0", {{opacity:0, y:-40}}, {{opacity:1, y:0, duration:0.25, stagger:-0.025, ease:"power3.out"}}, {SC[3]+0.2});')
tw(f'tl.fromTo("#l3a", {{opacity:0, y:12, filter:"blur(6px)"}}, {{opacity:1, y:0, filter:"blur(0px)", duration:0.3, ease:"power2.out"}}, {T(43)});')
tw(f'tl.to("#l3a", {{opacity:0, y:-12, filter:"blur(6px)", duration:0.25}}, {T(47)-0.25});')
for j, i in enumerate([23, 22, 21]):
    tw(f'tl.to("#cn{i}", {{x:{250 + j*20}, y:{-420 - j*30}, scale:0.6, opacity:0, duration:0.6, ease:"power2.in"}}, {round(T(47)+j*0.12,3)});')
tw(f'tl.fromTo("#arc3", {{strokeDashoffset:420, opacity:0}}, {{strokeDashoffset:0, opacity:1, duration:0.6}}, {T(47)});')
tw(f'tl.to("#arc3", {{strokeDashoffset:-420, duration:1.6, ease:"none"}}, {T(47)+0.6});')
show_label("l3b", T(47)+0.3)
tw(f'(()=>{{const o={{v:24}};tl.to(o,{{v:21,duration:0.9,ease:"power2.out",onUpdate:()=>{{document.getElementById("keepn").textContent="$"+Math.round(o.v)}}}},{T(44)})}})();')

# S4 orders grid --------------------------------------------------------------
cells = []
for i in range(115):
    r, c = divmod(i, 10)
    extra = i >= 100
    cells.append(f'<i class="od{" ex" if extra else ""}" id="od{i}" style="left:{c*52}px;top:{r*46 + (14 if extra else 0)}px"></i>')
s4 = f'''
<div class="grid10" id="g4" style="left:280px;top:640px">{"".join(cells)}</div>
{label("l4a", 262, 700, "100", "l", 20)}
{label("l4b", 262, 1170, "+15", "l", 20, "#ffc94a")}
<div class="note">Fictional example from the book · Ch. 06</div>
'''
scene(4, s4)
tw(f'tl.fromTo([...Array(100).keys()].map(i=>"#od"+i).join(","), {{opacity:0, scale:0.3}}, {{opacity:1, scale:1, duration:0.2, stagger:0.008, ease:"back.out(2)"}}, {T(52)});')
show_label("l4a", T(53))
tw(f'tl.fromTo([...Array(15).keys()].map(i=>"#od"+(100+i)).join(","), {{opacity:0, scale:0.3}}, {{opacity:1, scale:1, duration:0.22, stagger:0.04, ease:"back.out(2)"}}, {T(59)});')
show_label("l4b", T(59)+0.4)
tw(f'tl.to("#g4", {{y:-30, duration:1.2, ease:"power2.inOut"}}, {T(60)});')

# S5 study chart --------------------------------------------------------------
s5 = f'''
<svg class="abs" style="left:140px;top:640px" width="800" height="560" viewBox="0 0 800 560">
  <g stroke="rgba(233,228,216,.14)" stroke-width="2">{"".join(f'<line x1="40" y1="{y}" x2="760" y2="{y}"/>' for y in range(60,520,90))}</g>
  <line x1="40" y1="20" x2="40" y2="520" stroke="rgba(233,228,216,.5)" stroke-width="3"/>
  <line x1="40" y1="520" x2="760" y2="520" stroke="rgba(233,228,216,.5)" stroke-width="3"/>
  <path id="pS" class="line" style="stroke:#8fe3b8" d="M40 420 C 220 400, 320 300, 440 240 S 640 110, 740 80"/>
  <path id="pP" class="line" style="stroke:#ff6a55" d="M40 300 C 200 290, 320 300, 440 350 S 640 450, 740 470"/>
</svg>
{label("l5a", 880, 720, "SALES", "l", 40, "#8fe3b8")}
{label("l5b", 880, 1110, "PROFIT", "l", 40, "#ff8a76")}
<div class="note">One retailer studied · not a rule · Lewis, Singh &amp; Fay (2006)</div>
'''
scene(5, s5)
tw(f'tl.fromTo("#pS", {{strokeDashoffset:1000}}, {{strokeDashoffset:0, duration:1.4, ease:"power2.out"}}, {T(67)});')
show_label("l5a", T(70))
tw(f'tl.fromTo("#pP", {{strokeDashoffset:1000}}, {{strokeDashoffset:0, duration:1.4, ease:"power2.in"}}, {T(72)});')
show_label("l5b", T(74))

# S6 phone checkout -------------------------------------------------------------
s6 = f'''
<div class="phone" id="ph6" style="left:360px"><div class="scr">
  <div class="pimg"></div>
  <div class="pt">Linen Shirt</div><div class="pp">$48</div>
  <div class="ptot" id="ptot"><span>TOTAL INCL. DELIVERY</span><b>$53</b></div>
  <div class="pbtn" id="pbtn">BUY NOW</div>
</div></div>
<div class="selbox" id="sel6" style="left:360px;top:972px;width:420px;height:86px"><u class="h tl"></u><u class="h tr"></u><u class="h bl"></u><u class="h br"></u></div>
{label("l6a", 350, 1015, "TOTAL", "l", 24)}
{label("l6b", 350, 1110, "BUTTON", "l", 24)}
'''
scene(6, s6)
tw(f'tl.fromTo("#ph6", {{y:300, rotationX:25}}, {{y:0, rotationX:12, duration:0.9, ease:"expo.out"}}, {SC[6]});')
tw(f'tl.to("#ph6", {{rotationX:0, duration:{round(SC[7]-SC[6]-1.2,2)}, ease:"power1.inOut"}}, {SC[6]+0.9});')
tw(f'tl.fromTo("#sel6", {{opacity:0, scale:1.15}}, {{opacity:1, scale:1, duration:0.25, ease:"expo.out"}}, {T(90)});')
show_label("l6a", T(90)+0.1)
tw(f'tl.fromTo("#pbtn", {{boxShadow:"0 0 0px rgba(201,115,61,0)"}}, {{boxShadow:"0 0 40px rgba(201,115,61,.9)", duration:0.4}}, {T(93)});')
show_label("l6b", T(93))

# S7 same offer -------------------------------------------------------------------
s7 = f'''
<div class="pg dim" id="pg1" style="left:130px"><div class="pimg" style="height:130px;opacity:.5"></div><i class="bar"></i><i class="bar" style="width:70%"></i><i class="bar" style="width:80%"></i><div class="disp" style="font-size:48px;color:#ff9a3c;margin-top:16px">PRICE …?</div></div>
<div class="pg" id="pg2" style="left:470px"><div class="pimg" style="height:130px"></div><div class="disp" style="font-size:40px;color:#161616">$48</div><div class="mono" style="font-size:20px;background:#fff1d6;color:#7a4b00;border-radius:10px;padding:8px;margin-top:10px">TOTAL INCL. DELIVERY $53</div><div class="pbtn" style="height:54px;font-size:26px;margin-top:14px">BUY NOW</div></div>
'''
scene(7, s7)
tw(f'tl.fromTo("#pg1,#pg2", {{opacity:0, y:60}}, {{opacity:1, y:0, duration:0.5, stagger:0.1, ease:"expo.out"}}, {SC[7]});')
tw(f'tl.to("#pg1", {{opacity:0.35, scale:0.94, duration:0.4}}, {T(97)});')
tw(f'tl.to("#pg2", {{scale:1.07, y:-14, duration:0.5, ease:"back.out(1.5)"}}, {T(97)});')

# S8 end -----------------------------------------------------------------------------
s8 = f'''
<div class="halo"></div>
<img id="cov" class="cover" src="assets/img/cover.png" alt="Book cover"/>
<div class="cta disp" id="cta">LINK IN BIO</div>
<div class="mono sub" style="left:160px;width:620px;top:1205px;font-size:20px;color:#9fb1a8">NEROVIQUE · THE CONVERSION PLAYBOOK</div>
'''
scene(8, s8)
tw(f'tl.fromTo("#cov", {{y:160, rotationY:-25, opacity:0}}, {{y:0, rotationY:-8, opacity:1, duration:1.0, ease:"expo.out"}}, {SC[8]});')
tw(f'tl.to("#cov", {{rotationY:4, duration:{round(END-SC[8]-1.0,2)}, ease:"power1.inOut"}}, {SC[8]+1.0});')
tw(f'tl.fromTo("#cta", {{opacity:0, scale:0.6}}, {{opacity:1, scale:1, duration:0.45, ease:"back.out(1.8)"}}, {T(107)});')

# continuous background drift
tw(f'tl.fromTo("#stars", {{y:0}}, {{y:-180, duration:{END}, ease:"none"}}, 0);')
tw(f'tl.fromTo("#floor", {{backgroundPositionY:"0px"}}, {{backgroundPositionY:"600px", duration:{END}, ease:"none"}}, 0);')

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
  {"".join(cap_html)}
  <audio id="vo" class="clip" data-start="0" data-duration="45.34" data-track-index="20" data-volume="1" src="assets/audio/vo.wav"></audio>
  <audio id="sfx" class="clip" data-start="0" data-duration="{END}" data-track-index="21" data-volume="0.4" src="assets/audio/sfx.wav"></audio>
</div>
<script>
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
      tl.seek(0);
</script>
</body>
</html>
'''
open("index.html", "w").write(html)
json.dump({"scenes": SC, "keys": [T(k) for _, _, k in PH]}, open("timing.json", "w"))
print("ok", SC)
