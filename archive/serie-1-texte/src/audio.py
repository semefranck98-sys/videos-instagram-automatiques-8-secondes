import numpy as np,wave,sys
sr=44100;N=sr*8
for v in range(7):
    r=np.random.default_rng(v);o=np.zeros(N+sr)
    def add(t,s,g):
        i=int(t*sr);o[i:i+len(s)]+=s[:len(o)-i]*g
    def env(d,k):return np.exp(-np.arange(int(d*sr))/sr*k)
    x=np.arange(int(.35*sr))/sr;kick=np.sin(2*np.pi*(48*x+22*(1-np.exp(-x*28))/3.2))*np.exp(-x*9)
    hat=np.diff(r.standard_normal(int(.06*sr)+1))*env(.06,70);cn=r.standard_normal(int(.2*sr))*env(.2,22)
    root=[55,49,61.7,58.3,65.4,51.9,55][v];pat=[[0,0,12,0,3,0,10,7],[0,12,0,7,0,3,5,0],[0,0,7,0,10,0,3,12]][v%3]
    for b in range(16):
        add(b*.5,kick,.9)
        if b%2:add(b*.5,cn,.22)
        add(b*.5+.25,hat,.13);add(b*.5+.375,hat,.06)
    for s in range(32):
        f=root*2**(pat[s%8]/12);x=np.arange(int(.23*sr))/sr
        add(s*.25,np.tanh(2*np.sin(2*np.pi*f*x)+.6*np.sin(4*np.pi*f*x))*np.exp(-x*7)*np.minimum(1,x*300),.32)
        if s%4==2:
            for q in(0,3,7):add(s*.25,np.sin(2*np.pi*root*4*2**(q/12)*x)*np.exp(-x*12)*np.minimum(1,x*300),.09)
    o=o[:N];o=np.tanh(o*1.1);o=o/np.abs(o).max()*.8;o[-400:]*=np.linspace(1,0,400)
    w=wave.open(f'{sys.argv[1]}/a{v}.wav','wb');w.setparams((1,2,sr,N,'NONE',''));w.writeframes((o*32767).astype('<i2').tobytes());w.close()
