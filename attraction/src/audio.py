import numpy as np,wave,sys,json,os
A=sys.argv[1];sr=44100
for v in range(99):
    if not os.path.exists(f'{A}/m{v}.json'):continue
    m=json.load(open(f'{A}/m{v}.json'));D=m.get('d',8);N=sr*D;r=np.random.default_rng(v);o=np.zeros(N+sr)
    def add(t,s,g):
        i=int(t*sr);n=min(len(s),len(o)-i);o[i:i+n]+=s[:n]*g
    def T(d):return np.arange(int(d*sr))/sr
    x=T(.3);kick=np.sin(2*np.pi*(50*x+6*(1-np.exp(-x*30))))*np.exp(-x*11)
    y=T(.05);tick=np.diff(r.standard_normal(len(y)+1))*np.exp(-y*90);y=T(.12);snap=r.standard_normal(len(y))*np.exp(-y*45)
    def pluck(f):
        x=T(.32);return (np.sin(2*np.pi*f*x)+.45*np.sin(4*np.pi*f*x)*np.exp(-x*12)+.2*np.sin(2*np.pi*f*3.93*x)*np.exp(-x*40))*np.exp(-x*11)*np.minimum(1,x*500)
    root=[110,98,103.8,116.5,123.5,98,110][v%7]
    ch=[0,0,5,7] if v%2 else [0,-3,5,7]
    mel=[[0,4,7,4,9,7,4,2],[7,4,0,4,7,9,7,4],[0,2,4,7,4,2,0,-5]][v%3]
    for b in range(2*D):
        add(b*.5,kick,.7 if b%2==0 else .25)
        if b%2:add(b*.5,snap,.16)
        add(b*.5+.25,tick,.1)
        c=root*2**(ch[b//4%4]/12)
        add(b*.5,pluck(c),.4);add(b*.5+.25,pluck(c*3/2),.2)
    for k in range(4*D):
        if (k*5+v)%8 in(1,4):continue
        add(k*.25,pluck(root*4*2**((mel[k%8]+ch[k//8%4])/12)),.17)
    for c in m['c'][1:]:
        x=T(.13);add(c,np.sin(2*np.pi*(420*x+2600*x*x))*np.exp(-x*22)*np.minimum(1,x*400),.42)
    o=np.tanh(o[:N]*1.1);o=o/np.abs(o).max()*.75;o[-300:]*=np.linspace(1,0,300)
    w=wave.open(f'{A}/b{v}.wav','wb');w.setparams((1,2,sr,N,'NONE',''));w.writeframes((o*32767).astype('<i2').tobytes());w.close()
