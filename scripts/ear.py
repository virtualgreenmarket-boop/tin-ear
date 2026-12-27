#!/usr/bin/env python3
"""Listen to sound files without ears: name them, measure them, draw them, judge them.
python3 ear.py FILES...                      name and measure
  --expect expect.csv    lines "file prefix;class,class": gives GOOD / UNSURE / WRONG for each file
  --sheet out.png        spectrogram sheet to look at
  --music                tempo, key, loop seam (long files)
  --timeline             when each thing is heard, second by second
  --json out.json        full result
  --classes word         list class names that contain a word"""
import sys,os,csv,json,argparse,warnings
from math import gcd
import numpy as np
warnings.filterwarnings('ignore'); os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL','3')
HERE=os.path.dirname(os.path.abspath(__file__)); M=os.path.join(HERE,'..','model')
NAMES=[r['display_name'] for r in csv.DictReader(open(os.path.join(M,'yamnet_class_map.csv'),encoding='utf8'))]
GENERIC={'Sound effect','Silence','Inside, small room','Inside, large room or hall','Outside, urban or manmade','Outside, rural or natural','Music','Musical instrument','Noise','Animal','Wild animals'}
_net=None
def net(w):
    global _net
    if _net is None:
        from ai_edge_litert.interpreter import Interpreter
        I=Interpreter(os.path.join(M,'yamnet.tflite')); I.allocate_tensors()
        o=[d['index'] for d in I.get_output_details() if d['shape'][-1]==521][0]; _net=(I,I.get_input_details()[0],o)
    I,i,o=_net; I.set_tensor(i['index'],w.astype(np.float32).reshape(i['shape'])); I.invoke(); return I.get_tensor(o).reshape(-1,521).mean(0)
def load(p):
    import soundfile as sf; x,r=sf.read(p,always_2d=True); return x,r
