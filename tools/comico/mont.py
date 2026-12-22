import sys,subprocess,importlib,os
d,src,cut,speed,out=sys.argv[1:6]; cut=int(cut); speed=float(speed)
B=f'/home/claude/{d}'; sys.path.insert(0,B); sys.argv=['x','/tmp/x.mp4']
import compose as C, numpy as np, soundfile as sf
from PIL import Image
o=dict(C.TL[0]); off=cut/24; n=o['N']-cut
ws=[(w,a-off,b-off) for w,a,b in o['words'] if a-off>=-0.05]
o.update(words=ws,text=' '.join(w for w,_,_ in ws),dur=o['dur']-off,N=n)
porco=next(a for w,a,b in ws if w.startswith('Porco'))
C.ONO=[(0,0.0,'BATTERIA ALL\'1%' if d=='batt' else 'DOMENICA, ORE 7:00',C.RED if d=='batt' else C.YEL),(0,porco,'PORCO...!',C.RED)]
src=f'/home/claude/repo/video/{src}'
C.build_audio(f'{B}/full.wav')
v,bk=C.STEMS['v'],C.STEMS['b']; low=[]
for q in C.tl:
    for w,x,y in q['words']:
        i,j=int((q['start']+x)*44100),int((q['start']+y)*44100)
        r=20*np.log10((np.sqrt((v[i:j]**2).mean())+1e-9)/(np.sqrt((bk[i:j]**2).mean())+1e-9))
        if r<8: low.append((w,round(float(r),1)))
print(d,'parole poco sopra il sottofondo:',low)
a,_=sf.read(f'{B}/full.wav'); a=a[int(off*44100):].copy()
def add(t,x,g):
    s=int(t*44100); a[s:s+len(x)]+=x*g
add(0,C.sfx('thud'),.5)
if d=='batt':
    for t in (.75,1.5): add(t,C.sfx('whoosh'),.5)
    add(porco,C.sfx('boom'),.15)
else:
    add(0,C.sfx('drill0.9'),.22); add(0,C.sfx('crack'),.4); add(porco,C.sfx('boom'),.15)
a=np.tanh(a); a/=max(1,abs(a).max()/.97); sf.write(f'{B}/new.wav',a,44100)
f0=C.TL[0]['f1']
fc=f"[1:v]trim=start_frame={f0},setpts=PTS-STARTPTS,fps=24,format=yuv420p,setsar=1[r];[0:v]format=yuv420p,setsar=1[h];[h][r]concat=n=2:v=1,setpts=PTS/{speed},fps=30[v];[2:a]atempo={speed}[a]"
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-i',src,'-i',f'{B}/new.wav','-filter_complex',fc,'-map','[v]','-map','[a]','-c:v','libx264','-crf','21','-preset','veryfast','-maxrate','6M','-bufsize','12M','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
for k in range(n):
    im=Image.open(f'{B}/hf/f{k+1:04d}.png').convert('RGB').resize((1080,1920),Image.LANCZOS)
    p.stdin.write(C.overlay(im,o,k).tobytes())
p.stdin.close(); sys.exit(p.wait())
