import numpy as np, wave, json
SR=48000; import json as _j; END=_j.load(open('timing.json'))['end']; N=int(END*SR); out=np.zeros(N,np.float32); rng=np.random.default_rng(3)
tm=json.load(open('timing.json'))
def add(t,s,g):
    i=int(t*SR); s=s[:max(0,N-i)]; out[i:i+len(s)]+=s*g
def whoosh(d=0.45):
    n=int(d*SR); x=rng.standard_normal(n).astype(np.float32); y=np.convolve(x,np.ones(40)/40,'same'); return y*np.sin(np.linspace(0,np.pi,n))**2*3
def tick(f=1500,d=0.06):
    n=int(d*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)*np.exp(-t*70)).astype(np.float32)
def shimmer(d=0.8):
    n=int(d*SR); t=np.arange(n)/SR; s=sum(np.sin(2*np.pi*f*t) for f in (1760,2217,2637))/3; return (s*np.exp(-t*4)*np.minimum(1,t*40)).astype(np.float32)
for t in tm['scenes'][1:-1]: add(t-0.25,whoosh(),0.35)
for t in tm['keys']: add(t+0.02,tick(),0.18)
add(tm['scenes'][-2]+0.2,shimmer(1.2),0.25)
out=np.tanh(out)*0.6
w=wave.open('assets/audio/sfx.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype(np.int16).tobytes());w.close();print('sfx ok')
