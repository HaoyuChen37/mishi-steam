"""Daylight cyclorama, table, moving camera keys. All coordinates are mm."""
from atelier import *
from machine import degrees
def setup(s,shot):
    s.unit_settings.system='METRIC';s.unit_settings.length_unit='MILLIMETERS'
    s.frame_start=1;s.frame_end=120;s.render.fps=24;s.render.fps_base=1
    s.render.engine='CYCLES'
    r=s.render
    r.resolution_x=1280;r.resolution_y=720;r.resolution_percentage=100
    r.image_settings.file_format='PNG';r.image_settings.color_depth='16';r.image_settings.color_mode='RGB'
    r.image_settings.compression=55;r.dither_intensity=0.
    r.filepath='//../04_render/shot_%02d/mishi_'%shot
    r.use_file_extension=True;r.use_stamp=False;r.film_transparent=False
    r.use_stamp_filename=False;r.use_stamp_date=False;r.use_stamp_time=False;r.use_stamp_render_time=False
    r.use_stamp_note=False;r.use_stamp_frame=True;r.use_stamp_scene=True;r.use_stamp_camera=True
    r.use_persistent_data=True
    r.use_motion_blur=False
    c=s.cycles
    c.device='CPU';c.samples=(40,50,58,48,52,50)[shot-1];c.preview_samples=8
    c.use_adaptive_sampling=True;c.adaptive_threshold=.045;c.adaptive_min_samples=8
    c.use_denoising=True;c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.max_bounces=5;c.glossy_bounces=3;c.transmission_bounces=4;c.diffuse_bounces=2;c.transparent_max_bounces=10
    c.volume_bounces=0;c.volume_step_rate=1.35;c.volume_max_steps=280
    c.sample_clamp_indirect=4.8;c.use_light_tree=True;c.caustics_reflective=False;c.caustics_refractive=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.91 if shot==4 else -.715 if shot==5 else -.75
def studio(s,root,shot):
    g=collection('60 ▪ Cove / first light',root)
    m,p=mat('Set | Milk stone','ebd9b5',.59)
    shaded(m,p,[(0,'c2ac8a'),(.37,'d8c8a9'),(.67,'e5d8c3'),(1,'e3d3b5')],False,21.53)
    micro(m,1840,.15,.025,2)
    m,p=mat('Set | Wash','477677',.75)
    shaded(m,p,[(0,'557660'),(.083,'648478'),(.173,'345950'),(.33,'14342f'),(1,'0d3434')])
    p.inputs['Emission Color'].default_value=col('457b73');p.inputs['Emission Strength'].default_value=.44
    # Wrapped cove for the full camera orbit, with an inset dining surface.
    profile=[(3090,3200),(3090,990)]
    profile.extend((500+2590*sin(k*pi/88),669.-1270*cos(k*pi/88))for k in range(44,-1,-1))
    profile.append((0,-601))
    lathe(g,'Studio | wrap','Set | Wash',profile,num=232)
    lathe(g,'Table | round ivory','Set | Milk stone',[(0,-42),(457,-42),(460,-41),(461,-38),(461,-7),(460.5,-4),(459,-2),(455.6,-.5),(453,0),(0,0)],num=256)
    # A folded screen is soft in the out-of-focus background.
    from furnish import backdrop,tableware
    backdrop(g)
    tableware(root)
    w=bpy.data.worlds.new('First light | fill');s.world=w;w.use_nodes=True
    w.node_tree.nodes['Background'].inputs[0].default_value=col('c5d8df')
    w.node_tree.nodes['Background'].inputs[1].default_value=.19
    l=collection('61 ▪ Soft boxes / edge and fill',root)
    def soft(name,pos,aim,w,h,power,tint,spin=0):
        d=bpy.data.lights.new(name,'AREA')
        d.shape='RECTANGLE';d.size=w*S;d.size_y=h*S;d.energy=power;d.color=col(tint)[:3]
        o=object_(l,name,d,pos)
        q=(P(aim)-o.location).to_track_quat('-Z','Y')
        o.rotation_euler=(q@Euler((0,0,radians(spin))).to_quaternion()).to_euler()
        return o
    warm=shot>=3
    soft('01   /   Long window',(-370,-240,475),(0,0,120),306,513,7.5,'ffedce'if warm else'd8efff',28)
    soft('02   /   Bounce',(367,-278,225),(0,0,137),130,396,2.62,'fff0d8'if warm else'd6f6ff',-17)
    soft('03   /   Citrus rim',(253,302,439),(0,0,123),174,115,18.5 if warm else 14.25,'ffe1b9',12)
    soft('04   /   High strip',(-364,327,255),(0,0,137),123,460,5.68,'e3feff',-18)
    soft('05   /   Crown reflection',(54,-32,681),(0,0,85),299,169,3.29,'ffe7b9',33)
    d=bpy.data.lights.new('Sun | through screen','SUN')
    d.angle=radians(3.6);d.color=col('ffdeab')[:3];d.energy=2.32
    o=object_(l,'Sun | through screen',d,(460,690,662))
    o.rotation_euler=(P((0,0,75))-o.location).to_track_quat('-Z','Y').to_euler()
    for j in (-2,-1,0,1,2,3):
        o=box(g,'Window | cutter %02d'%j,'Polymer | Tire',(454+j*168,564,668),(61 if j!=0 else 89,16,977),.4,(0,-13,0))
        o.visible_camera=False;o.visible_glossy=False
    return l
