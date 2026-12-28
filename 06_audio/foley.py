"""MISHI • original stereo foley, no samples or music.
Generate a fresh mix folder with Python 3.10+, NumPy and SciPy.
"""
import sys, wave, math, csv
from pathlib import Path
import numpy as np
from scipy import signal
RATE=48000
FPS=24
N=RATE*30
SEED=48270213
def produce(dest):
    dest.mkdir(parents=True,exist_ok=False)
    rng=np.random.default_rng(SEED)
    bus=np.zeros((N,2))
    sheet=[]
    def at(i,f):return ((i-1)*120+f-1)/FPS
    def time(s):return np.arange(round(s*RATE))/RATE
    def curve(t,values):
        x,y=zip(*values)
        return np.interp(t,x,y)
    def cue(s,name,duration):
        frm=max(0,int(round(s*FPS)))
        sheet.append((round(s*RATE),f'{s:.6f}',1+frm//120,1+frm%120,name,f'{duration:.4f}'))
    def filter_(a,lo,hi,order=3):
        z=signal.butter(order,[lo,hi],fs=RATE,btype='bandpass',output='sos')
        return signal.sosfilt(z,a)
    def noise(t,lo,hi):
        y=filter_(rng.normal(0.,1.,len(t)),lo,hi)
        return y/max(1.e-7,np.sqrt(np.mean(y*y)))
    def place(s,x,pan=0):
        a=int(round(s*RATE));b=min(a+len(x),N)
        assert a>=0 and b>a
        w=np.clip(((np.asarray(pan)+1.)*math.pi/4),.0,math.pi/2)
        bus[a:b,0]+=(x*np.cos(w))[:b-a]
        bus[a:b,1]+=(x*np.sin(w))[:b-a]
    def airy(s,length,range_,shape,level,p=0,roughness=.12):
        t=time(length)
        a=curve(t,shape)
        # Turbulence with both broad common pressure and small uncorrelated details.
        fluctuations=np.clip(noise(t,1.2,8.6)*roughness*.59+.99,.1,1.73)
        x=level*a*fluctuations
        lo,hi=range_
        place(s,x*noise(t,lo,hi)*.86,p)
        for side in (-1,1):
            place(s,x*noise(t,lo,hi)*.28,p+side*.67)
    def contact(s,body,amp,tail=1.,p=0,mark=None):
        # A strike combines a short membrane impulse and inharmonic shell modes.
        kind={
         'iron':((508,1623,2894,5040,6941),(.50,.69,.4,.31,.16),(.032,.047,.039,.021,.013),(.0018,1120,9264)),
         'rubber':((101,176,311,573),(.79,.61,.44,.18),(.043,.024,.02,.011),(.004,108,1270)),
         'bowl':((321,718,1409,2370,3783),(.75,.41,.28,.18,.14),(.068,.046,.048,.032,.027),(.004,430,4530)),
         'switch':((269,626,975,2511,4036),(.81,.48,.31,.18,.22),(.019,.015,.011,.01,.007),(.0013,820,5520))}[body]
        t=time(.487*tail)
        bend=rng.uniform(.966,1.033)
        x=np.zeros(len(t))
        for f,amount,tau in zip(*kind[:3]):
            x+=amount*np.exp(-t/(tau*tail))*np.sin(2*np.pi*f*t*bend+rng.uniform(.03,.44))
        dt,lo,hi=kind[-1]
        x+=.81*noise(t,lo,hi)*np.exp(-t/(dt*tail))
        x*=amp*(1-np.exp(-t/.00029))
        place(s,x,p)
        if mark:cue(s,mark,.25*tail)
    def pearl(s,gain,p,freq,tempo=1.):
        t=time(.107*tempo)
        z=t/(tempo*.0106)
        phase=2*np.pi*freq*(t-.0029*tempo*(1.-np.exp(-z*1.14)))
        y=(1.-np.exp(-z*7.5))*np.exp(-z)
        x=y*(np.sin(phase)+.34*np.sin(phase*1.817+.73)+.16*noise(t,1380,7230))
        place(s,x*gain,p)
    def boil(a,b,number,scale,name):
        for s in rng.uniform(a,b,number):
            gain=rng.uniform(.18,1.1)**2
            p=rng.uniform(-.63,.51)
            size=rng.uniform(.64,1.4)
            if a>18.:
                # Small escaping air pockets decay sooner than the free water.
                pearl(s,.54*scale*gain,p,1530/size,size*.41)
                u=time(.032)
                place(s,.24*scale*gain*noise(u,1875,6400)*np.exp(-u/.0047)*(1.-np.exp(-u/.00056)),p)
            else:pearl(s,scale*gain,p,1422/size,size*.8)
            if rng.random()>.57:pearl(s+rng.uniform(.012,.04),scale*gain*.29,p,2434/size,.41*size)
        cue(a,name,b-a)
    # Almost still air, with a low induction motor under the closed lid.
    airy(0,30,(93,670),[(0,0.),(.91,1.),(7,.86),(15,.8),(25,.85),(28.7,.5),(30,0.)],.0065,.05)
    airy(0,30,(670,4810),[(0,0.),(1,.72),(4,.96),(13,.77),(26,.87),(28.82,.58),(30,0.)],.00186,-.18)
    t=time(5.1)
    hum=noise(t,92,118)*.008+noise(t,192,232)*.0035
    hum*=curve(t,[(0,0.),(.34,.72),(2.92,1.),(3.25,.84),(3.9,.12),(4.4,0.)])
    place(0,hum,.16)
    cue(0,'Quiet kitchen air',30.)
    cue(0,'Induction motor settling',4.4)
    airy(.03,4.57,(198,1127),[(0.,0.),(.47,.68),(1.81,1.),(3.64,.8),(4.57,0.)],.013,.2,.14)
    boil(.23,3.2,68,.027,'Last bubbles under the cap')
    contact(at(1,25),'switch',.047,.81,.22,'Timer reaches zero')
    contact(at(1,25)+.026,'rubber',.018,.87,.22)
    contact(at(1,77),'switch',.123,1.,.12,'Heater relay opens')
    contact(at(1,77)+.021,'iron',.029,.79,.11)
    contact(at(1,78)+.022,'rubber',.11,1.3,.07)
    contact(at(1,93),'bowl',.04,.95,-.04,'Glaze settles')
    # Travel, double detent, release, initial pressure equalisation.
    airy(at(2,20),1.1,(320,2320),[(0.,0.),(.29,.49),(.75,.75),(.91,1.),(1.10,0.)],.013,.02,.15)
    cue(at(2,20),'Glazed key descends',1.1)
    contact(at(2,45),'rubber',.165,1.09,-.03,'Pad takes up travel')
    contact(at(2,45)+.009,'switch',.082,.89,-.03)
    airy(at(2,43),.71,(652,5390),[(0.,0.),(.18,.49),(.57,1.),(.71,0.)],.012,-.06,.21)
    cue(at(2,43),'Sliding bolt',.71)
    contact(at(2,57),'iron',.081,.93,-.06)
    contact(at(2,59),'switch',.178,1.34,-.02,'Latch clears')
    contact(at(2,59)+.012,'iron',.074,.72,.01)
    contact(at(2,60)+.012,'bowl',.096,1.,.036)
    contact(at(2,74),'rubber',.123,1.21,.05,'Gasket separates')
    contact(at(2,74)+.003,'bowl',.091,.79,.12)
    airy(at(2,73),.57,(152,1231),[(0.,0.),(.093,1.),(.424,.23),(.57,0.)],.038,.02,.16)
    contact(at(2,93),'switch',.058,.69,-.013,'Key returns')
    # Two related pressure streams. Keep the treble soft enough for headphones.
    start=at(2,87)
    airy(start,6.72,(690,3560),[(0,0.),(.24,.56),(.52,1.),(1.29,.63),(1.58,.67),(2.74,.42),(3.84,.38),(5.06,.23),(6.72,0.)],.041,-.086,.18)
    airy(start+.07,5.5,(1740,7940),[(0.,0.),(.26,1.),(.56,.86),(1.36,.7),(2.7,.41),(3.82,.31),(5.5,0.)],.018,.123,.14)
    cue(start,'Two steam streams',6.72)
    airy(at(2,78),3.94,(104,601),[(0.,0.),(.95,.42),(1.85,.82),(2.74,1.),(3.35,.54),(3.94,0.)],.027,.12,.13)
    cue(at(2,78),'Hinge damper moving',3.94)
    contact(at(3,64),'rubber',.169,1.36,.277,'Travel stop')
    contact(at(3,65),'bowl',.112,1.23,.29,'Settling against stop')
    contact(at(3,66)+.013,'iron',.046,.84,.27)
    contact(at(3,78),'rubber',.049,1.13,.23)
    # Small surface noises. No detached droplet hit is implied in the macro shot.
    airy(12.1,16.82,(570,3701),[(0.,0.),(2,.63),(4.3,.46),(7.2,.37),(9.1,.85),(12.07,.93),(14.42,.59),(16.82,0.)],.009,.02,.19)
    boil(13.46,14.96,14,.043,'Condensation begins to collect')
    pearl(at(4,15),.066,-.17,1337,1.21)
    pearl(at(4,37),.063,-.04,1648,.88)
    pearl(at(4,48),.079,.04,971,1.32)
    pearl(at(4,49)+.016,.05,.08,1784,.94)
    cue(at(4,15),'Drops gathering and sliding',1.58)
    airy(15.6,2.57,(830,3610),[(0,0.),(.45,.31),(1.36,.69),(1.69,.83),(2.57,0.)],.012,-.09,.18)
    boil(18.85,24.74,120,.041,'Surface moisture and escaping air')
    airy(19.67,5.72,(191,999),[(0,0.),(.91,.43),(2.48,.76),(3.87,.61),(5.72,0.)],.015,-.2,.21)
    boil(25.04,27.31,17,.029,'Last moisture')
    airy(24.83,3.9,(130,923),[(0,0.),(.75,.54),(1.5,.76),(2.25,.52),(3.9,0.)],.022,.15,.12)
    # A very short room. Decorrelate the return without changing the foley timing.
    mid=bus.mean(1)
    for side in range(2):
        irt=time(.37)
        ir=filter_(rng.normal(size=len(irt)),216,4600)
        ir*=np.exp(-irt/.063)*np.minimum(1.,np.maximum(0.,(irt-.013)/.018))
        ir*=.15/np.linalg.norm(ir)
        for j,amp in [(9,.14),(22,.096),(35,.072),(57,.041)]:
            ir[round((j+side*.9)*RATE/1000)]+=amp
        bus[:,side]+=signal.fftconvolve(mid,ir,mode='full')[:N]
    bus[:]=signal.sosfilt(signal.butter(2,43,fs=RATE,btype='highpass',output='sos'),bus,axis=0)
    ramp=int(.25*RATE)
    bus[:ramp]*=np.linspace(0,1,ramp)[:,None];bus[-ramp:]*=np.linspace(1,0,ramp)[:,None]
    # Soft guard for rare metal transients. No limiter with a look-ahead delay.
    out=.88*np.tanh(bus*4.21/.88)
    pcm=np.rint(out*8388607).astype('<i4')
    abc=pcm.reshape(-1).view('u1').reshape(-1,4)[:,:3].tobytes()
    with wave.open(str(dest/'Mishi_Foley.wav'),'wb')as w:
        w.setnchannels(2);w.setsampwidth(3);w.setframerate(RATE);w.writeframes(abc)
    with (dest/'cues.csv').open('x',newline='',encoding='utf8')as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['sample_0','time_s','shot','near_frame_1','event','duration_s'])
        writer.writerows(sorted(sheet))
    print('48k / stereo / 24bit',len(out),'peak dBFS %.2f'%(20*np.log10(np.abs(out).max())),'RMS %.2f'%(20*np.log10(np.sqrt(np.mean(out**2)))),'events',len(sheet))
if __name__=='__main__':
    produce(Path(sys.argv[1])if len(sys.argv)>1 else Path('new_mishi_mix'))
