"""MISHI / convert baked particles to a native, editable density field.
The first half of each shape key stores positions in metres. The second
half is a parallel bank of radii encoded on X in metres, with Z zero.
"""
from atelier import *
import numpy as np, json,hashlib
from pathlib import Path
BASE=Path(__file__).resolve().parent
FOLDER=BASE.parents[1]/'03_cache'
def volume(shot):
    m=bpy.data.materials.new('Steam | edge scatter')
    m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();link=nt.links.new
    out=node(nt,'ShaderNodeOutputMaterial',710,110,'Water vapour')
    q=node(nt,'ShaderNodeVolumePrincipled',348,159,'Dawn • scattered condensation')
    q.inputs['Color'].default_value=col('f3fbff')
    q.inputs['Density Attribute'].default_value=''
    q.inputs['Anisotropy'].default_value=.28
    q.inputs['Emission Color'].default_value=col('f3fdff')
    volume=node(nt,'ShaderNodeVolumeInfo',-960,244,'Voxel density')
    coords=node(nt,'ShaderNodeNewGeometry',-1420,-262,'World position')
    mapping=node(nt,'ShaderNodeVectorMath',-1170,-230,'Rising fine detail');mapping.operation='ADD'
    link(coords.outputs['Position'],mapping.inputs[0])
    for t in [1,120]:
        v=mapping.inputs[1]
        v.default_value=(0.,0.,-.112*((shot-1)*120+t-1)/24.)
        v.keyframe_insert('default_value',frame=t)
    as_keys(nt)
    n=noise(nt,39.,2.7,-926,-211,'Tendrils',mapping.outputs['Vector'])
    n.inputs['Distortion'].default_value=.31;n.inputs['Roughness'].default_value=.59
    field=ramp(nt,[(.26,'111111'),(.51,'bababa'),(.71,'ffffff')],-647,-183,'Micro eddies')
    link(n.outputs[0],field.inputs[0])
    factor=node(nt,'ShaderNodeMath',-337,221,'Vapour');factor.operation='MULTIPLY'
    link(volume.outputs['Density'],factor.inputs[0]);link(field.outputs[0],factor.inputs[1])
    # Thin the cool fringe continuously in height as the droplets evaporate.
    sep=node(nt,'ShaderNodeSeparateXYZ',-1104,568,'Altitude')
    link(coords.outputs['Position'],sep.inputs[0])
    fade=node(nt,'ShaderNodeMapRange',-695,589,'Cool fringe')
    fade.interpolation_type='SMOOTHERSTEP'
    for name,value in [('From Min',.271),('From Max',.403),('To Min',1.),('To Max',.022)]:
        fade.inputs[name].default_value=value
    link(sep.outputs['Z'],fade.inputs['Value'])
    weighted=node(nt,'ShaderNodeMath',-293,482,'Dissipate');weighted.operation='MULTIPLY'
    link(factor.outputs[0],weighted.inputs[0]);link(fade.outputs['Result'],weighted.inputs[1])
    for j,(slot,amount) in enumerate([('Density',[0,6.2,6.3,2.5,6.2,6.7][shot-1]),('Emission Strength',[0,33.,17.8,5.1,32.,18.3][shot-1])]):
        a=node(nt,'ShaderNodeMath',-39,230-j*217,slot+' gain');a.operation='MULTIPLY'
        a.inputs[1].default_value=amount
        link(weighted.outputs[0],a.inputs[0]);link(a.outputs[0],q.inputs[slot])
    link(q.outputs[0],out.inputs['Volume'])
    return m
