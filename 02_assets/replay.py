"""MISHI • independent move, re-open and material edit test.
Blender 4.5.18 LTS. Never writes to the delivery. Allow time for CPU renders.
Example, run from the delivery root:
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P 02_assets/replay.py -- --out ../MishiReplay --shots 2
Use --prepare-only for a fast dry run. Omit --shots to test all six.
"""
import argparse, hashlib, json, shutil, struct, sys
from pathlib import Path
import bpy

BASE = Path(__file__).resolve().parents[1]
SAMPLES = (40, 50, 58, 48, 52, 50)
# Change one colour swatch, leaving lighting, camera and geometry intact.
EDITS = (
    ('Jade | Glaze', 'Kiln colour', 2),
    ('Jade | Crown', 'Principled BSDF', None),
    ('Jade | Glaze', 'Kiln colour', 2),
    ('Steel | Radial', 'Range', 0),
    ('Pearl | 00', 'Pearly flecks', 1),
    ('Jade | Glaze', 'Kiln colour', 2),
)
TEST = (.54, .056, .021, 1.0)

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def open_scene(file, i):
    assert bpy.ops.wm.open_mainfile(filepath=str(file), load_ui=False, use_scripts=False) == {'FINISHED'}
    s = bpy.context.scene
    r = s.render
    assert s['Sequence'] == i and (s.frame_start, s.frame_end) == (1, 120)
    assert r.engine == 'CYCLES' and s.cycles.device == 'CPU' and s.cycles.samples == SAMPLES[i-1]
    assert (r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps, r.fps_base) == (1280, 720, 100, 24, 1)
    assert r.filepath == f'//../04_render/shot_{i:02d}/mishi_'
    assert not bpy.utils.blend_paths(absolute=True) and not len(bpy.data.libraries)
    assert not len(bpy.data.fonts) and not len(bpy.data.texts) and s.camera and s.camera.animation_data
    assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
    return s

def swatch(i, value=None):
    material, node, index = EDITS[i-1]
    n = bpy.data.materials[material].node_tree.nodes[node]
    if index is not None:
        item = n.color_ramp.elements[index]
        if value is not None:
            item.color = value
        return list(item.color)
    slot = n.inputs['Base Color']
    assert not slot.is_linked
    if value is not None:
        slot.default_value = value
    return list(slot.default_value)

def snap(s, frame, d, dry):
    s.frame_set(frame)
    out = d / f'F{frame:04d}.png'
    if dry:
        return None
    assert not out.exists() and not out.is_symlink()
    prev = s.render.filepath
    try:
        s.render.filepath = str(out)
        assert bpy.ops.render.render(write_still=True) == {'FINISHED'}
    finally:
        s.render.filepath = prev
    data = out.read_bytes()
    assert data.startswith(b'\x89PNG\r\n\x1a\n') and data.endswith(b'IEND\xaeB\x60\x82')
    assert struct.unpack_from('>IIBBBBB', data, 16) == (1280, 720, 16, 2, 0, 0, 0)
    assert b'Frame\0%03d' % frame in data and b'Scene\0MISHI   /   %02d' % s['Sequence'] in data
    return hashlib.sha256(data).hexdigest()

def exercise(i, dst, dry):
    folder = dst / f'S{i:02d}'
    copy = folder / 'relocated'
    trial = folder / 'changed'
    copy.mkdir(parents=True)
    trial.mkdir()
    source = BASE / '01_project' / f'Mishi_S{i:02d}.blend'
    assert source.is_file() and not source.is_symlink()
    moved = copy / 'source.blend'
    altered = trial / 'change.blend'
    fingerprint = sha(source)
    shutil.copyfile(source, moved)
    assert sha(moved) == fingerprint and not moved.samefile(source)
    s = open_scene(moved, i)
    s.frame_set(120)
    original = {str(t): snap(s, t, copy, dry) for t in (1, 60, 120)}
    s.frame_set(60)
    old = swatch(i)
    new = swatch(i, TEST)
    assert max(abs(x-y) for x, y in zip(old, new)) > .1
    bpy.context.preferences.filepaths.save_version = 0
    assert bpy.ops.wm.save_as_mainfile(filepath=str(altered), compress=True, relative_remap=False) == {'FINISHED'}
    assert sha(altered) != fingerprint
    s = open_scene(altered, i)
    assert swatch(i) == new
    edited = snap(s, 60, trial, dry)
    assert sha(moved) == sha(source) == fingerprint
    record = dict(shot=i, project_sha256=fingerprint, moved_hashes=original, external_paths=0,
                  material=EDITS[i-1][0], node=EDITS[i-1][1], index=EDITS[i-1][2],
                  before=old, after=new, changed_hash=edited, prepare_only=dry)
    (folder / 'replay.json').write_text(json.dumps(record, indent=2)+'\n', encoding='utf-8')
    print('MISHI_REPLAY', i, 'reopen_ok', 'edit_saved', 'images', 0 if dry else 4, flush=True)

def main():
    assert __debug__ and bpy.app.version == (4, 5, 18)
    args = argparse.ArgumentParser(description='Reopen and test editable copies in a new outside directory.')
    args.add_argument('--out', type=Path, required=True)
    args.add_argument('--shots', nargs='+', type=int, choices=range(1, 7), default=list(range(1, 7)))
    args.add_argument('--prepare-only', action='store_true')
    a = args.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    target = a.out.resolve()
    if target == BASE or BASE in target.parents or len(set(a.shots)) != len(a.shots):
        args.error('Please use a new folder outside the delivery and unique shot numbers')
    target.mkdir(parents=True, exist_ok=False)
    for i in a.shots:
        exercise(i, target, a.prepare_only)
    print('MISHI_REPLAY PASS', len(a.shots), 'shots', 'no_render' if a.prepare_only else 'rendered', flush=True)

if __name__ == '__main__':
    main()
