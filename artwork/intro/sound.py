# the sound of the film: 15 s, made from sines and noise
import numpy as np, wave, sys
SR=48000; N=15*SR; t=np.arange(N)/SR; rng=np.random.default_rng(1); FL=131/30
L=np.zeros(N); Rr=np.zeros(N)
def put(x,at,pan=0,g=1):
    i=int(at*SR); x=x[:N-i]*g; L[i:i+len(x)]+=x*np.sqrt((1-pan)/2); Rr[i:i+len(x)]+=x*np.sqrt((1+pan)/2)
def T(d): return np.arange(int(d*SR))/SR
def band(d,f0,f1,q):          # noise whose pitch moves
    x=np.zeros(int(d*SR)); H=2048; w=np.hanning(H)
    for i in range(0,len(x)-H,H//2):
        f=f0*(f1/f0)**(i/len(x)); X=np.fft.rfft(rng.standard_normal(H)); fr=np.fft.rfftfreq(H,1/SR); X*=np.exp(-((fr-f)/(f*q))**2); x[i:i+H]+=np.fft.irfft(X)*w
    return x/np.abs(x).max()
# three ribbons go past, one after the other
for k,(a,p) in enumerate(((.15,-.8),(.75,.8),(1.4,-.4),(2.1,.6),(2.8,0))):
    d=1.5; x=T(d); put(band(d,260+60*k,1500+250*k,.35)*np.sin(np.pi*x/d)**3,a,p,.23)
# deep hum that rises to the flash
x=T(FL); f=55*2**(x/FL*1.0*(x/FL>.4)*(x/FL-.4)/.6); ph=2*np.pi*np.cumsum(f)/SR
put((np.sin(ph)+.5*np.sin(2.005*ph)+.25*np.sin(3.01*ph))*(x/FL)**1.8*np.minimum(1,(FL-x)*30),0,0,.34)
d=1.6; x=T(d); put(band(d,300,7000,.5)*(x/d)**3,FL-d,0,.3)
# each ribbon locks in place: a tick with a note
for a,f,p in ((95/30,392,-.4),(102/30,493.9,0),(109/30,587.3,.4)): x=T(1.2); put(np.sin(2*np.pi*f*x)*np.exp(-x*5)+.4*np.sin(4*np.pi*f*x)*np.exp(-x*9),a,p,.13)
# the flash: a soft drum
x=T(2.2); put(np.sin(2*np.pi*(48*x+3.2*(1-np.exp(-x*22))))*np.exp(-x*2.4),FL,0,.75)
x=T(2.5); put(band(2.5,5000,900,.9)*np.exp(-x*2.2),FL,0,.2)
# day: wide warm chords, G - D/F# - Em - C - G
def pad(notes,at,d,g):
    x=T(d); e=np.minimum(1,x/.5)*np.minimum(1,(d-x)/1.1)
    for n in notes:
        f=440*2**((n-69)/12)
        for det,p in ((-.0022,-.7),(0,0),(.0024,.7)):
            y=sum(np.sin(2*np.pi*f*(1+det)*h*x+h*p)/h**1.9 for h in (1,2,3,4,5)); put(y*e,at,p,g)
for k,c in enumerate(((43,55,62,67,71),(42,54,62,66,69),(40,52,59,67,71),(36,55,60,64,71),(43,55,62,67,74,79))): pad(c,FL+k*1.75,2.8 if k<4 else 15-FL-4*1.75,.042)
# bells as the name comes
for k,n in enumerate((79,83,86,91,90,86,83,86)):
    x=T(2.4); f=440*2**((n-69)/12); put((np.sin(2*np.pi*f*x+1.2*np.exp(-x*6)*np.sin(2*np.pi*f*3.5*x)))*np.exp(-x*2.6),FL+72/30+k*.107*1.6,(-1)**k*.5,.085)
for a,n in ((FL+196/30+13/30,67),(FL+196/30+24/30,74)): x=T(.5); f=440*2**((n-69)/12); put(np.sin(2*np.pi*f*x*(1+.04*np.exp(-x*30)))*np.exp(-x*9),a,.6,.16)   # Taupi
x=T(10); put(band(10,500,800,.6)*(.6+.4*np.sin(x*1.3))*np.minimum(1,x),FL,0,.045)      # wind
# a room
def room(x,seed):
    r=np.random.default_rng(seed); n=int(2.4*SR); h=r.standard_normal(n)*np.exp(-np.arange(n)/SR*2.6); h/=np.sqrt((h**2).sum()); M=N+n; return np.fft.irfft(np.fft.rfft(x,M)*np.fft.rfft(h,M),M)[:N]
o=np.stack([L+.28*room(L,2),Rr+.28*room(Rr,3)],1); o*=np.minimum(1,(15-t)/1.6)[:,None]; o=np.tanh(o*1.1); o*=.89/np.abs(o).max()
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o*32767).astype('<i2').tobytes()); w.close(); print('rms per s',[round(float(np.sqrt((o[i*SR:(i+1)*SR]**2).mean())),2) for i in range(15)])
