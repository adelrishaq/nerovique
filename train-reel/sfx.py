import numpy as np, wave
SR=48000; END=22.0; N=int(END*SR); out=np.zeros(N,np.float32); rng=np.random.default_rng(7)
def add(t,s,g):
    i=int(t*SR); s=s[:max(0,N-i)]; out[i:i+len(s)]+=s*g
def whoosh(d=0.45):
    n=int(d*SR); x=rng.standard_normal(n).astype(np.float32); y=np.convolve(x,np.ones(40)/40,'same'); return y*np.sin(np.linspace(0,np.pi,n))**2*3
def tick(f=1500,d=0.05):
    n=int(d*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)*np.exp(-t*80)).astype(np.float32)
def pop(f=520,d=0.12):
    n=int(d*SR); t=np.arange(n)/SR; fr=f*(1+2*np.exp(-t*40)); return (np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t*30)).astype(np.float32)
def thump(d=0.3):
    n=int(d*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*(70+60*np.exp(-t*25))*t)*np.exp(-t*12)).astype(np.float32)
def chime(d=0.9):
    n=int(d*SR); t=np.arange(n)/SR; s=sum(np.sin(2*np.pi*f*t) for f in (1046,1318,1568))/3; return (s*np.exp(-t*4)*np.minimum(1,t*60)).astype(np.float32)
def scribble(d=0.7):
    n=int(d*SR); x=rng.standard_normal(n).astype(np.float32); y=x-np.convolve(x,np.ones(8)/8,'same'); return y*(0.6+0.4*np.sin(np.linspace(0,40,n)))*np.sin(np.linspace(0,np.pi,n))

W=__import__('json').load(open('vo_words.json'))
# typing: ticks per character while the prompt types
for wd,a,b in W[4:16]:
    n=len(wd); 
    for k in range(n): add(a+(b-a)*k/max(1,n),tick(1600+rng.integers(0,500)),.07)
# train: chug rhythm + low rumble while in the world
def chug(d=0.16):
    n=int(d*SR); x=rng.standard_normal(n).astype(np.float32); y=np.convolve(x,np.ones(60)/60,'same'); t=np.arange(n)/SR; return y*np.exp(-t*22)*6
for i,t in enumerate(np.arange(2.5,16.1,0.21)):
    if 6.42<=t<10.42: continue
    add(t,chug(),.10 if i%2 else .07)
rum=np.convolve(rng.standard_normal(int(13.6*SR)).astype(np.float32),np.ones(400)/400,'same')*8
env=np.minimum(1,np.arange(len(rum))/SR/0.5)*np.minimum(1,(len(rum)/SR-np.arange(len(rum))/SR)/0.5)
add(2.5,rum*env,.10)
add(2.45,whoosh(.6),.35); add(2.55,thump(),.4)
for i in range(6): add(4.3+i*.22,pop(500+i*90),.12)   # trees popping in
add(6.24,thump(.25),.6); add(6.26,tick(2600,.03),.5)   # clapper
add(6.42,whoosh(.5),.28); add(10.42,whoosh(.5),.28)
add(12.4,scribble(.45),.14); add(14.62,scribble(.4),.14)
add(13.2,chime(.7),.18); add(15.3,chime(.7),.18)
for i in range(14): add(14.98+i*0.03,tick(2200+i*60,.03),.08)
add(16.2,whoosh(.6),.3)
qin=25.28-25.2+16.35
for i in range(12): add(qin-0.15+i*.07,pop(560+i*30,.08),.12)
fx=26.96-25.2+16.35
for i in range(12): add(fx+i*.05,tick(2400,.03),.06)
out_t=27.84-25.2+16.35
add(out_t,whoosh(.5),.25); add(out_t+0.6,thump(),.4); add(29.04-25.2+16.35,chime(),.2)
out=np.tanh(out*1.2)*0.7
w=wave.open('assets/sfx.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype(np.int16).tobytes());w.close();print('sfx ok')
