"""Accessories and the hand-drawn MISHI signature. No font objects."""
from atelier import *
def tableware(root):
    g=collection('62 ▪ Service / walnut and linen',root)
    mat('Pad | Piping','d7dec5',.69)
    m,p=mat('Pad | Linen','5e8d81',.75,**{'Sheen Weight':.36})
    nt=m.node_tree
    tc=node(nt,'ShaderNodeTexCoord',-1280,0)
    w=[]
    for i in range(2):
        n=node(nt,'ShaderNodeTexWave',-941,183-480*i,'Warp'if not i else 'Weft')
        n.wave_type='BANDS';n.bands_direction='XY'[i];n.inputs['Scale'].default_value=263.
        n.inputs['Distortion'].default_value=.44
        nt.links.new(tc.outputs['Object'],n.inputs[0]);w.append(n)
    mul=node(nt,'ShaderNodeMath',-655,91,'Cross-weave');mul.operation='MULTIPLY'
    for k in range(2):nt.links.new(w[k].outputs[0],mul.inputs[k])
    c=ramp(nt,[(0,'215251'),(.58,'386c66'),(1,'51877c')],-381,300,'Woven verdigris')
    nt.links.new(mul.outputs[0],c.inputs[0]);nt.links.new(c.outputs[0],p.inputs[0])
    b=node(nt,'ShaderNodeBump',-227,-296,'Weave relief')
    b.inputs['Strength'].default_value=.31;b.inputs['Distance'].default_value=.06*S
    nt.links.new(mul.outputs[0],b.inputs['Height']);nt.links.new(b.outputs['Normal'],p.inputs['Normal'])
    m,p=mat('Walnut | Lacquer','64321c',.263,0.,.43,.169)
    nt=m.node_tree
    coords=node(nt,'ShaderNodeTexCoord',-1240,211)
    f=node(nt,'ShaderNodeVectorMath',-1017,232,'Long grain');f.operation='MULTIPLY';f.inputs[1].default_value=(4.,3.5,1.)
    nt.links.new(coords.outputs[0],f.inputs[0])
    n=noise(nt,2.3,4,-687,231,'Walnut lines',f.outputs[0])
    r=ramp(nt,[(.21,'31140d'),(.44,'732d0e'),(.76,'a36535')],-410,180,'Roasted grain')
    nt.links.new(n.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],p.inputs[0])
    mat('Porcelain | Celadon','eee2cf',.233,0.,.42,.109)
    anchor=object_(g,'Place setting',None,(243,-89,0),(0,0,17.4))
    pill(g,'Fold | base','Pad | Linen',(-8.,0,2.09),(247,94,4.01),1.91,par=anchor,rad=5.6)
    pill(g,'Fold | face','Pad | Linen',(-5.,1.1,5.7),(242,92.7,3.76),1.8,(0,0,.7),anchor,rad=4.8)
    for j in (-1,1):
        for k in range(2):
            tube(g,'Border • linen','Pad | Piping',[(-119.,j*(38.-k*3.),7.62),(107.,j*(38.-k*3.)+2.73,7.62)],.29 if k else .55,anchor)
    # A concave double saddle. Profile baked from the two seat radii.
    v=[];f=[]
    for j in range(81):
        y=-25+j*50./80.
        z=20.9-3.3*exp(-((y+8.1)/4.78)**2)-3.3*exp(-((y-8.1)/4.78)**2)
        for x,h in [(-8.3,7.55),(8.3,7.55),(8.3,z),(-8.3,z)]:v.append((x,y,h))
    for j in range(80):
        for k in range(4):
            a=4*j+k;b=4*j+(k+1)%4
            f.append((a,a+4,b+4,b))
    f.extend([(0,1,2,3),(323,322,321,320)])
    rest=soup(g,'Twin saddle | porcelain',v,f,'Porcelain | Celadon',(-48.,0,0),parent=anchor)
    bevel(rest,1.14,5)
    for j in (-1,1):
        ringed=object_(g,'Chopstick • %d'%j,None,(0,j*8.25,17.93),(0,93.23,0),anchor)
        lathe(g,'Walnut tapered rail','Walnut | Lacquer',[(0,-117),(1.1,-117),(1.61,-116.68),(1.87,-115.35),(2.39,-55),(2.64,-30),(3.48,52),(3.76,95),(3.85,112.93),(3.73,114.06),(3.43,114.52),(0.,114.52)],par=ringed,num=40)
        for z,b in [(63.,.85),(67.,.45),(104.7,1.4)]:
            r=3.64 if z<100 else 3.88
            lathe(g,'Inlay • metal','Bronze | Halo',[(r-.21,z-b),(r+.06,z-b),(r+.08,z+b),(r-.19,z+b)],par=ringed,num=40,loop=True)
        lathe(g,'Jade end cap','Jade | Crown',[(0,105.76),(3.87,105.76),(3.93,106.62),(3.91,114.3),(3.57,115.),(0,115.)],par=ringed,num=40)
def backdrop(g):
    # Broad, graded diagonal window reflections in the studio wall.
    m=bpy.data.materials['Set | Wash'];nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
    geo=node(nt,'ShaderNodeNewGeometry',-1640,-620)
    vec=node(nt,'ShaderNodeVectorMath',-1354,-530,'Raking light');vec.operation='DOT_PRODUCT'
    vec.inputs[1].default_value=(.168,.176,.63)
    nt.links.new(geo.outputs['Position'],vec.inputs[0])
    slide=node(nt,'ShaderNodeMath',-1104,-532,'Dawn offset');slide.operation='ADD';slide.inputs[1].default_value=.235
    nt.links.new(vec.outputs['Value'],slide.inputs[0])
    colr=ramp(nt,[(0,'0d2e30'),(.22,'164446'),(.42,'215353'),(.472,'507367'),(.6,'5c7f72'),(.664,'244847'),(.762,'183839'),(.9,'32615c'),(1,'163c40')],-756,-459,'Daybreak')
    colr.color_ramp.interpolation='EASE'
    nt.links.new(slide.outputs[0],colr.inputs[0]);nt.links.new(colr.outputs[0],p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value=1.12
