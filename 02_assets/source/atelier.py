"""米时 / MISHI. Original parametric studio primitives. Dimensions in millimetres."""
import bpy,math,random
from math import pi,sin,cos,atan2,acos,sqrt,radians,exp,sqrt,floor,tau
from mathutils import Vector as V, Matrix as M, Euler
S=.001
P=lambda t:V(t)*S
E=lambda t:Euler(tuple(radians(a)for a in t))
def lin(c):
    v=c/255
    return v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4
def col(s):
    if type(s)!=str:return s
    return tuple(lin(v)for v in bytes.fromhex(s.lstrip('#')))+(1.,)
def smooth(t):
    x=min(1,max(0,t))
    return x*x*(3-2*x)
def mix(a,b,t):
    return a+(b-a)*t
def lerp(a,b,t):
    return tuple(mix(x,y,t)for x,y in zip(a,b))
def node(nt,k,x,y,name=None):
    n=nt.nodes.new(k);n.location=(x,y)
    if name:n.label=n.name=name
    return n
def mat(key,c,rough=.34,metal=0.,coat=0.,coatrough=.16,**args):
    m=bpy.data.materials.new(key);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.location=(120,270);m.node_tree.nodes.get('Material Output').location=(480,260)
    m.diffuse_color=col(c)
    m.metallic=metal;m.roughness=rough
    for k,v in {'Base Color':col(c),'Roughness':rough,'Metallic':metal,'Coat Weight':coat,'Coat Roughness':coatrough,**args}.items():
        p.inputs[k].default_value=v
    return m,p
def noise(nt,scale,det,x=-690,y=100,name='Fine grain',pos=None):
    q=node(nt,'ShaderNodeTexNoise',x,y,name)
    q.inputs['Scale'].default_value=scale
    q.inputs['Detail'].default_value=det
    q.inputs['Roughness'].default_value=.55
    if pos is not None:nt.links.new(pos,q.inputs['Vector'])
    return q
def ramp(nt,parts,x=-410,y=100,name='Range'):
    r=node(nt,'ShaderNodeValToRGB',x,y,name)
    a=r.color_ramp.elements
    a[0].position=parts[0][0];a[0].color=col(parts[0][1])
    a[1].position=parts[-1][0];a[1].color=col(parts[-1][1])
    for t,v in parts[1:-1]:a.new(t).color=col(v)
    return r
def micro(m,scale,amp,d=.025,det=2,objectspace=False):
    nt=m.node_tree; p=nt.nodes.get('Principled BSDF')
    p0=node(nt,'ShaderNodeTexCoord',-1340,-460).outputs['Object']if objectspace else None
    n=noise(nt,scale,det,-1020,-420,'Micro relief',p0)
    b=node(nt,'ShaderNodeBump',-250,-430,'Microfinish')
    b.inputs['Strength'].default_value=amp;b.inputs['Distance'].default_value=d*S
    nt.links.new(n.outputs[0],b.inputs['Height'])
    nt.links.new(b.outputs[0],p.inputs['Normal'])
    return n
def shaded(m,p,pairs,z=True,scale=5):
    t=m.node_tree
    coords=node(t,'ShaderNodeTexCoord',-1120,240)
    if z:
        n=node(t,'ShaderNodeSeparateXYZ',-830,300,'Vertical axis')
        t.links.new(coords.outputs[0],n.inputs[0])
        source=n.outputs['Z']
    else:source=noise(t,scale,4,-830,260,'Variation',coords.outputs[0]).outputs[0]
    co=ramp(t,pairs,-560,280,'Kiln colour')
    t.links.new(source,co.inputs['Fac']);t.links.new(co.outputs['Color'],p.inputs['Base Color'])
def collection(title,parent=None):
    c=bpy.data.collections.new(title)
    (parent or bpy.context.scene.collection).children.link(c)
    return c
def object_(g,title,data=None,pos=(0,0,0),angles=None,parent=None):
    z=bpy.data.objects.new(title,data)
    if g is not None:g.objects.link(z)
    if parent is not None:z.parent=parent
    z.location=P(pos)
    if angles:z.rotation_euler=E(angles)
    if not data:z.empty_display_type='CIRCLE';z.empty_display_size=.013
    return z
def finish(m,material):
    if material:m.materials.append(bpy.data.materials[material] if type(material)==str else material)
    return m
def polys(title,verts,faces,material=None,sm=True,crease=None):
    m=bpy.data.meshes.new(title)
    m.from_pydata([tuple(w*S for w in v) for v in verts],[],faces)
    m.update()
    finish(m,material)
    if sm:
        m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
        if crease is not None:
            for i in crease:m.polygons[i].use_smooth=False
    return m
def soup(g,name,v,f,material=None,pos=(0,0,0),angles=None,parent=None,sm=True,crease=None):
    return object_(g,name,polys(name,v,f,material,sm,crease),pos,angles,parent)
def bevel(o,d,segments=4):
    if d:
        b=o.modifiers.new('Machined edge','BEVEL')
        b.width=d*S;b.segments=segments;b.limit_method='ANGLE';b.angle_limit=radians(20);b.harden_normals=True
        n=o.modifiers.new('Face weighting','WEIGHTED_NORMAL');n.keep_sharp=True
    return o
