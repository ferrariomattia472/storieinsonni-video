"""Rimette il tempo giusto: ritmo.py <batt|vicino> <video v3> <offset fotogrammi> <uscita>. Voce rallentata frase per frase, pause, esclamazioni con slancio."""
import sys,subprocess,os,json
d,src,cut,out=sys.argv[1:5]; off=int(cut)/24; B=f'/home/claude/{d}'; sys.path.insert(0,B); sys.argv=['x','/tmp/x.mp4']
from pedalboard import time_stretch
import compose as C, numpy as np, soundfile as sf
SR=44100; CPS_N,CPS_E=14.0,13.5
voice,sr=sf.read(C.VOICE); assert sr==SR
if voice.ndim>1: voice=voice.mean(1)
S=[]
for q in C.tl:
    cur=[]
    for w,a,b in q['words']:
        a+=q['start'];b+=q['start']
        if b<=off: continue
        cur.append((w,a,b))
        if w[-1] in '.!?:': S.append((q['i'],cur)); cur=[]
    if cur: S.append((q['i'],cur))
t=0.12; A=[(off,0.0)]; new=np.zeros(int(200*SR)); rep=[]; lens=[]
os.makedirs(f'{B}/seg',exist_ok=True)
for n,(i,ws) in enumerate(S):
    a,b=ws[0][1],ws[-1][2]; ex=ws[-1][0].endswith('!'); txt=' '.join(w for w,_,_ in ws)
    r=float(np.clip(len(txt)/(CPS_E if ex else CPS_N)/(b-a),1.0,1.42))
    pa=max(off,a-.03, (S[n-1][1][-1][2]+a)/2 if n else 0); nb=(S[n+1][1][0][1]+b)/2 if n+1<len(S) else b+.3; pb=min(b+.12,nb)
    x=voice[int(pa*SR):int(pb*SR)]; f=min(len(x)//4,220); x=x.copy(); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f)
    pit=np.zeros(len(x))
    if ex:   # slancio: sale sull'ultima parola e poi chiude
        k=lambda T:(T-pa)*SR; lw=ws[-1]; L=lw[2]-lw[1]
        pit=np.interp(np.arange(len(x)),[0,max(1,k(lw[1])-2000),k(lw[1]+.35*L),k(lw[1]+.7*L),len(x)],[.6,1.2,3.2,2.2,-.5])
    y=time_stretch(x.astype(np.float32)[None],SR,stretch_factor=1/r,pitch_shift_in_semitones=pit.astype(np.float64),high_quality=True,preserve_formants=True)[0]
    y=y*(1.35 if ex else 1.0); lens.append(len(y)/len(x)/r)
    s=int((t-(a-pa)*r)*SR); s0=max(0,-s); new[max(0,s):max(0,s)+len(y)-s0]+=y[s0:]
    A+=[(a,t),(b,t+(b-a)*r)]; rep.append(round(len(txt)/((b-a)*r),1)); t+=(b-a)*r
    nx=S[n+1] if n+1<len(S) else None
    if nx:
        g=nx[1][0][1]-b; t+=float(np.clip(g,.32 if nx[0]==i else .30,.5))
endold=C.tl[-1]['end']; A.append((endold,t+.7)); TOT=t+.7
A=sorted(set(A)); X=np.array([p for p,_ in A]); Y=np.array([p for _,p in A]); M=lambda T:float(np.interp(T,X,Y))
print('errore durata',round(min(lens),3),round(max(lens),3)); print(d,'durata',round(TOT,1),'lettere/s',min(rep),'-',max(rep),'media',round(float(np.mean(rep)),1))
C.SFX=[(i,o,nm) for i,o,nm in C.SFX]; os0={q['i']:q['start'] for q in C.tl}
SF=[(i,M(os0[i]+o),nm) for i,o,nm in C.SFX]; EV={i:M(os0[i]+v) for i,v in C.EVT.items()}
for q in C.tl:
    o0=q['start']; q['words']=[(w,M(o0+a),M(o0+b)) for w,a,b in q['words'] if o0+b>off]
    q['start']=M(o0); q['end']=M(q['end']); q['words']=[(w,a-q['start'],b-q['start']) for w,a,b in q['words']]
C.SFX=[(i,T-C.TL[i]['start'],nm) for i,T,nm in SF]; C.EVT={i:T-C.TL[i]['start'] for i,T in EV.items()}
C.BEEP=None; C.TOTAL=TOT*24; sf.write(f'{B}/lenta.wav',new[:int(TOT*SR)],SR); C.VOICE=f'{B}/lenta.wav'
C.build_audio(f'{B}/lenta_mix.wav'); a,_=sf.read(f'{B}/lenta_mix.wav')
a=a/max(1,abs(a).max()/.95); sf.write(f'{B}/lenta_mix.wav',a,SR)
json.dump({'rows':C.tl,'map':A},open(f'{B}/ritmo.json','w'))
W,H=1080,1920; sz=W*H*3//2
r=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-an','-f','rawvideo','-pix_fmt','yuv420p','-'],stdout=subprocess.PIPE)
w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s',f'{W}x{H}','-r','30','-i','-','-i',f'{B}/lenta_mix.wav','-c:v','libx264','-crf','21','-preset','veryfast','-maxrate','6M','-bufsize','12M','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
cur=-1; buf=None
for k in range(int(TOT*30)):
    want=int((np.interp(k/30,Y,X)-off)*30+.5)
    while cur<want:
        z=r.stdout.read(sz)
        if len(z)<sz: cur=10**9; break
        buf=z; cur+=1
    w.stdin.write(buf)
w.stdin.close(); w.wait(); r.kill()
