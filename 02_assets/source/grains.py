"""Pearl / nine short-grain rice sculpts on a packed point bed, fully editable in Geometry Nodes."""
from atelier import *
from pathlib import Path
import csv, numpy as np
def bodies():
    # The three tone family is varied independently of the nine kernel shapes.
    for i,(c,shadow,light,rou,trans,spec) in enumerate([
        ('e9e9eb','babab8','fffdfb',.281,.41,.44),
        ('f9f7f3','d3c6b1','fffeff',.233,.54,.53),
        ('e2e8ee','c2b8b3','fffdfb',.246,.44,.41)]):
        m,p=mat('Pearl | %02d'%i,c,rou,0.,spec,.122,**{'Subsurface Weight':.67,'Subsurface Scale':.00145,'Subsurface Radius':(1.,.74,.47),'IOR':1.439,'Transmission Weight':trans})
        p.subsurface_method='BURLEY'
        p.inputs['Emission Color'].default_value=col('e6edff');p.inputs['Emission Strength'].default_value=.041
        nt=m.node_tree
        tc=node(nt,'ShaderNodeTexCoord',-1250,50)
        co=noise(nt,3.7,2.,-905,245,'Translucent grain',tc.outputs['Generated'])
        r=ramp(nt,[(.19,shadow),(.46,c),(.68,light)],-528,200,'Pearly flecks')
        nt.links.new(co.outputs['Fac'],r.inputs[0]);nt.links.new(r.outputs[0],p.inputs['Base Color'])
        n=micro(m,10.7,.31,.048,3)
        v=node(nt,'ShaderNodeVectorMath',-1500,-335,'Starch ridges')
        v.operation='MULTIPLY';v.inputs[1].default_value=(.53,1.12,1.32)
        nt.links.new(tc.outputs['Generated'],v.inputs[0])
        nt.links.new(v.outputs[0],n.inputs['Vector'])
        rr=ramp(nt,[(.2,'444444'),(.48,'767676'),(.73,'b3b3b3')],-611,-163,'Water film')
        nt.links.new(n.outputs[0],rr.inputs[0]);nt.links.new(rr.outputs[0],p.inputs['Coat Roughness'])
    mat('Pearl | inner','dfc9a6',.58,0,.03)
def seed(g,kind):
    n='Grain • %02d'%kind
    # A spindle tapered unevenly at its ends, with an off-axis central crease.
    rng=random.Random(31276+kind)
    power=rng.uniform(.61,.945);curve=rng.uniform(-.20,.25);twist=rng.uniform(-.7,.7)
    asym=rng.uniform(-.188,.21);pinch=rng.uniform(.14,.262);phase=rng.uniform(0,tau)
    tip=rng.uniform(-.103,.070);dent=rng.uniform(.03,.097)
    v=[];f=[];N=46;B=32;rings=[]
    for j in range(N+1):
        phi=pi*j/N
        x=-cos(phi);d=sin(phi)**power
        a=curve*(1-x*x)
        mid=.051*sin(3*x+phase)
        radius=(1+asym*x)*(1+tip*exp(-((x+.67)/.22)**2))*(1-.045*cos(6*x+phase))
        if j in (0,N):
            rings.append([len(v)]*B)
            v.append((x*.5,a*.5,mid*.5))
            continue
        rings.append(list(range(len(v),len(v)+B)))
        for i in range(B):
            ang=tau*i/B
            k=ang+twist*x
            part=1.-pinch*exp(-((sin(k)*4)**2))*max(0,cos(k))*(.62+.38*cos(x*pi))
            part-=dent*exp(-((x-.72)*5)**2)*max(0,sin(k))**5
            part+=.021*sin(3*ang+3*x+phase)+.018*cos(4*ang+7*x)
            part+=.023*sin(6*ang+11*x+phase)+.014*sin(5*ang+14*x+phase)+.014*cos(11*ang+7*x)
            part-=.13*exp(-((x+.65)/.27)**2)*max(0.,sin(ang+phase))**9
            r=d*radius*part*1.034
            v.append((.5*x+.023*d*sin(k+phase),.49*(a+cos(ang)*r),.48*(mid+sin(ang)*r)))
    for j in range(N):
        p,q=rings[j:j+2]
        for i in range(B):f.append(tuple(dict.fromkeys((p[i-1],p[i],q[i],q[i-1]))))
    o=soup(g,n,v,f,'Pearl | %02d'%(kind%3))
    o['Source form']=kind
    return o
def fill(root):
    bodies()
    bin=collection('30 ▪ Pearls / editable distribution',root)
    masters=collection('31 ▪ Kernel masters / nine forms',root)
    for k in range(9):seed(masters,k)
    masters.hide_render=True;masters.hide_viewport=True
    data=np.loadtxt(Path(__file__).with_name('kernels.csv'),delimiter=',')
    assert data.shape==(5110,10) and np.isfinite(data).all()
    # Geometry Nodes instances keep every kernel editable and avoid mesh duplication.
    plate=polys('Packed kernel centres',data[:,:3].tolist(),[],sm=False)
    for name,typ,arr in [('axis','FLOAT_VECTOR',data[:,3:6]),('size','FLOAT_VECTOR',data[:,6:9]),('kind','INT',data[:,9])]:
        attr=plate.attributes.new(name,typ,'POINT')
        if typ=='INT':attr.data.foreach_set('value',np.ascontiguousarray(arr,dtype=np.int32))
        else:attr.data.foreach_set('vector',np.ascontiguousarray(arr,dtype=np.float32).ravel())
    o=object_(bin,'Pearls • 5110 kernels',plate)
    o['Packing seed']=174203;o['Design']='size in mm × 1 mm master • Euler axis in radians • kind 0–8'
    nt,ipt,opt=gn(o,'Mishi | Pearl placement')
    ci=node(nt,'GeometryNodeCollectionInfo',-540,100,'Nine editable masters')
    ci.inputs['Collection'].default_value=masters
    ci.inputs['Separate Children'].default_value=True
    ci.inputs['Reset Children'].default_value=True
    inst=node(nt,'GeometryNodeInstanceOnPoints',202,145,'Steam-cooked grains')
    inst.inputs['Pick Instance'].default_value=True
    nt.links.new(ipt.outputs[0],inst.inputs['Points'])
    nt.links.new(ci.outputs[0],inst.inputs['Instance'])
    for j,(name,typ,slot) in enumerate([('kind','INT','Instance Index'),('axis','FLOAT_VECTOR','Rotation'),('size','FLOAT_VECTOR','Scale')]):
        att=node(nt,'GeometryNodeInputNamedAttribute',-245,-82-j*185,name)
        att.data_type=typ;att.inputs['Name'].default_value=name
        nt.links.new(att.outputs['Attribute'],inst.inputs[slot])
    nt.links.new(inst.outputs[0],opt.inputs[0])
    lathe(bin,'Core • under the packed strata','Pearl | inner',[(0,42),(103,49),(112.5,61),(116.27,95),(116.36,130),(115.1,134),(105,135.71),(82,138.4),(50,141.98),(24,143.2),(0,143.63)],num=145)
