"""MISHI | cooker · rear trunnion, push key, latch, seven segment timer."""
from atelier import *
PIVOT=(0,158,175)
MAIN='01  |  Lid'
PRESS='02  |  Key'
BOLT='03  |  Bolt'
def finishes():
    m,p=mat('Jade | Glaze','417d78',.277,.14,.5,.155)
    shaded(m,p,[(0,'063238'),(.13,'0e4147'),(.69,'195958'),(1.,'2d7169')])
    micro(m,275,.065,.012)
    m,p=mat('Jade | Crown','317267',.235,.21,.58,.158)
    micro(m,350,.06,.013)
    m,p=mat('Celadon | Key','a0cbba',.27,.18,.37,.12)
    m,p=mat('Jade | Dark','103736',.34,.21,.15)
    m,p=mat('Jade | Satin','195653',.285,.38,.13,.24);micro(m,240,.1,.025)
    mat('Bronze | Satin','d5a469',.285,.86,.15,.18)
    mat('Bronze | Halo','f1c590',.211,.91,.04)
    mat('Bronze | Etch','ad753b',.34,.89)
    mat('Bronze | Warm','fbd395',.26,.62,.1)
    mat('Glass | Panel','0a1a1d',.23,.21,.43,.18)
    mat('Polymer | Tire','151e20',.52,.04)
    mat('Polymer | Rubber','273435',.51,.03)
    mat('Polymer | Seal','556561',.55)
    mat('Steel | Lip','cdd3d1',.23,.91)
    mat('Steel | Polished','9eaead',.175,.93)
    m,p=mat('Steel | Pressed','b8c0b8',.325,.83,.12,.16)
    micro(m,435,.115,.006)
    m,p=mat('Steel | Radial','c5c4b2',.267,.86,.095,.19)
    nt=m.node_tree
    tc=node(nt,'ShaderNodeTexCoord',-1100,-40)
    w=node(nt,'ShaderNodeTexWave',-840,60,'Buffed grain')
    w.wave_type='RINGS';w.rings_direction='Z';w.inputs['Scale'].default_value=678.
    nt.links.new(tc.outputs['Object'],w.inputs[0])
    c=ramp(nt,[(0,'849090'),(1,'98a6a4')])
    nt.links.new(w.outputs[0],c.inputs[0]);nt.links.new(c.outputs[0],p.inputs[0])
    m,p=mat('Stone | Enamel','223035',.405,.19,.21,.32);micro(m,370,.325,.028)
    mat('LED | Off','263537',.4,.21)
    for name in ['LED | Warm','LED | Tide','LED | Last']:
        mat(name,'d8a465',.36,.09,0.,**{'Emission Color':col('ffc579'),'Emission Strength':2.25})
    mat('Glass | Drop','f9ffff',.063,0.,.23,.04,**{'Transmission Weight':1.,'IOR':1.333})
def degrees(shot,t):
    if shot==1:return 0.
    if shot==2:return 13.4*max(0,min(1,(t-73)/47))**1.72
    if shot==3:
        k=(t-1)/64
        if k<1:
            # Cubic Hermite. Match outgoing velocity, settle at the stop.
            return mix(13.4,98.2,smooth(k))+(64*13.4*1.72/47)*k*(1-k)**2
        return 97.4+.8*cos(10.3*(k-1))*exp(-6.8*(k-1))
    return 97.4
def push(shot,t):
    if shot==2:return 2.85*(smooth((t-20)/25)-smooth((t-68)/25))
    return 0.
def bolt(shot,t):
    if shot==2:return 4.3*(smooth((t-41)/18)-smooth((t-92)/27))
    return 0.