def box(g,n,mat,pos,dims,b=0,rot=None,par=None,seg=4):
    x,y,z=[v/2 for v in dims]
    v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    return bevel(soup(g,n,v,f,mat,pos,rot,par,bool(b)),b,seg)
def spun(name,profile,material=None,count=128,loop=False):
    # Follow outside wall up. Radius zero closes to a single vertex.
    v,f=[],[]; rings=[]
    for r,z in profile:
        start=len(v)
        if r==0:
            rings.append([start]*count);v.append((0.,0.,z))
        else:
            rings.append(list(range(start,start+count)))
            v.extend((r*sin(tau*j/count),-r*cos(tau*j/count),z) for j in range(count))
    for i in range(len(rings)-(not loop)):
        a=rings[i];b=rings[(i+1)%len(rings)]
        for j in range(count):
            face=tuple(dict.fromkeys((a[j-1],a[j],b[j],b[j-1])))
            if len(face)>2:f.append(face)
    return polys(name,v,f,material)
def lathe(g,n,mat,profile,pos=(0,0,0),rot=None,par=None,num=160,loop=False):
    return object_(g,n,spun(n,profile,mat,num,loop),pos,rot,par)
def ring(g,n,mat,R,z,r,par=None,loc=(0,0),rot=None,num=160,sides=12):
    profile=[(R+r*cos(i*tau/sides),r*sin(i*tau/sides))for i in range(sides)]
    return lathe(g,n,mat,profile,(*loc,z),rot,par,num,True)
def ellMesh(name,dim,mat,steps=24,bands=14):
    profile=[(sin(i*pi/bands)if 0<i<bands else 0,-cos(i*pi/bands))for i in range(bands+1)]
    m=spun(name,profile,mat,steps)
    m.transform(M.Diagonal((*dim,1)))
    return m
def ell(g,n,mat,pos,radii,rot=None,par=None,steps=24,bands=14):
    return object_(g,n,ellMesh(n,radii,mat,steps,bands),pos,rot,par)
def tube(g,n,mat,path,r,par=None,loop=False,bezier=False,sides=3):
    d=bpy.data.curves.new(n,'CURVE');d.dimensions='3D'
    d.resolution_u=12;d.bevel_resolution=sides;d.bevel_depth=r*S;d.use_fill_caps=True
    p=d.splines.new('BEZIER' if bezier else 'POLY')
    pts=p.bezier_points if bezier else p.points;pts.add(len(path)-1)
    for src,v in zip(path,pts):
        if bezier:
            v.co=P(src[:3]);v.handle_left_type='AUTO';v.handle_right_type='AUTO'
        else:v.co=(*P(src[:3]),1)
        if len(src)>3:v.radius=src[3]
    p.use_cyclic_u=loop;finish(d,mat)
    return object_(g,n,d,parent=par)
def pillmesh(name,w,h,d,mat,bvel=.4,count=16,rad=None):
    # Extruded rounded rectangle along +Z. Rounded vertical walls.
    rad=rad if rad is not None else min(w,h)*.5
    base_r=min(w/2,h/2,rad)
    b=min(bvel,.96*base_r,.49*d)
    bands=[(b,-d/2)]
    if b>0:
        bands.extend((b*(1.-cos(t)), -d/2+b*(1+sin(t)))for t in [-pi*.337,-pi/6,0.])
        bands.extend((b*(1.-cos(t)),  d/2-b*(1-sin(t)))for t in [0.,pi/6,pi*.337,pi/2])
    else:bands.append((b,d/2))
    path=[]
    for i,(cx,cy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        a,bx=cx*(w/2-base_r),cy*(h/2-base_r)
        for j in range(count+1):
            k=(i+j/count)*pi/2
            if j==0 and ((not a and i%2==1)or(not bx and i%2==0)):continue
            path.append((a,bx,k))
    # Center caps use a fan on flat parts, with a thin rounding support ring.
    v=[];f=[]
    for dr,z in bands:
        for a,bx,k in path:
            x,y=a+(base_r-dr)*cos(k),bx+(base_r-dr)*sin(k)
            v.append((x,y,z))
    N=len(path)
    for j in range(len(bands)-1):
        for i in range(N):
            m=j*N+i;n=j*N+(i+1)%N
            f.append((m,n,n+N,m+N))
    f.extend([tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))])
    return polys(name,v,f,mat,True,[-1,-2])
def pill(g,n,mat,pos,size,b=.32,rot=None,par=None,rad=None):
    w,h,d=size
    return object_(g,n,pillmesh(n,w,h,d,mat,b,rad=rad),pos,rot,par)
def as_keys(ob,mode='LINEAR'):
    if not ob.animation_data or not ob.animation_data.action:return
    for f in ob.animation_data.action.fcurves:
        for x in f.keyframe_points:
            x.interpolation=mode
            if mode=='BEZIER':x.handle_left_type=x.handle_right_type='AUTO_CLAMPED'
def gn(o,name,source=None):
    mod=o.modifiers.new(name,'NODES')
    g=bpy.data.node_groups.new(name,'GeometryNodeTree');mod.node_group=g
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    a=node(g,'NodeGroupInput',-850,150)
    b=node(g,'NodeGroupOutput',640,150)
    return g,a,b

