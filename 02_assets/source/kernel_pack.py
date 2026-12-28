"""Rebuild the fixed grain placement. Optional tool, Python 3.10+, NumPy and SciPy.
Three offset strata of soft capsules. Repulsion is evaluated on their centre lines.
The saved nominal dimensions in mm feed native Blender instances.
"""
import numpy as np
from scipy.spatial import cKDTree
from pathlib import Path
import sys
SALT=174203
def generate():
    rng=np.random.default_rng(SALT)
    sets=[]
    for layer,n in enumerate((1710,1840,1560)):
        a=np.arange(n)*np.pi*(np.sqrt(5)-1)+2*layer
        rho=np.sqrt((np.arange(n)+.5)/n)*114.1
        x=rho*np.cos(a)+rng.normal(0,.88,n)
        y=rho*np.sin(a)+rng.normal(0,.88,n)
        z=152.9-11.2*(rho/115.)**2.25+.60*np.sin(.201*x+.136*y)+.43*np.sin(.39*y-.13*x)+.29*np.cos(.39*x+1.)+.31*np.sin(.099*y-.076*x)*np.cos(.128*x)
        z=z-2.53*layer+rng.normal(0,.54,n)
        yaw=rng.uniform(-np.pi,np.pi,n)+np.sin(.078*x-.056*y)*.8
        roll=rng.uniform(-.72,.79,n)
        pitch=np.clip(rng.normal(0,.296,n),-.82,.82)
        std=np.clip(rng.normal(0,1.,n),-2,2)
        length=np.clip(6.68+std*.64,5.31,8.3)
        width=3.02+std*.094+rng.uniform(-.33,.33,n)
        height=width*rng.uniform(.792,1.017,n)
        tpl=rng.integers(0,9,n)
        sets.append(np.column_stack([x,y,z,roll,pitch,yaw,length,width,height,tpl]))
    table=np.concatenate(sets,axis=0)
    pos=table[:,:3].copy()
    roll,pitch,yaw=table[:,3:6].T
    lengths,widths,heights=table[:,6:9].T
    # Ellipsoid supports are approximated by a short line with rounded ends.
    arm=np.stack([np.cos(yaw)*np.cos(pitch),np.sin(yaw)*np.cos(pitch),-np.sin(pitch)],axis=1)*((lengths-widths)*.446)[:,None]
    radii=(widths+heights)*.229
    for j in range(74):
        if j%4==0:
            tree=cKDTree(pos)
            a,b=tree.query_pairs(7.54,output_type='ndarray').T
        # Adjacent centre line samples share displacements. The taper preserves a
        # tightly packed surface without rigidly placing every grain in a row.
        restrict=(np.sum((pos[a]-pos[b])**2,axis=1)<((lengths[a]+lengths[b])*.51+.08)**2)
        i=a[restrict];k=b[restrict]
        u=arm[i];v=arm[k];d=pos[i]-pos[k]
        sq=lambda m:np.einsum('ij,ij->i',m,m)
        dot=lambda m,n:np.einsum('ij,ij->i',m,n)
        uu=sq(u);vv=sq(v);uv=dot(u,v);ud=dot(u,d);vd=dot(v,d)
        cc=np.maximum(uu*vv-uv**2,1e-9)
        f=np.clip((uv*vd-ud*vv)/cc,-1,1)
        h=np.clip((uv*f+vd)/vv,-1,1)
        f=np.clip((uv*h-ud)/uu,-1,1)
        tmp=d+u*f[:,None]-v*h[:,None]
        dist=np.sqrt(sq(tmp)+1e-12)
        need=(radii[i]+radii[k])*(.94+.06*min(1,j/23))
        power=np.maximum(0,(need-dist)/dist)*(.32 if j<46 else .24)
        move=tmp*power[:,None]
        delta=np.zeros_like(pos)
        for axis in range(3):
            delta[:,axis]=np.bincount(i,weights=move[:,axis],minlength=len(pos))-np.bincount(k,weights=move[:,axis],minlength=len(pos))
        pos+=np.clip(delta,-.48,.48)
        pos[:,2]+=.011*(table[:,2]-pos[:,2])
        rho=np.linalg.norm(pos[:,:2],axis=1)
        outer=114.97-np.abs(np.sum(pos[:,:2]*arm[:,:2],axis=1)/np.maximum(rho,.01))
        pos[:,:2]*=np.minimum(1,outer/np.maximum(rho,.1))[:,None]
        top=154.5-8.3*(rho/115.)**2
        pos[:,2]=np.clip(pos[:,2],129.,top-abs(arm[:,2]))
    table[:,:3]=pos
    print('Rows',len(pos),'z span',np.round([pos[:,2].min(),pos[:,2].max()],3),'mean residual',round(float(np.maximum(0,need-dist).mean()),4))
    return table
if __name__=='__main__':
    out=Path(sys.argv[1])if len(sys.argv)>1 else Path(__file__).with_name('kernels.csv')
    if out.exists():raise SystemExit('Choose a new output filename')
    np.savetxt(out,generate(),delimiter=',',fmt=['%.5f']*9+['%i'],header='x_mm,y_mm,z_mm,roll_rad,pitch_rad,yaw_rad,length_mm,width_mm,height_mm,form')