def controls(parent,shot):
    g=collection('00 ▪ Mechanism / pose and timing',parent)
    d=bpy.data.armatures.new('Mishi • Three axes')
    rig=object_(g,'Mishi | Control rig',d)
    d.display_type='BBONE';d.show_names=True
    bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    b={}
    defs=[(MAIN,PIVOT,(47,158,175)),(PRESS,(0,-103,203),(0,-103,192)),(BOLT,(0,-133,172),(0,-121,172))]
    for title,head,tail in defs:
        x=d.edit_bones.new(title)
        x.head=P(head);x.tail=P(tail)
        x.use_deform=False
        x.bbone_x=.0027;x.bbone_z=.0027
        if title!=MAIN:x.parent=b[MAIN]
        b[title]=x
    bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
    rig['Guide']='Pose the cap around local Y. Slide the key and latch along local Y. Units are metres.'
    rig['Hinge axis in mm']=[0.,158.,175.]
    points=[]
    for i,(title,head,tail) in enumerate(defs):
        x=rig.pose.bones[title];x.rotation_mode='XYZ'
        x.lock_rotation=(True,title!=MAIN,True)
        x.lock_location=(True,title==MAIN,True)
        x.lock_scale=(True,True,True)
        x.bone.color.palette=['THEME04','THEME03','THEME09'][i]
        o=object_(g,'Anchor • '+title,None)
        o.parent=rig;o.parent_type='BONE';o.parent_bone=title
        o.matrix_parent_inverse=(x.bone.matrix_local @ M.Translation((0,x.bone.length,0))).inverted()
        points.append(o)
    for t in range(1,121):
        q=rig.pose.bones
        q[MAIN].rotation_euler.y=-radians(degrees(shot,t))
        q[MAIN].keyframe_insert('rotation_euler',index=1,frame=t,group=MAIN)
        for name,dist in ((PRESS,push(shot,t)),(BOLT,bolt(shot,t))):
            q[name].location.y=dist*S
            q[name].keyframe_insert('location',index=1,frame=t,group=name)
    rig.animation_data.action.name='S%02d   |   Lift • press • release'%shot
    as_keys(rig)
    return points
def plate(g,name,mat,radius,z,width,height,curve=12):
    # Chamfered stadium aligned to the cylindrical face.
    y=height/2;u=width/2;rs=min(y,curve);p=[]
    for a in range(17):
        ang=pi*.5*(1-a/16);p.append((-u+rs-rs*sin(ang),y-rs+rs*cos(ang)))
    for j in range(1,41):
        p.append((mix(-u+rs,u-rs,j/40),y))
    for a in range(1,17):
        ang=pi*.5*a/16;p.append((u-rs+rs*sin(ang),y-rs+rs*cos(ang)))
    v=[];f=[]
    for x,d in p:
        s=sin(x/radius);c=cos(x/radius)
        v.extend([(s*radius,-c*radius,z+sign*max(.003,d))for sign in [-1,1]])
    for i in range(0,len(v)-2,2):f.append((i,i+2,i+3,i+1))
    o=soup(g,name,v,f,mat)
    b=o.modifiers.new('Seated panel','SOLIDIFY');b.thickness=.54*S
    bevel(o,.13,2)
    return o
def glyph(g,name,mat,u,z,w,h,b=.1):
    a=u/142.28
    return pill(g,name,mat,(142.24*sin(a),-142.24*cos(a),z),(w,h,.23),b,(90,0,math.degrees(a)),rad=min(w,h)*.47)
def display(g,shot):
    plate(g,'01   |   Frame','Bronze | Satin',141.18,95,106.2,37.3,17.6)
    plate(g,'02   |   Reveal','Jade | Dark',141.58,95,103.6,34.6,16.55)
    plate(g,'03   |   Smoked face','Glass | Panel',141.98,95,102.1,33.4,16.)
    for a,center in enumerate((-19.0,-8.55,8.55,19.0)):
        for j,(x,z) in enumerate(((0,7.08),(-3.68,3.54),(3.68,3.54),(0,0),(-3.68,-3.54),(3.68,-3.54),(0,-7.08))):
            h=j in (0,3,6)
            light='Off' if j==3 else 'Last' if a==3 and j not in (2,5) else 'Warm'
            if shot>1:light='Off'
            glyph(g,'Timer %02d • %02d'%(a,j),'LED | '+light,center+x,95+z,6.37 if h else 1.29,1.29 if h else 5.96)
    for z in (-2.97,2.97):glyph(g,'Colon','LED | '+('Warm' if shot==1 else 'Off'),0,95+z,1.47,1.47)
    for u in (-37.6,37.6):
        glyph(g,'Tick','Bronze | Etch',u,95,5.64,.58)
        if u>0:glyph(g,'Tick','Bronze | Etch',u,95,.58,5.64)
    # The copper status point dims when the timer completes.
    ring(g,'Jewel ferrule','Bronze | Satin',2.57,125.75,.43,loc=(0,-140.73),rot=(90,0,0),num=48)
    ell(g,'Warm • indicator','LED | Tide'if shot==1 else'Jade | Dark',(0,-140.97,125.75),(2.17,.53,2.17),steps=32)
    if shot==1:
        for name,times in (('Warm',[(1,3.35),(75,3.35),(87,.55),(101,0.),(120,0.)]),('Last',[(1,0.),(24,0.),(26,3.35),(75,3.35),(87,.55),(101,0.),(120,0.)]),('Tide',[(1,5.),(54,5.9),(76,4.35),(93,.6),(103,0.),(120,0.)])):
            nt=bpy.data.materials['LED | '+name].node_tree
            p=nt.nodes.get('Principled BSDF')
            for t,a in times:
                s=p.inputs['Emission Strength'];s.default_value=a;s.keyframe_insert('default_value',frame=t)
                for k in ['Base Color','Emission Color']:
                    s=p.inputs[k];s.default_value=lerp(col('253032'),col('ffd392'),min(1,a*.45));s.keyframe_insert('default_value',frame=t)
            as_keys(nt,'BEZIER')
    for side in (-1,1):
        for i in range(3):
            x=side*(2.55+1.26*i);z=53+4.6*i;r=140.88-(.6 if not i else .25)
            ell(g,'Rice ear | grain','Bronze | Warm',(x,-r,z),(1.14,.45,3.6),(0,side*(48-i*8),0),steps=24)
    ell(g,'Rice ear | crown','Bronze | Warm',(0,-140.66,65.22),(1.34,.44,3.77))
