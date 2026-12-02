import numpy as np, wave
SR=48000; END=30.6; N=int(END*SR); out=np.zeros(N,np.float32); rng=np.random.default_rng(7)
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
add(3.25,whoosh(.6),.35)
for i in range(8): add(3.4+i*.09+.4,thump(),.18)
for i in range(3): add(3.5+i*.25,pop(700+i*120),.22)
for t in np.arange(0.05,3.3,0.11): add(t,tick(1700),.06)
for t in np.arange(13.92,17.4,0.075): add(t,tick(1800),.05)
for t in np.arange(20.48,22.4,0.07): add(t,tick(1900),.05)
add(6.55,whoosh(.5),.3); add(9.75,whoosh(.4),.2)
add(10.05,whoosh(.6),.3); add(10.6,pop(600),.2)
add(18.0,pop(480),.22); add(20.35,pop(650),.2); add(21.0,whoosh(.8),.2); add(21.95,thump(),.35)
add(22.85,scribble(),.12); add(23.45,thump(),.45)
add(24.95,whoosh(.5),.25)
for i in range(12): add(25.15+i*.05,pop(560+i*30,.08),.13)
add(26.5,chime(),.2)
add(27.55,whoosh(.5),.25); add(28.45,thump(),.45); add(28.5,pop(800),.2)
out=np.tanh(out*1.2)*0.7
w=wave.open('assets/sfx.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype(np.int16).tobytes());w.close();print('sfx ok')