def tag(mono,r):
    from scipy.signal import resample_poly
    g=gcd(r,16000); y=resample_poly(mono,16000//g,r//g) if r!=16000 else mono
    y=y/(np.abs(y).max()+1e-9)*.7; L=15600          # same level for all, so a quiet file is not called silence
    if len(y)<L: a=(L-len(y))//2; y=np.pad(y,(a,L-len(y)-a))
    S=np.array([net(y[i:i+L]) for i in range(0,len(y)-L+1,7800)])
    return S.max(0) if len(S)<8 else S.mean(0)       # short file: best moment. long file: average
def measure(x,r):
    import pyloudnorm as pl
    m=x.mean(1); d=dict(seconds=round(len(m)/r,2),rate=r,channels=x.shape[1],peak=round(float(np.abs(x).max()),3),clipped=int((np.abs(x)>=.999).sum()))
    y=np.pad(x,((0,max(0,int(.41*r)-len(x))),(0,0))); d['lufs']=round(float(pl.Meter(r).integrated_loudness(y)),1)
    f=np.abs(np.fft.rfft(m*np.hanning(len(m))))**2; q=np.fft.rfftfreq(len(m),1/r); c=np.cumsum(f)/(f.sum()+1e-20)
    d['low_hz'],d['mid_hz'],d['high_hz']=(int(q[min(len(q)-1,np.searchsorted(c,k))]) for k in (.05,.5,.95))
    d['phone_share']=round(float(f[q>300].sum()/(f.sum()+1e-20)),2)   # a phone speaker plays little under 300 Hz
    k=max(1,int(.02*r)); rms=lambda z:float(np.sqrt((z**2).mean())+1e-9)
    d['seam_jump']=round(float(abs(m[0]-m[-1])),3); d['seam_db']=round(20*np.log10(rms(m[:k])/rms(m[-k:])),1)
    e=np.array([rms(m[i:i+k]) for i in range(0,max(1,len(m)-k),k)]); d['lead_silence']=round(float(np.argmax(e>e.max()*.05)*k/r),2); d['cut_end']=bool(e[-1]>e.max()*.1)
    return d
def music(m,r):
    import librosa; y=librosa.resample(m.astype(np.float32),orig_sr=r,target_sr=22050); t=float(np.atleast_1d(librosa.beat.beat_track(y=y,sr=22050)[0])[0])
    c=librosa.feature.chroma_cqt(y=y,sr=22050).mean(1); K='C C# D D# E F F# G G# A A# B'.split()
    P={'major':[6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88],'minor':[6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17]}
    b=max((np.corrcoef(np.roll(p,i),c)[0,1],K[i],n) for n,p in P.items() for i in range(12)); return dict(tempo=round(t,1),key=f'{b[1]} {b[2]}',key_fit=round(float(b[0]),2))
def timeline(m,r):
    """Loud moments with exact start and end, each one named from its own slice."""
    k=max(1,int(.01*r)); e=np.array([np.sqrt((m[i:i+k]**2).mean()) for i in range(0,max(1,len(m)-k+1),k)]); on=e>max(e.max()*.03,1e-4); ev=[]; i=0
    while i<len(on):
        if not on[i]: i+=1; continue
        j=i
        while j<len(on) and on[j:j+15].any(): j+=1      # a gap over 0.15 s starts a new event
        a,b=i*k,min(len(m),j*k); s=tag(m[a:b],r); t=[NAMES[q] for q in np.argsort(-s)[:4] if NAMES[q] not in GENERIC][:2]
        ev.append(dict(start=round(a/r,2),end=round(b/r,2),heard=t)); i=j+1
    return ev
def judge(s,want):
    bad=[w for w in want if w not in NAMES]
    if bad: sys.exit(f'unknown class {bad}; try --classes')
    best=max(float(s[NAMES.index(w)]) for w in want); o=[(float(s[k]),NAMES[k]) for k in np.argsort(-s) if NAMES[k] not in GENERIC and NAMES[k] not in want][0]
    if best>=.2 and best>=o[0]*.5: return 'GOOD',best,o
    if o[0]>=.4 and best<.1: return 'WRONG',best,o
    return 'UNSURE',best,o
def sheet(items,out):
    import librosa,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    n=len(items); c=min(5,n); h=-(-n//c); f,a=plt.subplots(h,c,figsize=(c*3.2,h*2.2),squeeze=False)
    for ax in a.flat: ax.axis('off')
    for ax,(p,m,r,t) in zip(a.flat,items):
        S=librosa.power_to_db(librosa.feature.melspectrogram(y=m.astype(np.float32),sr=r,n_mels=96,fmax=min(16000,r/2)),ref=np.max); ax.imshow(S,origin='lower',aspect='auto',cmap='magma',vmin=-70); ax.set_title(f'{os.path.basename(p)}\n{t}',fontsize=7)
    f.tight_layout(); f.savefig(out,dpi=110); print('sheet',out)
def main():
    A=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('files',nargs='*')
    for k in ('expect','sheet','json','classes'): A.add_argument('--'+k)
    A.add_argument('--music',action='store_true'); A.add_argument('--timeline',action='store_true'); a=A.parse_args()
    if a.classes: print(', '.join(n for n in NAMES if a.classes.lower() in n.lower())); return
    W=[]
    if a.expect: W=[(l.split(';')[0].strip(),[c.strip() for c in l.split(';')[1].split('|')]) for l in open(a.expect,encoding='utf8') if ';' in l and not l.startswith('#')]
    out=[];items=[]
    for p in a.files:
        x,r=load(p); m=x.mean(1); s=tag(m,r); t=[(NAMES[k],round(float(s[k]),2)) for k in np.argsort(-s)[:5]]; d=dict(file=os.path.basename(p),tags=t,**measure(x,r))
        if a.music: d.update(music(m,r))
        for pre,w in W:
            if d['file'].startswith(pre): d['verdict'],b,o=judge(s,w); d['heard_as']=o[1]; d['wanted']=w; break
        if a.timeline: d['events']=timeline(m,r)
        items.append((p,m,r,t[0][0]))
        print(f"{d.get('verdict',''):7}{d['file']}  {d['seconds']}s {d['lufs']} LUFS peak {d['peak']} mid {d['mid_hz']}Hz phone {d['phone_share']}",'CLIPPED' if d['clipped'] else '','ENDS LOUD' if d['cut_end'] else '',*(f'{k}={d[k]}' for k in('tempo','key','key_fit') if k in d),'|',', '.join(f'{n} {v}' for n,v in t)); out.append(d)
        for v in d.get('events',[]): print(f"         {v['start']:6.2f} to {v['end']:6.2f}  {', '.join(v['heard'])}")
    if a.sheet: sheet(items,a.sheet)
    if a.json: json.dump(out,open(a.json,'w',encoding='utf8'),ensure_ascii=False,indent=1)
if __name__=='__main__': main()