def chassis(parent,shot):
    body=collection('10 ▪ Vessel / glaze and heater',parent)
    # Feet, support race, stoneware barrel and trim.
    for j in range(4):
        u=tau*(j+.5)/4
        lathe(body,'Foot %d'%j,'Polymer | Tire',[(0,.05),(12.3,.05),(13,.3),(13.6,1.1),(13.9,4.9),(13.3,6.5),(0,6.5)],(93*sin(u),93*cos(u),0),num=48)
    lathe(body,'01   /   Plinth','Jade | Dark',[(0,3.4),(104,3.4),(109,4),(113,5),(115,7),(116,11),(112,16),(0,16)])
    lathe(body,'02   /   Brass cut line','Bronze | Satin',[(111.8,6.8),(115,7.1),(116,7.5),(116.6,8),(116.6,10.6),(116.4,11.2),(115,11.5),(111.8,11.6)],loop=True)
    lathe(body,'03   /   Jade porcelain','Jade | Glaze',[(0,10),(107,10),(114,10),(117.2,10.7),(121,12.3),(125.3,15.0),(129,18.3),(132.4,22.1),(135.3,26.9),(137.65,33.2),(139.1,40.5),(139.8,47.2),(140.31,56.9),(140.67,70),(140.74,85),(140.74,105),(140.64,121),(140.35,141),(140.17,148.8),(139.94,150),(139.51,150.84),(138.55,151.4),(137.9,151.5),(132,151.5),(129,148),(128.2,69),(123,32),(115,28),(0,28)],num=224)
    ring(body,'04   /   Reveal bead','Bronze | Halo',139.22,151.46,.68,num=224)
    lathe(body,'05   /   Collar','Jade | Satin',[(132,151.1),(138.6,151.15),(139.58,151.65),(139.93,152.3),(139.92,158.9),(139.3,161.9),(137.75,163.7),(136.4,164.35),(133.6,164.73),(127,164.69),(125.9,164.26),(125.4,163.86),(125.03,162.9),(125,158),(125.24,151.36)],num=224,loop=True)
    ring(body,'06   /   Shoulder','Bronze | Satin',139.11,161.15,.84,num=224)
    lathe(body,'07   /   Cushion','Polymer | Tire',[(126.5,164),(132.6,164),(133,165.75),(132.9,166.8),(132.4,167),(127,167),(126.5,166.5)],loop=True)
    ring(body,'08   /   Liner','Polymer | Rubber',130.7,166.99,.7,num=224)
    shell=collection('11 ▪ Induction bowl / rolled lip',parent)
    lathe(shell,'01   /   Carbon ceramic','Stone | Enamel',[(0,32),(90,32),(108,36),(115,43),(118.7,55),(119.42,74),(120.9,139),(121,159.9),(122.8,161.7),(123.1,164.25),(120.16,165.34),(118.1,164.76),(117.53,163.72),(117.1,155),(116.81,133),(116.31,91),(115.09,62.7),(111,50),(103,43.66),(90,41.93),(0,41.93)],num=224)
    lathe(shell,'02   /   Spun lip','Steel | Lip',[(118.4,163.4),(121.6,161.86),(124.31,162.7),(125.1,163.65),(125.25,165),(125.02,166.5),(124.3,167.14),(123.4,167.39),(119.6,167.4),(118.42,167.22),(117.62,166.72),(117.14,165.97),(117.06,164.26),(117.12,162.6),(117.24,161.57),(117.69,161.32)],num=256,loop=True)
    ring(shell,'03   /   Return','Steel | Polished',120.63,167.3,.29,num=256)
    ring(shell,'04   /   Cut','Bronze | Etch',122.41,167.32,.21,num=256)
    display(collection('12 ▪ Timer / LED and rice ear inlay',parent),shot)