def knots(o,data):
    n=data.shape[1]
    # Shape key positions are in metres. The cache contains no drivers or executable expressions.
    for t,row in enumerate(data,1):
        a=np.zeros((2*n,3),np.float32)
        a[:n]=row[:,:3]*S
        a[n:,0]=row[:,3]*S
        key=o.shape_key_add(name='S • %03d'%t,from_mix=False)
        if t==1:o.data.shape_keys.use_relative=False
        key.data.foreach_set('co',a.ravel())
        key.interpolation='KEY_LINEAR'
    keys=o.data.shape_keys;keys.name='Baked steam | 120 states'
    assert abs(keys.key_blocks[-1].frame-1190)<.001
    for t in [1,120]:
        keys.eval_time=10.*(t-1)
        keys.keyframe_insert('eval_time',frame=t)
    as_keys(keys)
def density(o,material,n,shot):
    g,a,b=gn(o,'Mishi | Tracer density')
    a.location=(-1470,399);b.location=(1015,231)
    link=g.links.new
    idx=node(g,'GeometryNodeInputIndex',-1480,-334)
    plus=node(g,'ShaderNodeMath',-1260,-325,'Second bank');plus.operation='ADD';plus.inputs[1].default_value=n
    link(idx.outputs[0],plus.inputs[0])
    pos=node(g,'GeometryNodeInputPosition',-1472,-28)
    sep=node(g,'ShaderNodeSeparateXYZ',-1264,-37,'Packed radius')
    link(pos.outputs[0],sep.inputs[0])
    rd=node(g,'GeometryNodeSampleIndex',-980,59,'Look up matching radius')
    rd.data_type='FLOAT';rd.domain='POINT';rd.clamp=False
    link(a.outputs[0],rd.inputs['Geometry']);link(sep.outputs['X'],rd.inputs['Value']);link(plus.outputs[0],rd.inputs['Index'])
    alive=node(g,'ShaderNodeMath',-692,-18,'Skip empty slots');alive.operation='GREATER_THAN'
    link(rd.outputs['Value'],alive.inputs[0]);alive.inputs[1].default_value=.0003
    pts=node(g,'GeometryNodeMeshToPoints',-346,333,'Tracers');pts.mode='VERTICES'
    link(a.outputs[0],pts.inputs['Mesh']);link(alive.outputs[0],pts.inputs['Selection'])
    link(rd.outputs['Value'],pts.inputs['Radius'])
    box=node(g,'GeometryNodePointsToVolume',184,332,'Baked mist to fog')
    box.resolution_mode='VOXEL_SIZE';box.inputs['Voxel Size'].default_value=.00107 if shot==2 else .00138
    box.inputs['Density'].default_value=.25
    rad=node(g,'GeometryNodeInputRadius',-79,30,'Advected kernel radius')
    link(pts.outputs[0],box.inputs['Points']);link(rad.outputs[0],box.inputs['Radius'])
    surface=node(g,'GeometryNodeSetMaterial',657,293,'Edge light')
    surface.inputs['Material'].default_value=material
    link(box.outputs[0],surface.inputs[0]);link(surface.outputs[0],b.inputs[0])
def add(s,root,shot):
    folder=FOLDER
    data=np.load(folder/('mist_S%02d.npz'%shot),allow_pickle=False)['xyzr']
    config=json.loads((folder/'mist.json').read_text(encoding='utf8'))
    totals=config['shots'][shot-1]
    assert hashlib.sha256(data.astype('<f4').tobytes()).hexdigest()==totals['sha256_float32_le']
    assert data.shape==(120,config['slots'],4)
    group=collection('40 ▪ Steam / buoyancy and dissipation',root)
    n=data.shape[1]
    if shot==1:
        o=object_(group,'Closed seal • no vapour',None,(0,0,148))
        o['No emission']='Closed lid | empty cache for the entire shot'
    else:
        o=soup(group,'Steam | Tracer bake',[(0.,0.,0.)]*(2*n),[],sm=False)
        o['Slots']=n;o['Cache']='XYZ bank + radius bank X, metres. 120 absolute shape keys.'
        o['Voxel size']='Edit the Points to Volume node to change definition.'
        knots(o,data)
        density(o,volume(shot),n,shot)
    o['Baked xyzr in mm | SHA256']=totals['sha256_float32_le']
