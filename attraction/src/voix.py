# Monte une voix off : python3 voix.py <audio source> <sortie.wav>
# Garde les bonnes prises, resserre les blancs, nettoie et ajoute de legers bruitages.
import numpy as np,subprocess,sys,wave
src,out=sys.argv[1:3];sr=48000;D=18.8;DEC=.75  # DEC : decalage retire a toutes les positions
# (debut, fin dans la source, position dans la video)
PR=[(6.09,11.20,.84),(11.70,13.42,6.20),(23.34,25.74,8.20),(46.38,49.22,11.0),(79.33,83.42,14.25)]
# (temps, type) : p = pop, g = goutte, s = sel, x = coup
FX=[(2.3,'p'),(2.97,'x'),(4.5,'g'),(5.35,'s'),(5.6,'g'),(6.3,'p'),(6.6,'p'),(8.4,'p'),(8.65,'p'),(8.9,'p'),(9.1,'p'),(11.05,'p'),(11.75,'p'),(12.9,'p'),(14.45,'p'),(14.75,'p'),(16.5,'x'),(17.2,'p'),(18.3,'p')]
# nettoyage : souffle, grave en trop, mediums pour la clarte, sifflantes, volume regulier
VOIX=','.join(['highpass=f=80','afftdn=nr=12:nf=-52','equalizer=f=110:t=q:w=0.9:g=-3','equalizer=f=320:t=q:w=1.1:g=-3','equalizer=f=1500:t=q:w=0.8:g=6','equalizer=f=3000:t=q:w=1:g=4','equalizer=f=5800:t=q:w=1.2:g=-4','deesser=i=0.35:m=0.5:f=0.5','acompressor=threshold=-24dB:ratio=3:attack=6:release=140:makeup=2','acompressor=threshold=-14dB:ratio=4:attack=2:release=60'])
raw=subprocess.run(['ffmpeg','-loglevel','error','-i',src,'-ac','1','-ar',str(sr),'-af',''+VOIX+'','-f','f32le','-'],capture_output=True,check=True).stdout
a=np.frombuffer(raw,'<f4');N=int(D*sr);v=np.zeros(N);f=np.zeros(N+sr)
for s,e,p in PR:
    x=a[int(s*sr):int(e*sr)].copy();n=int(.02*sr);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);x*=.1/np.sqrt((x[np.abs(x)>.02]**2).mean());i=int((p-DEC)*sr);v[i:i+len(x)]+=x
T=lambda d:np.arange(int(d*sr))/sr;r=np.random.default_rng(1)
def fx(k):
    if k=='p':x=T(.13);return np.sin(2*np.pi*(420*x+2600*x*x))*np.exp(-x*24)*np.minimum(1,x*400)
    if k=='g':x=T(.2);return np.sin(2*np.pi*(500*x+1800*x*x))*np.exp(-x*20)*np.minimum(1,x*300)
    if k=='x':x=T(.25);return np.sin(2*np.pi*(70*x+6*(1-np.exp(-x*30))))*np.exp(-x*14)
    x=T(.6);return np.diff(r.standard_normal(len(x)+1))*(.5+.5*np.sin(2*np.pi*7*x))**4*np.exp(-x*3)*.3
for t,k in FX:
    q=fx(k);i=int((t-DEC)*sr);f[i:i+len(q)]+=q
m=v/np.abs(v).max()+.10*f[:N]
w=out+'.tmp.wav';h=wave.open(w,'wb');h.setparams((1,2,sr,0,'NONE',''));h.writeframes((m/np.abs(m).max()*.9*32767).astype('<i2').tobytes());h.close()
# volume final fixe, sans pompage
e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',w,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
I=float(e[e.rindex('I:')+2:].split()[0])
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-af',f'volume={-14.5-I:.2f}dB,aresample=192000,alimiter=limit=0.8:level=0:attack=3:release=60','-ar',str(sr),out],check=True)