def seat(g,name,mat,outer,inner,low,high,anchor):
    # Through bore for the full travel of the ceramic key.
    cross=[(outer-.39,low),(outer,low+.35),(outer,high-.42),(outer-.3,high-.08),(outer-.49,high),
           (inner+.33,high),(inner+.092,high-.11),(inner,high-.35),(inner,low+.1),(inner+.11,low)]
    v=[];f=[];count=28;n=2*(count+1)
    for r,z in cross:
        for k in [-1,1]:
            for i in range(count+1):
                a=(i/count-.5)*pi
                v.append((k*(14.65+r*cos(a)),k*r*sin(a),z))
    for j in range(len(cross)):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n
            f.append((a,b,(b+n)%len(v),(a+n)%len(v)))
    return soup(g,name,v,f,mat,(0,-109,201.9),(5.5,0,0),anchor)
def top(parent,anchors,shot):
    lid,key,latch=anchors
    bridge=collection('13 ▪ Fixed hinge / shoulders',parent)
    # Central rotating knuckle. Two fixed outboard bearings.
    box(bridge,'Rear | support','Jade | Dark',(0,148.9,131.55),(98,38.9,47.1),10.0,seg=7)
    for hand in (-1,1):
        off=36.2*hand
        box(bridge,'Fixed • piano foot','Jade | Satin',(off,156.1,150.5),(22,24.5,50.6),6.6,seg=6)
        lathe(bridge,'Fixed • bearing','Jade | Dark',[(0,-10.94),(10.51,-10.94),(11.22,-10.42),(11.67,-9.6),(11.67,9.6),(11.22,10.42),(10.51,10.94),(0,10.94)],(off,158,175),(0,90,0),num=80)
        lathe(bridge,'Golden • axle','Bronze | Halo',[(0,-1),(7.08,-1),(7.87,-.9),(8.18,-.64),(8.21,.23),(8,.63),(7.14,1),(0,1)],(hand*47.44,158,175),(0,90,0),num=76)
        ring(bridge,'Axis | incision','Bronze | Etch',5.75,175,.32,loc=(hand*48.4,158),rot=(0,90,0),num=64)
        ring(bridge,'Axis | bearing stop','Steel | Lip',8.1,175,.78,loc=(hand*24.6,158),rot=(0,90,0),num=72)
    lathe(bridge,'Fixed • pin','Steel | Polished',[(0,-46),(4.95,-46),(4.95,46),(0,46)],PIVOT,(0,90,0),num=72)
    cap=collection('20 ▪ Lid / pivot at Y 158 mm',parent)
    lathe(cap,'Lift | trunnion','Jade | Crown',[(5.3,-23.52),(10.6,-23.52),(11.34,-23.1),(11.61,-22.76),(11.61,22.76),(11.34,23.1),(10.6,23.52),(5.3,23.52)],PIVOT,(0,90,0),lid,96,True)
    box(cap,'Lift | bridge','Jade | Crown',(0,141.6,179.2),(45.2,21.5,17.73),5.4,par=lid,seg=5)
    lathe(cap,'01   /   Upper glaze','Jade | Crown',[(0,177),(126.7,177),(130.35,170.26),(133.1,169.48),(136.42,169.75),(138.64,170.34),(139.88,171.41),(140.29,172.54),(140.38,175.12),(140.02,179),(138.48,184.7),(135.3,190.13),(130.84,194.15),(124.58,197.66),(118.1,199.78),(112.2,200.7),(100,201.61),(68,202.74),(36,203.46),(0,203.89)],par=lid,num=224)
    lathe(cap,'02   /   Pouring rim','Bronze | Satin',[(126,169.22),(136.61,169.19),(138.75,169.25),(139.9,169.71),(140.28,170.39),(140.21,171.87),(139.68,172.4),(137.71,172.61),(129.72,171.19)],par=lid,num=224,loop=True)
    ring(cap,'03   /   Flash line','Bronze | Halo',139.98,172.16,.24,lid,num=224)
    lathe(cap,'04   /   Hot plate shell','Jade | Dark',[(0,169.5),(110.05,169.55),(113.7,169.22),(119.2,168.11),(125,167.88),(134.41,167.78),(136.3,168.3),(136.73,169.08),(136.8,170),(135.92,171.53),(126,174.7),(107.8,178.2),(0,178.52)],par=lid,num=224)
    ring(cap,'05   /   Safety ring','Polymer | Seal',122.24,170.38,2.38,lid,num=224)
    ring(cap,'06   /   Gasket','Polymer | Rubber',131.5,168.99,1.25,lid,num=224)
    lathe(cap,'07   /   Steam path','Jade | Satin',[(0,201.54),(97,201.54),(101,201.7),(101.46,202.02),(101.3,202.41),(98,202.81),(69.7,203.8),(32,204.57),(0,204.68)],par=lid,num=206)
    ring(cap,'08   /   Crown line','Bronze | Satin',101.86,201.69,.39,lid,num=216)
    # Inlaid steam relief. Two offset crescents and a clipped oval valve.
    for m,r in enumerate((48,50.0,52.)):
        pts=[]
        for j in range(76):
            a=radians(-51+102*j/75)
            pts.append((sin(a)*r,cos(a)*r+14,204.0+.35*(1-cos(a))))
        tube(cap,'Relief | vent %02d'%m,'Polymer | Tire',pts,.55,lid)
    for dy,width in ((-39,31),(-35,27),(-31,22)):
        pill(cap,'Vent | inward','Jade | Dark',(0,42+dy*.3,204.37),(width,.68,.4),.13,par=lid)
    keypad=collection('21 ▪ Lock / push key and release bolt',parent)
    # Angled to follow the curved upper housing.
    pill(keypad,'Key | well','Jade | Dark',(0,-109,201.17),(58.2,27.7,2.85),1.3,(5.5,0,0),lid)
    seat(keypad,'Key | bezel','Bronze | Satin',12.68,10.84,-1.,3.44,lid)
    seat(keypad,'Key | travel','Polymer | Tire',10.91,10.063,-.45,3.15,lid)
    pill(keypad,'Key | ceramic','Celadon | Key',(0,-109,207.21),(48.11,18.82,2.62),1.18,(5.5,0,0),key)
    spring=pill(keypad,'Key | return pad','Polymer | Rubber',(0,-109,204.26),(41.28,14.74,3.23),.26,(5.5,0,0),lid)
    for t in range(1,121):
        dist=push(shot,t)
        spring.location.z=(204.26-dist/2)*S
        spring.scale.z=(3.17-dist)/3.23
        spring.keyframe_insert('location',index=2,frame=t)
        spring.keyframe_insert('scale',index=2,frame=t)
    as_keys(spring)
    for i in range(3):
        x=(i-1)*3.95
        path=[(x-2.5,-110,208.52,.36),(x-.5,-107.1,208.74,1.),(x+1.06,-106.37,208.83,.5)]
        tube(keypad,'Key | seed %d'%i,'Bronze | Etch',path,.44,key,bezier=True)
    # Bolt has its own tongue below the front edge, separate stationary strike.
    box(keypad,'Bolt | slider','Bronze | Satin',(0,-138.63,167.009),(17.23,2.73,1.14),.44,par=latch)
    box(keypad,'Bolt | nose','Steel | Polished',(0,-138.96,166.05),(14.82,1.39,1.63),.49,par=latch)
    box(keypad,'Bolt | keeper','Jade | Dark',(0,-137.13,164.01),(22.91,3.77,2.03),.82)
    box(keypad,'Bolt | inlet','Steel | Lip',(0,-137.15,164.92),(19.2,3.52,.37),.13)
    for hand in (-1,1):
        box(keypad,'Bolt | track','Jade | Dark',(hand*9.63,-136.38,168.21),(1.77,6.13,2.85),.38,par=lid)
    inner=collection('22 ▪ Condenser / rolled steel',parent)
    lathe(inner,'01   /   Cavity','Polymer | Seal',[(0,166.57),(98,166.5),(103,165.47),(109,164.69),(111,164.76),(113,165.31),(114.1,166.42),(114.32,168.06),(114,169.4),(113.66,170.18),(0,170.9)],par=lid,num=224)
    lathe(inner,'02   /   Condenser plate','Steel | Radial',[(0,165.16),(69,165.16),(73.8,165.16),(75.29,165.18),(76.13,164.73),(76.85,164.19),(78.1,163.51),(79.5,163.4),(80.63,163.84),(81.32,164.35),(82.13,165.03),(83,165.16),(96.51,165.16),(97.8,165.06),(98.63,164.1),(99.86,163.04),(101.72,162.56),(103.48,163.07),(104.83,164.27),(105.05,165.62),(104.76,166.89),(103.93,167.38),(0,167.4)],par=lid,num=240)
    ring(inner,'03   /   Seal trace','Steel | Lip',107.2,164.75,.69,lid,num=208)
    for r in (33.52,34.18,70.8,94.01):ring(inner,'Lathe | %.2f'%r,'Steel | Pressed',r,165.21,.15,lid,num=218,sides=8)
    lathe(inner,'04   /   Valve hub','Steel | Pressed',[(0,161.74),(21,161.74),(22.43,162.3),(23.93,163.18),(24.91,165),(24.87,165.89),(0,166.2)],par=lid,num=144)
    ring(inner,'05   /   Vent hub','Steel | Lip',22.14,162.3,.49,lid,num=124)
    ring(inner,'06   /   Safety pin','Steel | Polished',6.7,161.83,.3,lid,num=92)
    for r,count in ((11,12),(16,17)):
        for j in range(count):
            a=tau*j/count
            ell(inner,'Intake port','Polymer | Rubber',(r*cos(a),r*sin(a),161.74),(1.22,1.22,.265),par=lid,steps=18,bands=8)
    # Small concentric embosses in a sunflower-like rhythm.
    dot=ellMesh('Press tool | Inox',(2.51,2.51,1.09),'Steel | Radial',20,10)
    for i,(r,num) in enumerate(((39.6,24),(48,30),(56.66,36),(65.17,42),(89.3,54))):
        for j in range(num):
            a=tau*(j+i*.5)/num
            x,y=r*cos(a),r*sin(a)
            if abs(x+14)<7.5 and y>0:continue
            object_(inner,'Stamp %02d • %02d'%(i,j),dot,(x,y,165.48),parent=lid)
    droplets(collection('23 ▪ Beads / condensate',parent),lid,shot)
