"""MISHI • run under Blender 4.5.18. No saves or network. Requires the supplied scene files.
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P 02_assets/check_scene.py
"""
import sys,math,json,hashlib,csv,collections
from pathlib import Path
from itertools import product
import bpy, numpy as np
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
BASE=Path(__file__).resolve().parents[1]
assert __debug__ and bpy.app.version==(4,5,18)
assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
def result(name,**row):
    print('MISHI_QC',name,json.dumps(row,separators=(',',':'),sort_keys=True),flush=True)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def src(i):return BASE/'01_project'/('Mishi_S%02d.blend'%i)
def angle(obj):
    q=obj.matrix_world
    return math.degrees(math.atan2(-q[2][1],q[1][1]))
def bounds(v):
    return tuple((min(a),max(a))for a in zip(*v))
def within(a,b):
    return all(i[0]<=j[1] and j[0]<=i[1]for i,j in zip(a,b))
def mechanics(scene,anchors):
    # Surface crossings between *different* moving groups, not intersections
    # inside a welded assembly. Excludes water, curves, rice and backdrop.
    deps=bpy.context.evaluated_depsgraph_get()
    def rest(o):
        m=o.evaluated_get(deps).data
        v=[o.matrix_basis@a.co for a in m.vertices]
        return v,[tuple(a.vertices) for a in m.polygons],bounds(v)
    parts=[]
    for ob in scene.objects:
        if (ob.type!='MESH' or not ob.users_collection or ob.users_collection[0].name[:2] not in ('10','11','12','13','20','21','22')):continue
        k=anchors.index(ob.parent)+1 if ob.parent in anchors else 0
        parts.append((ob,k,*rest(ob)))
    def make(choices):
        nodes=[]
        for obj,k,v,f,bb in parts:
            if k not in choices:continue
            if k:
                if obj.name=='Key | return pad':v,f,bb=rest(obj)
                mat=anchors[k-1].matrix_world.copy()
                bb=bounds([mat@V(p) for p in product(*bb)])
            else:mat=M.Identity(4)
            nodes.append([obj.name,k,v,f,bb,mat,None])
        return nodes
    fixed=make((0,))
    def bvh(row):
        if row[6]==None:row[6]=BVHTree.FromPolygons([row[5]@x for x in row[2]],row[3])
        return row[6]
    def inspect():
        moving=make((1,2,3))
        for j,a in enumerate(moving):
            for b in fixed+moving[:j]:
                if a[1]!=b[1] and within(a[4],b[4]):
                    assert not bvh(a).overlap(bvh(b)),('Surface overlap',scene.frame_current,a[0],b[0])
    assert {p[1] for p in parts}=={0,1,2,3}
    return inspect,len(parts)
def kernels(ref):
    d=bpy.data
    g=d.objects['Pearls • 5110 kernels']
    m=g.data
    assert g.modifiers[0].type=='NODES' and g.modifiers[0].show_render and len(m.vertices)==5110
    assert len(next(c for c in d.collections if c.name.startswith('31 ')).objects)==9
    err=0.
    for name,q,scale in [('position',0,1000.),('axis',3,1.),('size',6,1.)]:
        x=np.empty((len(m.vertices),3),np.float32)
        m.attributes[name].data.foreach_get('vector',x.ravel())
        err=max(err,float(np.max(np.abs(x*scale-ref[:,q:q+3]))))
    v=np.empty(len(m.vertices),np.int32)
    m.attributes['kind'].data.foreach_get('value',v)
    assert np.array_equal(v,ref[:,9]) and set(v)==set(range(9)) and err<.00004
    return err
def paths(s,i):
    r=s.render
    assert (s.frame_start,s.frame_end,s.frame_step,r.fps,r.fps_base)==(1,120,1,24,1.)
    assert r.engine=='CYCLES'and (r.resolution_x,r.resolution_y,r.resolution_percentage)==(1280,720,100)
    assert (r.image_settings.file_format,r.image_settings.color_mode,r.image_settings.color_depth)==('PNG','RGB','16')
    assert not r.use_stamp and not r.use_stamp_filename
    assert (s.view_settings.view_transform,s.view_settings.look)==('AgX','AgX - Medium High Contrast')
    assert s.cycles.samples==(40,50,58,48,52,50)[i-1] and s.cycles.use_denoising
    assert r.filepath=='//../04_render/shot_%02d/mishi_'%i
    target=BASE/'04_render'/('shot_%02d'%i)/'mishi_0060.png'
    assert Path(bpy.path.abspath(r.frame_path(frame=60))).resolve()==target.resolve()
    assert not bpy.utils.blend_paths(absolute=True)
    assert not any(len(x) for x in (bpy.data.libraries,bpy.data.images,bpy.data.fonts,bpy.data.texts,bpy.data.movieclips,bpy.data.sounds))
    assert not any(o.type=='FONT' for o in s.objects)