# framing = focus target xyz, horizontal span, azimuth (0 faces control), elevation, focal length, aperture
CUES={
1:[(1,6,-16,97,575,-36,9,60,5.8),(57,2,-25,98,491,-13,9.5,64,7.55),(101,0,-80,104,247,6,10.9,70,9.25),(120,0,-114,101,214,11,10.8,73,10.5)],
2:[(1,0,-39,185,228,31,25,75,11),(54,2,-110,192,142,16.1,14,79,13.5),(76,2,-130,175,111,9.4,7.8,82,13.4),(120,5,-127,208,189,-3,3.9,78,18)],
3:[(1,-11,12,174,482,122,17.,58,11),(54,-13,44,228,616,89,19,62,11.5),(120,-5,45,226,572,45,27.5,65,12.8)],
4:[(1,-14,164.5,306,45,-25,6,80,18),(30,-14,163.5,297,48,-22,4,80,19),(54,-13,161,276,66,-19,6,80,20),(76,-8,123,217,133,-12,18,74,21),(101,2,53,151,123,-10,32,71,18),(120,5,28,152,88,-8,34,74,18)],
5:[(1,-30,-1,153,78,-14,23,73,23),(58,-5,6,153,55,-4,19,80,33),(120,25,-3,153,70,14,20,76,26)],
6:[(1,17,-2,158,120,1,42,68,14),(46,0,24,177,459,16,33,65,10),(98,-155,-69,209,1177,33,17.2,69,8.4),(120,-180,-89,206,1180,35,16,70,8.2)]
}
def curve(cues,t):
    # Shape-preserving Hermite curves avoid a speed jump at a waypoint.
    def value(i,j):
        def slope(k):return (cues[k+1][j]-cues[k][j])/(cues[k+1][0]-cues[k][0])
        if i<=0:return slope(0)
        if i>=len(cues)-1:return slope(len(cues)-2)*.47
        a=slope(i-1);b=slope(i)
        return 0. if a*b<=0 else 2*a*b/(a+b)
    for i in range(len(cues)-1):
        a=cues[i];b=cues[i+1]
        if t<=b[0]:
            dt=b[0]-a[0];k=(t-a[0])/dt
            return [mix(a[j],b[j],smooth(k))+dt*(k*(1-k)**2*value(i,j)-k*k*(1-k)*value(i+1,j)) for j in range(1,len(a))]
    return cues[-1][1:]
def camera(s,root,shot):
    g=collection('70 ▪ Camera / motion, focus pull',root)
    d=bpy.data.cameras.new('S%02d | Prime'%shot)
    cam=object_(g,'Mishi • S%02d'%shot,d);s.camera=cam
    d.lens=65;d.clip_start=.001;d.clip_end=12;d.sensor_width=36;d.dof.use_dof=True
    d.dof.aperture_blades=9;d.dof.aperture_ratio=1.
    d.display_size=.038;d.passepartout_alpha=.9
    marker=object_(g,'In focus • S%02d'%shot)
    marker.empty_display_type='SPHERE';marker.empty_display_size=.0028
    d.dof.focus_object=marker
    for t in range(1,121):
        x,y,z,span,ang,tilt,fl,stop=curve(CUES[shot],t)
        a=radians(ang);p=radians(tilt)
        v=V((cos(p)*sin(a),-cos(p)*cos(a),sin(p)))
        cen=V((x,y,z))
        pos=cen+v*(span*fl/36)
        cam.location=P(pos)
        cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
        focus=cen
        if shot==1:focus=(0,-127,102)
        if shot==2:
            focus=lerp((0,-109,207.),(-2,-143,173),smooth((t-51)/27))
            focus=lerp(focus,(0,-173,201),smooth((t-80)/22))
        if shot==3:focus=lerp((26,80,183),(8,56,205),smooth((t-2)/97))
        if shot==4:
            phi=radians(degrees(4,t));rel=mix(26.,70.9,smooth(max(0,min(1,(t-2)/75))**1.3))-158.
            focal=(-14,158+rel*cos(phi)-12*sin(phi),175-rel*sin(phi)-12*cos(phi))
            focus=lerp(focal,(x,y,151.7),smooth((t-57)/37))
        if shot==6:focus=lerp((0,-8,150),(0,-16,189),smooth((t-6)/65))
        marker.location=P(focus)
        d.lens=fl;d.dof.aperture_fstop=stop
        for ob,channel in [(cam,'location'),(cam,'rotation_euler'),(marker,'location'),(d,'lens'),(d,'dof.aperture_fstop')]:
            ob.keyframe_insert(channel,frame=t)
    for ob in (d,cam,marker):as_keys(ob)
    return cam