def droplets(g,lid,shot):
    rng=random.Random(82317)
    beads=[]
    for i in range(1500):
        x=rng.uniform(-99,99);y=rng.uniform(-99,99);r=sqrt(x*x+y*y)
        if not(26<r<74.24 or 83.4<r<96.5):continue
        if abs(x+14)<6 and y>12:continue
        size=.18+1.24*rng.random()**4
        if any((x-X)**2+(y-Y)**2<(size+R+.17)**2 for X,Y,R in beads):continue
        beads.append((x,y,size))
        if len(beads)>=336:break
    sphere=ellMesh('Water • Seeds',(1,1,1),'Glass | Drop',18,12)
    for i,(x,y,r) in enumerate(beads):
        o=object_(g,'Bead • %03d'%i,sphere,(x,y,165.13+.05*r),parent=lid)
        o.scale=(r,r*rng.uniform(1,1.25),r*.91)
    for tag,base,begin,end,rad in (('A',-14.,26,70.9,3.14),('B',31,-30,14.2,1.75),('C',-48,-46,35.6,1.92)):
        drop=ellMesh('Drop form • '+tag,(1,1,1),'Glass | Drop',52,32)
        for v in drop.vertices:
            f=v.co.y/S
            v.co.x*=1+.237*f;v.co.z*=1+.168*f
        o=object_(g,'Runoff | '+tag,drop,parent=lid)
        for t in (range(1,121)if shot==4 else [1,120]):
            w=max(0,min(1,(t-2)/75 if tag=='A' else (t-18)/92 if tag=='B' else(t-4)/89)) if shot==4 else float(shot>4)
            k=smooth(w**1.3)
            y=mix(begin,end,k)
            x=base+.9*sin(4*k)+.35*sin(15*k)
            o.location=P((x,y,165.12))
            o.scale=(rad*(1.-.11*sin(k*pi)),rad*(1.13+.82*sin(pi*k)),rad*.89)
            o.keyframe_insert('location',frame=t)
            o.keyframe_insert('scale',frame=t)
        as_keys(o)
def model(parent,shot):
    finishes()
    anchors=controls(parent,shot)
    chassis(parent,shot)
    top(parent,anchors,shot)
