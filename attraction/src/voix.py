# Monte une voix off : python3 voix.py <audio source> <sortie.wav>
# Garde les bonnes prises, resserre les blancs, nettoie et ajoute de legers bruitages.
import numpy as np,subprocess,sys,wave
src,out=sys.argv[1:3];sr=48000;D=19.6
# (debut, fin dans la source, position dans la video)
PR=[(5.10,5.72,.10),(6.10,11.20,.85),(11.70,13.42,6.20),(23.34,25.74,8.20),(46.38,49.22,11.0),(79.33,83.42,14.25)]
# (temps, type) : p = pop, g = goutte, s = sel, x = coup
FX=[(2.3,'p'),(2.97,'x'),(4.5,'g'),(5.35,'s'),(5.6,'g'),(6.3,'p'),(6.6,'p'),(8.4,'p'),(8.65,'p'),(8.9,'p'),(9.1,'p'),(11.05,'p'),(11.75,'p'),(12.9,'p'),(14.45,'p'),(14.75,'p'),(16.5,'x'),(17.2,'p'),(18.3,'p')]
raw=subprocess.run(['ffmpeg','-loglevel','error','-i',src,'-ac','1','-ar',str(sr),'-af','highpass=f=75,afftdn=nr=8:nf=-52,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120','-f','f32le','-'],capture_output=True,check=True).stdout
a=np.frombuffer(raw,'<f4');N=int(D*sr);v=np.zeros(N);f=np.zeros(N+sr)
for s,e,p in PR:
    x=a[int(s*sr):int(e*sr)].copy();n=int(.02*sr);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);i=int(p*sr);v[i:i+len(x)]+=x
T=lambda d:np.arange(int(d*sr))/sr;r=np.random.default_rng(1)
def fx(k):
    if k=='p':x=T(.13);return np.sin(2*np.pi*(420*x+2600*x*x))*np.exp(-x*24)*np.minimum(1,x*400)
    if k=='g':x=T(.2);return np.sin(2*np.pi*(500*x+1800*x*x))*np.exp(-x*20)*np.minimum(1,x*300)
    if k=='x':x=T(.25);return np.sin(2*np.pi*(70*x+6*(1-np.exp(-x*30))))*np.exp(-x*14)
    x=T(.6);return np.diff(r.standard_normal(len(x)+1))*(.5+.5*np.sin(2*np.pi*7*x))**4*np.exp(-x*3)*.3
for t,k in FX:
    q=fx(k);i=int(t*sr);f[i:i+len(q)]+=q
m=v/np.abs(v).max()+.10*f[:N]
w=out+'.tmp.wav';h=wave.open(w,'wb');h.setparams((1,2,sr,0,'NONE',''));h.writeframes((m/np.abs(m).max()*.9*32767).astype('<i2').tobytes());h.close()
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-af','loudnorm=I=-15:TP=-1.5:LRA=9','-ar',str(sr),out],check=True)
