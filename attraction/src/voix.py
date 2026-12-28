# Monte une voix off : python3 voix.py <audio principal> <sortie.wav> <audio intro>
# Garde les bonnes prises, resserre les blancs, nettoie et ajoute de legers bruitages.
import json,numpy as np,subprocess,sys,wave
src,out,intro=sys.argv[1:4];sr=48000;D=22.9;DEC=.75-4.1  # DEC : decalage retire aux positions du corps (intro de 4,1 s)
# (debut, fin dans la source, position dans la video)
PR=[(6.09,11.20,.84),(11.70,13.42,6.20),(23.34,25.74,8.20),(46.38,49.22,11.0),(79.33,83.42,14.25)]
# intro, enregistree dans un autre lieu : positions finales, et passage sans voix pour apprendre le bruit
PI=[(2.80,4.88,.06),(5.38,7.08,2.28)];BRUIT=(.2,2.6)
# (temps, type) : p = pop, g = goutte, s = sel, x = coup
FX=[(2.3,'p'),(2.97,'x'),(4.5,'g'),(5.35,'s'),(5.6,'g'),(6.3,'p'),(6.6,'p'),(8.4,'p'),(8.65,'p'),(8.9,'p'),(9.1,'p'),(11.05,'p'),(11.75,'p'),(12.9,'p'),(14.45,'p'),(14.75,'p'),(16.5,'x'),(17.2,'p'),(18.3,'p')]
# nettoyage : souffle, grave en trop, mediums pour la clarte, sifflantes, volume regulier
VOIX=','.join(['highpass=f=80','afftdn=nr=12:nf=-52','equalizer=f=110:t=q:w=0.9:g=-3','equalizer=f=320:t=q:w=1.1:g=-3','equalizer=f=1500:t=q:w=0.8:g=6','equalizer=f=3000:t=q:w=1:g=4','equalizer=f=5800:t=q:w=1.2:g=-4','deesser=i=0.35:m=0.5:f=0.5','acompressor=threshold=-24dB:ratio=3:attack=6:release=140:makeup=2','acompressor=threshold=-14dB:ratio=4:attack=2:release=60'])
def ff(x,af=None):
    c=['ffmpeg','-loglevel','error']+(['-i',x] if isinstance(x,str) else ['-f','f32le','-ar',str(sr),'-ac','1','-i','-'])
    return np.frombuffer(subprocess.run(c+['-ac','1','-ar',str(sr)]+(['-af',af] if af else [])+['-f','f32le','-'],input=None if isinstance(x,str) else x.astype('<f4').tobytes(),capture_output=True,check=True).stdout,'<f4')
W=2048;H=512;win=np.hanning(W+1)[:W];fq=np.fft.rfftfreq(W,1/sr)
stft=lambda x:np.fft.rfft(np.lib.stride_tricks.sliding_window_view(np.pad(x,W),W)[::H]*win,axis=1)
def istft(X,n):
    o=np.zeros(len(X)*H+W);k=np.zeros_like(o)
    for i,z in enumerate(np.fft.irfft(X,W,axis=1)):o[i*H:i*H+W]+=z*win;k[i*H:i*H+W]+=win**2
    return (o/np.maximum(k,1e-3))[W:W+n]
def debruite(x,b,mini=.1):
    X=stft(x);n=(np.abs(stft(x[int(b[0]*sr):int(b[1]*sr)])[4:-4])**2).mean(0);g=np.maximum(1-2*n/np.maximum(np.abs(X)**2,1e-12),mini**2)**.5
    g=np.array([np.convolve(q,np.ones(5)/5,'same') for q in g]);g=np.maximum(g,np.vstack([g[:1],g[:-1]*.75]));return istft(X*g,len(x))
def timbre(x):  # spectre moyen de la voix, lisse au tiers d'octave
    P=np.abs(stft(x))**2;e=P.sum(1);P=P[e>np.percentile(e,40)].mean(0);P=P/P[(fq>200)&(fq<4000)].sum()
    return np.array([10*np.log10(P[(fq>=c/1.15-12)&(fq<=c*1.15+12)].mean()+1e-15) for c in np.maximum(fq,60)])
