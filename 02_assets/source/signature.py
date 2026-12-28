"""Original wordmark drawn with strokes, petals and hairlines. All lettering is editable geometry."""
from atelier import *
def ink(n,tint,start,stop):
    m=bpy.data.materials.new(n);m.use_nodes=True
    q=m.node_tree;q.nodes.clear()
    transparent=node(q,'ShaderNodeBsdfTransparent',-445,238)
    material=node(q,'ShaderNodeEmission',-436,36)
    material.inputs[0].default_value=tint;material.inputs[1].default_value=3.7
    blend=node(q,'ShaderNodeMixShader',-93,179,'Signature reveal')
    out=node(q,'ShaderNodeOutputMaterial',204,143)
    q.links.new(transparent.outputs[0],blend.inputs[1]);q.links.new(material.outputs[0],blend.inputs[2]);q.links.new(blend.outputs[0],out.inputs[0])
    for t,a in [(1,0),(start,0),(stop,1.),(120,1.)]:
        blend.inputs[0].default_value=a;blend.inputs[0].keyframe_insert('default_value',frame=t)
    as_keys(q,'BEZIER')
    return n
def title(s,root,cam):
    g=collection('80 ▪ Signature / hand-drawn outlines',root)
    plane=object_(g,'Closing title • object space',parent=cam)
    plane['Design']='米时 | MISHI. Original strokes, no typeface.'
    plane['Animation']='Position follows the optical focus plane. Opacity keyed in each ink.'
    cream=ink('Title | Ivory',(1.,.884,.669,1),71,90)
    amber=ink('Title | Husk',(1.,.592,.185,1),67,84)
    blush=ink('Title | Small caps',(1.,.78,.436,1),78,95)
    def unlit(o):
        o.visible_diffuse=False;o.visible_glossy=False;o.visible_shadow=False
        o.visible_transmission=False;o.visible_volume_scatter=False
        return o
    def line(n,pts,r=2.14,tone=cream,b=False,loop=False):
        return unlit(tube(g,n,tone,[(x,y,0.,z[0] if z else 1.)for x,y,*z in pts],r,plane,loop,b,4))
    # The two upper strokes repeat the grain motif on the vessel.
    for side in (-1,1):
        unlit(ell(g,'Rice • early grain',amber,(-52+side*22,42,0.),(4.01,13.46,.54),(0,0,-side*37),plane,36,12))
    line('米 | crown',[(-52,61,.79),(-52,27,1.),(-52,-24,1.1)],2.62,b=True)
    line('米 | measure',[(-92,23,.68),(-53,23,1),(-11.4,23,.68)],2.13,b=True)
    for side in (-1,1):
        line('米 | sweep',[(-52+side*2,22,.75),(-52+side*14,7,1.3),(-52+side*31,-7,1.08),(-52+side*44,-13,.17)],2.57,b=True)
    line('时 | day',[(9,-13),(9,48),(36,48),(36,-13)],2.12)
    line('时 | inside',[(9,18),(36,18)],1.79)
    line('时 | base',[(9,-8),(36,-8)],1.91)
    line('时 | meter',[(44,32,.89),(92,32,1.)],2.04)
    line('时 | hook',[(78,61,.82),(78,31,1.),(78,-13,1.),(75,-21,1.11),(64,-21,.2)],2.55,b=True)
    unlit(ell(g,'时 | husk',amber,(54.6,10,0.),(3.08,10.34,.9),(0,0,37),plane,32,12))
    # Wide tracking. Each small cap is an individual drawn path.
    for char,u in zip('MISHI',[-60,-29,0,30,59]):
        if char=='M':pts=[(-7,-7),(-7,7),(0,-1),(7,7),(7,-7)]
        if char=='I':pts=[(0,-7),(0,7)]
        if char=='H':
            pts=[(-6,-7),(-6,7)]
            line('Letter | H right',[(u+6,-60),(u+6,-46)],.98,blush)
            line('Letter | H middle',[(u-6,-53),(u+6,-53)],.91,blush)
        if char=='S':pts=[(5.34,5.24),(1.32,7),(-3.47,6.45),(-5.44,3.5),(-4.18,1.45),(0,0),(4.71,-1.63),(5.35,-4.03),(2.64,-6.49),(-1.73,-6.96),(-5.67,-5.06)]
        line('Letter | '+char,[(x+u,y-53)for x,y in pts],.98,blush,b=char=='S')
    for side in (-1.,1.):
        line('Hairline',[(side*79,-53,.5),(side*94,-53,1.0)],.68,blush)
    for t in range(1,121):
        # Match sensor coordinates while retaining the shot lens animation.
        s.frame_set(t)
        axis=cam.rotation_euler.to_matrix()@V((0,0,-1.))
        dist=(cam.data.dof.focus_object.location-cam.location).dot(axis)
        width=dist*cam.data.sensor_width/cam.data.lens
        scale=width/(1080.*S)
        plane.location=(-.205*width,(.041-.014*(1.-smooth((t-67)/29)))*width,-dist)
        plane.scale=(scale,)*3
        for field in ['location','scale']:plane.keyframe_insert(field,frame=t)
    as_keys(plane)
    # Visibility before the seal appears is evaluated without an extra transparency layer.
    for o in g.objects:
        if o==plane:continue
        for t,state in [(1,True),(66,True),(67,False),(120,False)]:
            o.hide_render=state;o.keyframe_insert('hide_render',frame=t)
            o.hide_viewport=state;o.keyframe_insert('hide_viewport',frame=t)