def audit(i,ref,meta):
    assert bpy.ops.wm.open_mainfile(filepath=str(src(i)),load_ui=False,use_scripts=False)=={'FINISHED'}
    d=bpy.data;s=bpy.context.scene
    assert len(d.scenes)==1 and s['Sequence']==i
    paths(s,i)
    s.frame_set(1)
    max_error=kernels(ref)
    holder=d.objects['Mishi | Control rig']
    axisnames=['01  |  Lid','02  |  Key','03  |  Bolt']
    assert list(holder.pose.bones.keys())==axisnames and holder.animation_data.action
    anchors=[d.objects['Anchor • '+name] for name in axisnames]
    assert all(x.parent==holder and x.parent_type=='BONE' and x.parent_bone==name for x,name in zip(anchors,axisnames))
    pivot=V((0,.158,.175))
    assert (holder.data.bones[axisnames[0]].head_local-pivot).length<.000001
    if i in (2,3):motion,partcount=mechanics(s,anchors)
    c=s.camera
    assert c.type=='CAMERA'and c.data.dof.use_dof and c.data.dof.focus_object
    assert c.animation_data.action and c.data.animation_data.action
    a=meta['shots'][i-1]
    with np.load(BASE/'03_cache'/('mist_S%02d.npz'%i),allow_pickle=False)as z:raw=z['xyzr']
    n=meta['slots']
    assert raw.shape==(120,n,4) and np.all(np.isfinite(raw)) and np.min(raw[:,:,3])>=0.
    assert a['shot']==i and sha(raw.astype('<f4').tobytes())==a['sha256_float32_le']
    live=(raw[:,:,3]>0).sum(axis=1)
    assert live.tolist()==a['active']
    if i==1:
        assert not np.any(raw) and 'Steam | Tracer bake' not in d.objects
    else:
        cloud=d.objects['Steam | Tracer bake']
        assert cloud['Baked xyzr in mm | SHA256']==a['sha256_float32_le']
        assert len(cloud.data.vertices)==2*n and cloud.modifiers[0].type=='NODES'
        assert cloud.modifiers[0].show_render
        gn=cloud.modifiers[0].node_group
        assert sum(x.bl_idname=='GeometryNodePointsToVolume' for x in gn.nodes)==1
        keys=cloud.data.shape_keys
        assert not keys.use_relative and len(keys.key_blocks)==120 and keys.animation_data.action
        buf=np.empty((2*n,3),np.float32)
    data=[];camera=[];beads=[];seek={};last=0
    md=0.;err=0.;clr=999.
    for t in range(1,121):
        s.frame_set(t)
        if i in (2,3):motion()
        h=anchors[0].matrix_world
        md=max(md,(h@pivot-pivot).length*1000)
        press,bolt=[(h.inverted()@x.matrix_world).translation*1000. for x in anchors[1:]]
        p=c.matrix_world.translation;f=c.data.dof.focus_object.matrix_world.translation
        q=c.matrix_world.to_quaternion()
        assert (.001<p.length<5.) and q.magnitude>.99 and (f-p).dot(q@V((0,0,-1)))>.05
        camera.append([*p,*q,c.data.lens,c.data.dof.aperture_fstop])
        beads.append(d.objects['Runoff | A'].matrix_world.translation.z)
        deg=angle(anchors[0])
        if i!=1:
            assert abs(keys.eval_time-10.*(t-1))<.0005
            key=keys.key_blocks[t-1]
            # Absolute keys are built from successive float steps in Blender.
            # 0.002 time units is 0.0002 of a frame on this ten-unit lattice.
            assert key.interpolation=='KEY_LINEAR'and abs(key.frame-10.*(t-1))<.002
            key.data.foreach_get('co',buf.ravel())
            err=max(err,float(np.max(np.abs(buf[:n]*1000.-raw[t-1,:,:3]))),float(np.max(np.abs(buf[n:,0]*1000.-raw[t-1,:,3]))))
            assert not buf[n:,1:].any()
        if live[t-1]>0:
            x,y,z,r=raw[t-1][raw[t-1,:,3]>0].astype(float).T
            v=math.radians(deg);y-=158.;z-=175.
            localZ=y*math.sin(v)+z*math.cos(v)
            localY=y*math.cos(v)-z*math.sin(v)+158.
            margin=np.maximum(np.sqrt(x*x+localY*localY)-141.,-14.2-localZ)-r
            clr=min(clr,float(np.min(margin)))
            last=t
        data.append([deg,float(-press[2]),float(bolt[1])])
        if t in (1,60,120):
            seek[t]=[*camera[-1],*data[-1],0. if i==1 else keys.eval_time]
    assert md<.001 and err<.00015 and clr>.437
    # Dependence on playback order would be a delivery failure.
    for t in (120,1,60,120,60,1):
        s.frame_set(t)
        h=anchors[0].matrix_world
        press,bolt=[(h.inverted()@x.matrix_world).translation*1000. for x in anchors[1:]]
        row=[*c.matrix_world.translation,*c.matrix_world.to_quaternion(),c.data.lens,c.data.dof.aperture_fstop,angle(anchors[0]),-press[2],bolt[1],0. if i==1 else keys.eval_time]
        assert np.max(np.abs(np.asarray(row)-seek[t]))<.0002
    a,k,l=np.asarray(data).T
    motion_mm=np.linalg.norm(np.diff(np.asarray(camera)[:,:3],axis=0),axis=1)*1000
    assert np.all(np.isfinite(np.array(camera)))and np.min(motion_mm)>.001 and np.max(motion_mm)<84.
    extra={}
    if i in (2,3):extra.update(rigid_groups=4,hard_parts=partcount,crossings=0,tested_frames=120)
    if i==2:
        bottom=int(np.where(k>2.849)[0][0]+1)
        latch=int(np.where(l>4.299)[0][0]+1)
        lift=int(np.where(a>.005)[0][0]+1)
        plume=int(np.nonzero(live)[0][0]+1)
        assert (bottom,latch,lift,plume)==(45,59,74,87)
        extra.update(key_down=bottom,bolt_clear=latch,lid_lifts=lift,first_mist=plume)
    if i==3:assert np.max(a)<98.3 and abs(a[-1]-97.4)<.01
    if i==4:
        dz_mm=(beads[0]-beads[-1])*1000
        assert 43.<dz_mm<46.
        extra['drop_mm']=round(dz_mm,3)
    if i==6:
        assert 88<=last<112 and len(next(c for c in d.collections if c.name.startswith('80 ')).objects)>12
        extra['last_mist']=last
    result('shot',i=i,objects=len(s.objects),samples=s.cycles.samples,frames=120,rig=3,
        angle_deg=[round(float(a[0]),3),round(float(a[-1]),3)],pivot_mm=round(md,7),grain_err=round(max_error,7),
        active_slot_frames=int(live.sum()),bake_mm=round(err,7),seek_frames=[120,1,60,120,60,1],
        motion_min_mm=round(float(motion_mm.min()),4),motion_max_mm=round(float(motion_mm.max()),4),**extra)
    return a[0],a[-1],int(live.sum()),md,err
def main():
    r=np.loadtxt(BASE/'02_assets/source/kernels.csv',delimiter=',')
    assert r.shape==(5110,10)and np.all(np.isfinite(r))
    meta=json.loads((BASE/'03_cache/mist.json').read_text(encoding='utf8'))
    scores=[audit(i,r,meta)for i in range(1,7)]
    assert all(abs(scores[i][1]-scores[i+1][0])<.01 for i in range(5))
    result('PASS',shots=6,frames=720,seconds=30,external_files=0,kernels=5110,forms=9,mechanical_frames=240,
        active_slot_frames=sum(j[2]for j in scores),peak_pivot_mm=round(max(j[3]for j in scores),7),peak_cache_error_mm=round(max(j[4]for j in scores),7))
if __name__=='__main__':main()