coupe=lambda a,L:[a[int(s*sr):int(e*sr)].copy() for s,e,_ in L]
a=ff(src,VOIX);corps=coupe(a,PR)
it=debruite(ff(intro),BRUIT);tete=coupe(ff(it,VOIX),PI)
# raccord : l'intro prend le timbre de l'enregistrement principal
ref=timbre(np.concatenate(corps));eg=np.clip(ref-timbre(np.concatenate(tete)),-9,9);eg[fq<80]=-9;eg[fq>13000]=np.minimum(eg[fq>13000],0)
print('correction dB',{c:round(float(eg[np.argmin(abs(fq-c))]),1) for c in(100,200,400,800,1500,3000,6000,10000)})
tete=[istft(stft(x)*10**(eg/20),len(x)) for x in tete]
print('ecart restant dB',round(float(np.abs(ref-timbre(np.concatenate(tete)))[(fq>100)&(fq<10000)].mean()),1))
N=int(D*sr);v=np.zeros(N);f=np.zeros(N+sr)
# meme fond de piece, tres bas, sous toute la video : on n'entend plus les raccords
fond=a[int(53*sr):int(58.5*sr)];h=sr//2;w0=np.linspace(0,1,h)
b=fond[:-h].copy();b[:h]=b[:h]*w0**.5+fond[-h:]*(1-w0)**.5
for x,p in list(zip(tete,[q[2] for q in PI]))+list(zip(corps,[q[2]-DEC for q in PR])):
    n=int(.02*sr);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);x*=.1/np.sqrt((x[np.abs(x)>.02]**2).mean());i=int(p*sr);v[i:i+len(x)]+=x
# rythme parle : chaque blanc de plus de .09 s est raccourci, puis la voix est un peu acceleree
VIT=1.05;MOT,PHRASE=.05,.11  # blanc garde dans une phrase / apres une phrase
FINS=[2.2,2.8,4.1,14.2,17.5]  # fins de phrase, dans l'ancien temps
q=int(.01*sr);rms=20*np.log10(np.sqrt((v[:N//q*q].reshape(-1,q)**2).mean(1))+1e-7);bas=rms<20*np.log10(.1)-23
mo=[];pos=0;carte=[[0,0]];nv=0;i=0
while i<len(bas):
    j=i
    while j<len(bas) and bas[j]==bas[i]:j+=1
    if bas[i] and i>0 and j<len(bas) and (j-i)*.01>.09:
        s0,e0=i*.01,j*.01;g=PHRASE if any(s0-.12<z<e0+.12 for z in FINS) else MOT
        # .02 s de marge de chaque cote pour ne pas manger les consonnes
        if e0-s0>g+.02:
            c1,c2=s0+g/2,e0-g/2;mo.append(v[int(pos*sr):int(c1*sr)]);nv+=c1-pos;pos=c2
            carte+=[[nv-g/2,s0],[nv+g/2,e0]];print(f'blanc {s0:.2f} : {e0-s0:.2f} -> {g:.2f}')
    i=j
mo.append(v[int(pos*sr):]);x=mo[0]
for y in mo[1:]:
    k=int(.012*sr);r0=np.linspace(0,1,k);y=y.copy();y0=np.concatenate([x[-k:]*(1-r0)+y[:k]*r0,y[k:]]);x=np.concatenate([x[:-k],y0])
carte.append([nv+D-pos,D]);carte=[[round(a_/VIT,3),round(b_,3)] for a_,b_ in carte]
v=ff(x,f'atempo={VIT}').copy();FIN=round(np.floor((carte[-1][0]+1e-6)*30)/30,3);N=int(round(FIN*sr));v=np.pad(v,(0,sr))[:N];f=np.zeros(N+sr)
v=v+np.resize(b,N)*.5
neuf=lambda t:float(np.interp(t,[c[1] for c in carte],[c[0] for c in carte]))
print('duree',FIN);print('carte:'+json.dumps(carte,separators=(',',':')))
T=lambda d:np.arange(int(d*sr))/sr;r=np.random.default_rng(1)
def fx(k):
    if k=='p':x=T(.13);return np.sin(2*np.pi*(420*x+2600*x*x))*np.exp(-x*24)*np.minimum(1,x*400)
    if k=='g':x=T(.2);return np.sin(2*np.pi*(500*x+1800*x*x))*np.exp(-x*20)*np.minimum(1,x*300)
    if k=='x':x=T(.25);return np.sin(2*np.pi*(70*x+6*(1-np.exp(-x*30))))*np.exp(-x*14)
    x=T(.6);return np.diff(r.standard_normal(len(x)+1))*(.5+.5*np.sin(2*np.pi*7*x))**4*np.exp(-x*3)*.3
# bruitages de l'intro, en temps final
FX+=[(t+DEC,k) for t,k in[(1.25,'x'),(2.3,'p'),(3.05,'p'),(3.3,'p'),(3.55,'p')]]
for t,k in FX:
    q=fx(k);i=int(neuf(t-DEC)*sr);f[i:i+len(q)]+=q
m=v/np.abs(v).max()+.10*f[:N]
w=out+'.tmp.wav';h=wave.open(w,'wb');h.setparams((1,2,sr,0,'NONE',''));h.writeframes((m/np.abs(m).max()*.9*32767).astype('<i2').tobytes());h.close()
# volume final fixe, sans pompage
e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',w,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
I=float(e[e.rindex('I:')+2:].split()[0])
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-af',f'volume={-14.2-I:.2f}dB,aresample=192000,alimiter=limit=0.8:level=0:attack=3:release=60','-ar',str(sr),out],check=True)
