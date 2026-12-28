"""Build the six MISHI shots with Blender 4.5.18 LTS, no external plugins or fonts."""
import sys,argparse
sys.dont_write_bytecode=True
from pathlib import Path
src=Path(__file__).absolute().parent
sys.path.insert(0,str(src))
from atelier import *
import machine,stage
labels=['First light','Release','The plume','Condensation','Pearl','At table']
def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--shots',nargs='+',type=int,default=list(range(1,7)),choices=range(1,7))
    cli.add_argument('--root',type=Path,required=True,help='New folder for the rebuilt project files')
    a=cli.parse_args(sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else [])
    root=a.root.resolve()
    root.mkdir(exist_ok=False,parents=True)
    assert bpy.app.version==(4,5,18)
    for shot in a.shots:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.preferences.filepaths.save_version=0
        s=bpy.context.scene;s.name='MISHI   /   %02d   /   '%shot+labels[shot-1]
        s['Sequence']=shot;s['Runtime']='120 frames • 24 fps • 5.00 s'
        stage.setup(s,shot)
        rootC=collection('M I S H I    /    %02d'%shot)
        machine.model(rootC,shot)
        import grains,mist
        grains.fill(rootC)
        mist.add(s,rootC,shot)
        stage.studio(s,rootC,shot)
        cam=stage.camera(s,rootC,shot)
        if shot==6:
            import signature
            signature.title(s,rootC,cam)
        for k,v in [(1,'IN'),(60,'CHECK'),(120,'OUT')]:s.timeline_markers.new(v,frame=k)
        s.frame_set(60)
        bpy.context.view_layer.update()
        for z in bpy.data.screens:
            for pane in z.areas:
                for space in pane.spaces:
                    if space.type=='FILE_BROWSER' and space.params:
                        space.params.directory=b'//'+b'./'*200
                        space.params.directory=b'//'
                if pane.type=='VIEW_3D':
                    space=pane.spaces.active;space.clip_start=.0008;space.clip_end=12
                    space.region_3d.view_distance=.7;space.region_3d.view_location=(0.,0.,.16)
                    space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False
                    space.shading.show_object_outline=False
                    space.shading.color_type='MATERIAL';space.shading.show_cavity=True;space.shading.cavity_type='BOTH'
        print('MISHI SHOT',shot,'Object count',len(s.objects),'hinge',tuple(round(a,5)for a in bpy.data.objects['Anchor • '+machine.MAIN].matrix_world@P(machine.PIVOT)),flush=True)
        d=root/'01_project';d.mkdir(exist_ok=True)
        path=d/f'Mishi_S{shot:02d}.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
        print('Stored',path.name,path.stat().st_size,flush=True)
if __name__=='__main__': main()
