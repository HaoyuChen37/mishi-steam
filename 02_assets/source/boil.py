"""米时 • warm plumes. Lagrangian tracer bake, not a fluid grid.
World position and radius in mm. Each live slot persists across frames.
Use Python + NumPy to regenerate, or the NumPy that ships with Blender.
"""
import numpy as np
from pathlib import Path
from math import sin,cos,pi,exp,radians,sqrt
import json,sys,hashlib
SEED=942708
FPS=24
LIFE=53
DT=1/(FPS*3)
COUNT=64
SLOTS=COUNT*LIFE
PARAMETERS={'model':'Lagrangian tracers • viscous drag, heated rise, seeded curl, dissipating radius','fps':FPS,'lifetime_frames_max':LIFE,'integration_substeps':3,'seed':SEED,'slots':SLOTS,'slots_per_tick':COUNT,'axis_order':'frames, particle slot, [x, y, z, radius]','units':'mm','inactive':'exact radius 0','gravity_m_s2':9.81,'lift_m_s2':.603,'drag_xy_s':3.1,'drag_z_s':3.8,'opening_starts_global':194,'initial_seeding_global':205,'last_source_global':654}
def smooth(t):
    a=np.clip(t,0.,1.)
    return a*a*(3.-2.*a)
def cap(t):
    if t<194:return 0.
    if t<241:return 13.4*((t-193)/47)**1.72
    k=(t-241)/64
    if k<1:return 13.4+(98.2-13.4)*smooth(k)+(64*13.4*1.72/47)*k*(1-k)**2
    if t<361:return 97.4+.8*cos(10.3*(k-1))*exp(-6.8*(k-1))
    return 97.4
def flow():
    rng=np.random.default_rng(SEED)
    a=np.zeros((SLOTS,3));v=a.copy()
    birth=np.full(SLOTS,-400,dtype=np.int32);shape=np.zeros(SLOTS);branch=np.zeros(SLOTS);offset=np.zeros(SLOTS);life=np.zeros(SLOTS)
    cache=np.zeros((720,SLOTS,4),np.float32)
    for t in range(205,721):
        # The two lips feed the first puffs. With the cap clear, new filaments
        # rise from two hot spots in the rice bed. Other slots expire in place.
        for j in range(COUNT if t<=654 else 0):
            i=(t%LIFE)*COUNT+j
            side=1. if j%2 else -1.
            stamp=(t+rng.uniform(-.48,.48))/FPS
            phase=stamp*5.1+side*2.1
            e=2*pi*(j//2)/(COUNT/2)+stamp*3.39
            theta=radians(cap(t))
            if t<=240 or (t<=252 and j<22):
                if t<209 and side>0:continue
                # Outlet is outside the lip. Centre moves with the opening.
                x=side*(9+6*sin(phase*1.32))+3.8*cos(e)-4.7+sin(phase)*3.4
                y=-141.7+rng.uniform(-.45,.4)
                z=168.74+min(3.3,61*sin(theta))+rng.uniform(-.2,.24)
                a[i]=(x,y,z)
                v[i]=(side*(15+17*cos(phase))+10*cos(e),-101+14*sin(e)+11*side,6+4*sin(e)+min(21,72*sin(theta))+2.*side)
                r=3.53+1.04*sin(phase*.61)**2-.25*side
                life[i]=rng.uniform(30.,42.)
            else:
                # Offset sources leave the centre unobscured in the macro insert.
                reach=smooth((t-352)/70)*(1.-smooth((t-566)/51))
                x=side*(29+reach*19)+9.5*cos(phase)+8.1*cos(e)+4.3*cos(2*phase+e)
                y=(15 if side==1 else -36)+14*sin(phase*.7)+6.7*sin(e)+18*reach
                z=151.73+rng.uniform(.1,1.9)
                a[i]=(x,y,z)
                v[i]=(side*(5.4+9.6*cos(phase))+7*cos(e),-16+14*sin(phase)+7*sin(e),68+19*cos(e))
                r=4.52+1.04*cos(phase*.72)+.22*side
                r*=1.-.48*reach
                life[i]=rng.uniform(34.,52.)
            v[i]+=rng.normal(0,2.32,3)
            birth[i]=t;branch[i]=side;offset[i]=e
            shape[i]=r*rng.uniform(.77,1.21)
        age=t-birth
        indices=np.nonzero((age>=0)&(age<life))[0]
        if not len(indices):continue
        u=age[indices]/life[indices]
        side=branch[indices];bias=offset[indices]
        p=a[indices];speed=v[indices]
        for sub in range(3):
            time=(t+sub/3)/FPS
            x,y,z=p.T
            # A meandering convective roll with smaller turbulent filaments.
            h=(z-150)/100.
            axis=4.3*h-time*2.17+side*.82
            flow_x=side*13+(68.+u*25)*np.sin(axis)+58*np.cos(.082*y-time*2.7)+23*np.sin(.146*z-time*4.3+bias)
            flow_y=-17.+62*np.cos(axis*.91+.045*x)+48*np.sin(.075*z-time*3.46+side)+20*np.cos(.18*y+time*4.84+bias)
            flow_z=22*np.sin(.052*x+.071*y+3.12*time)+13*np.cos(axis)
            heat=(1.-.56*u**2)
            speed[:,0]+=DT*3.1*(flow_x-speed[:,0])
            speed[:,1]+=DT*3.1*(flow_y-speed[:,1])
            speed[:,2]+=DT*(603*heat+3.8*(flow_z-speed[:,2]))
            p+=speed*DT
        a[indices]=p;v[indices]=speed
        rad=shape[indices]*(.64+.89*smooth(u*2.49))*(1.-smooth((u-.392)/.608))*smooth((age[indices]+1.)/4.7)
        # Prevent a plume from crossing the underside during the lift.
        theta=radians(cap(t));y=p[:,1]-158.;z=p[:,2]-175.
        local_z=y*np.sin(theta)+z*np.cos(theta)
        local_y=y*np.cos(theta)-z*np.sin(theta)
        rr=np.sqrt(p[:,0]**2+(local_y+158.)**2)
        allowed=np.maximum(rr-141.,-14.2-local_z)
        rad=np.minimum(rad,np.maximum(0.,allowed-.44))
        rad*=smooth((t-204)/5.)
        live=rad>.62
        cache[t-1,indices[live],:3]=p[live]
        cache[t-1,indices[live],3]=rad[live]
    return cache
def bake(out):
    out.mkdir(parents=True,exist_ok=False)
    rows=flow()
    totals=[]
    for i in range(6):
        take=rows[i*120:(i+1)*120]
        np.savez_compressed(out/('mist_S%02d.npz'%(i+1)),xyzr=take)
        alive=(take[:,:,3]>0.).sum(axis=1)
        totals.append({'shot':i+1,'sha256_float32_le':hashlib.sha256(take.astype('<f4').tobytes()).hexdigest(),'active':alive.tolist()})
        print(i+1,int(alive.min()),int(alive.max()),'live frames',int((alive>0).sum()))
    (out/'mist.json').write_text(json.dumps(dict(PARAMETERS,shots=totals),indent=2,ensure_ascii=False)+'\n',encoding='utf8')
if __name__=='__main__':
    bake(Path(sys.argv[1]) if len(sys.argv)>1 else Path('new_particle_bake'))
