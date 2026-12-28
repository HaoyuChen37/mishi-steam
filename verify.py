#!/usr/bin/env python3
"""MISHI • strict offline verification of this specific delivery.
Python 3.10+ standard library. Optional --ffprobe also reads all presentation timestamps.
Use an untouched checkout. Run the separate Blender check for scene evaluation.
"""
import argparse
import csv
import hashlib
import json
import re
import struct
import subprocess
import sys
import wave
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIRS = '01_project 02_assets 03_cache 04_render 05_edit 06_audio 07_output 08_preview'.split()
SAMPLES = (40, 50, 58, 48, 52, 50)
SHOTS = ('First light', 'Release', 'The plume', 'Condensation', 'Pearl', 'At table')
FIXED = {
    'README.md', 'RIGHTS.md', 'DELIVERY.md', 'verify.py', 'shotlist.csv', 'manifest.json',
    '.gitattributes', '03_cache/mist.json', '05_edit/assemble.py', '02_assets/check_scene.py',
    '02_assets/replay.py', '06_audio/Mishi_Foley.wav', '06_audio/foley.py', '06_audio/cues.csv',
    '07_output/Mishi.mp4', '08_preview/Board.jpg', '08_preview/QC.json', '08_preview/index.html',
    '02_assets/source/kernels.csv'
}
FIXED |= {'02_assets/source/'+s+'.py' for s in
          'atelier boil compose furnish grains kernel_pack machine mist signature stage'.split()}

def need(ok, message):
    if not ok:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def load(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))

def table(name):
    with (ROOT / name).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))

def read_sums():
    sums = {}
    for line in (ROOT / 'SHA256SUMS').read_text(encoding='ascii').splitlines():
        need(re.fullmatch(r'[a-f0-9]{64}  [A-Za-z0-9._/-]+', line), 'Invalid SHA256SUMS record')
        name = line[66:]
        need(not set(name.split('/')) & {'', '.', '..'} and name not in sums, 'Invalid or repeated path')
        sums[name] = line[:64]
    return sums

def inventory():
    actual = set()
    folders = set()
    def walk(path):
        for p in path.iterdir():
            rel = p.relative_to(ROOT).as_posix()
            if rel == '.git':
                continue
            need(not p.is_symlink(), 'Symbolic link '+rel)
            if p.is_dir():
                if p.name == '__pycache__':
                    continue
                folders.add(rel)
                walk(p)
            else:
                if p.name in ('.DS_Store', 'Thumbs.db'):
                    continue
                need(p.is_file() and 0 < p.stat().st_size < 100_000_000, 'Missing, empty or oversized '+rel)
                actual.add(rel)
    walk(ROOT)
    return actual, folders

def row(i):
    a = f'{i:02d}'
    stem = '08_preview/shot_'+a+'/'
    return {
        'shot': 'S'+a, 'scene': f'MISHI   /   {a}   /   '+SHOTS[i-1],
        'project': f'01_project/Mishi_S{a}.blend', 'camera': 'Mishi • S'+a,
        'start': 1, 'end': 120, 'count': 120, 'fps': 24,
        'master_first': 120*(i-1)+1, 'master_last': 120*i,
        'in_s': (i-1)*5, 'out_exclusive_s': i*5, 'samples': SAMPLES[i-1],
        'exposure': -.91 if i == 4 else -.715 if i == 5 else -.75,
        'cache': f'03_cache/mist_S{a}.npz', 'frames': '04_render/shot_'+a+'/mishi_%04d.png',
        'preview': stem+'S'+a+'.mp4', 'contact': stem+'contact.jpg',
        'comparison': stem+'compare.png', 'edit_test': stem+'edit.jpg'
    }

def expected_files():
    paths = set(FIXED)
    for i in range(1, 7):
        a = row(i)
        paths.update(a[k] for k in ('project', 'cache', 'preview', 'contact', 'comparison', 'edit_test'))
        paths.update(a['frames'] % t for t in range(1, 121))
    return paths

def png(data, spec, t):
    # Check the CRC of every chunk, not just the file hash. Bound IDAT output
    # at one byte beyond exactly 720 filtered rows of non-interlaced RGB16.
    need(data.startswith(b'\x89PNG\r\n\x1a\n'), 'PNG magic')
    pos = 8
    tags = {}
    compressed = bytearray()
    header = struct.pack('>IIBBBBB', 1280, 720, 16, 2, 0, 0, 0)
    ended = False
    in_data = False
    while pos + 12 <= len(data):
        n, tag = struct.unpack_from('>I4s', data, pos)
        end = pos + 8 + n
        need(end + 4 <= len(data), 'Chunk length')
        need(zlib.crc32(data[pos+4:end]) == struct.unpack_from('>I', data, end)[0], 'Chunk CRC')
        body = data[pos+8:end]
        need(tag in (b'IHDR', b'eXIf', b'oFFs', b'pHYs', b'tEXt', b'IDAT', b'IEND'), 'Unexpected PNG chunk')
        need((tag == b'IHDR') == (pos == 8), 'IHDR order')
        if tag == b'IHDR':
            need(body == header, 'Expected 1280x720 RGB16 PNG')
        if tag == b'tEXt':
            key, value = body.split(b'\0', 1)
            need(key not in tags, 'Duplicate PNG metadata')
            tags[key] = value
        if tag == b'IDAT':
            need(not compressed or in_data, 'Non-consecutive IDAT')
            compressed.extend(body)
        in_data = tag == b'IDAT'
        pos = end + 4
        if tag == b'IEND':
            need(n == 0 and pos == len(data), 'Invalid IEND or trailing data')
            ended = True
            break
    need(ended and compressed, 'Incomplete PNG')
    need(set(tags) == {b'Frame', b'Camera', b'Scene', b'cycles.ViewLayer.samples',
                       b'cycles.ViewLayer.total_time', b'cycles.ViewLayer.render_time',
                       b'cycles.ViewLayer.synchronization_time'}, 'Unexpected metadata keys')
    for k, v in (('Frame', f'{t:03d}'), ('Scene', spec['scene']), ('Camera', spec['camera']),
                 ('cycles.ViewLayer.samples', str(spec['samples']))):
        need(tags.get(k.encode()) == v.encode('utf-8'), 'Wrong '+k+' in PNG')
    z = zlib.decompressobj()
    stride = 1 + 1280*6
    raw = z.decompress(compressed, stride*720 + 1)
    need(z.eof and not z.unused_data and not z.unconsumed_tail, 'Incomplete/multiple zlib streams')
    need(len(raw) == stride*720 and max(raw[::stride]) < 5, 'PNG row count/filter')
    return digest(raw)

def cache(i, path, info):
    need(info['shot'] == i and len(info['active']) == 120, 'Cache index')
    with zipfile.ZipFile(path) as z:
        need(z.namelist() == ['xyzr.npy'] and z.getinfo('xyzr.npy').file_size == 6512768,
             'Invalid NPZ content')
        content = z.read('xyzr.npy')
    need(content[:10] == b'\x93NUMPY\x01\x00v\x00' and content[10:128].strip() ==
         b"{'descr': '<f4', 'fortran_order': False, 'shape': (120, 3392, 4), }", 'NPY schema')
    raw = memoryview(content)[128:]
    need(digest(raw) == info['sha256_float32_le'], 'Cache payload checksum')
    live = []
    for t in range(120):
        block = raw[t*3392*16:(t+1)*3392*16]
        live.append(sum(1 for (r,) in struct.iter_unpack('<12xf', block) if r > 0))
    need(live == info['active'], 'Mismatched tracer counts')
    return sum(live)


def boxes(raw, name):
    pos = 0
    found = []
    while pos + 8 <= len(raw):
        size, tag = struct.unpack_from('>I4s', raw, pos)
        need(size >= 8 and pos + size <= len(raw), 'Invalid MP4 box')
        if tag == name:
            found.append(raw[pos+8:pos+size])
        pos += size
    need(pos == len(raw), 'Misaligned MP4 box')
    return found

def one(raw, name):
    targets = boxes(raw, name)
    need(len(targets) == 1, 'Expected a single '+name.decode()+' box')
    return targets[0]

def u32(raw, offset):
    return struct.unpack_from('>I', raw, offset)[0]

def movie(path, width, seconds, probe=False):
    # This parser targets the non-fragmented, short-duration FFmpeg outputs
    # in this delivery. Account for the AAC encoder delay using the edit list.
    file = memoryview(path.read_bytes())
    movie = one(file, b'moov')
    need(len(one(file, b'mdat')) > 0, 'Empty movie')
    h = one(movie, b'mvhd')
    need(h[0] == 0 and u32(h, 12) == 1000 and u32(h, 16) == seconds*1000, 'Wrong movie duration')
    tracks = boxes(movie, b'trak')
    need(len(tracks) == 2, 'Expected video and audio')
    for track, video in zip(tracks, (True, False)):
        media = one(track, b'mdia')
        h = one(media, b'mdhd')
        kind = one(media, b'hdlr')[8:12]
        scale = 24000 if video else 48000
        need(kind == (b'vide' if video else b'soun') and h[0] == 0 and u32(h, 12) == scale, 'Track type or timescale')
        timing = one(one(track, b'edts'), b'elst')
        need(timing[0] == 0 and u32(timing, 4) == 1 and u32(timing, 8) == seconds*1000, 'Wrong edit duration')
        sync = one(one(media, b'minf'), b'stbl')
        desc = one(sync, b'stsd')
        need(u32(desc, 4) == 1 and desc[12:16] == (b'avc1' if video else b'mp4a'), 'Unexpected codec')
        timing_rows = one(sync, b'stts')
        rows = list(struct.iter_unpack('>II', timing_rows[8:]))
        need(len(rows) == u32(timing_rows, 4) and sum(n for n,d in rows) == u32(one(sync, b'stsz'), 8), 'Sample count')
        need(sum(n*d for n,d in rows) == u32(h, 16), 'Wrong track length')
        if video:
            need(rows == [(seconds*24, 1000)], 'Wrong frame count or rate')
            need(struct.unpack_from('>HH', desc, 40) == (width, width*9//16), 'Video dimensions')
            key = one(sync, b'stss')
            nums = [v for (v,) in struct.iter_unpack('>I', key[8:])]
            need(len(nums) == u32(key, 4) and set(range(1, seconds*24+1, 120)) <= set(nums), 'Missing shot keyframe')
        else:
            need(struct.unpack_from('>H', desc, 32)[0] == 2 and u32(desc, 40) == 48000*65536, 'Expected 48k stereo')
            need(u32(h, 16) - u32(timing, 12) == seconds * 48000, 'Bad audio duration')
    if probe:
        result = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                                 '-show_entries', 'frame=best_effort_timestamp', '-of', 'json', str(path)],
                                check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        decoded = [int(x['best_effort_timestamp']) for x in json.loads(result.stdout)['frames']]
        need(decoded == list(range(0, seconds*24000, 1000)) and not result.stderr, 'Frame decode, order or timestamp')

def audio():
    cues = table('06_audio/cues.csv')
    need(len(cues) == 20, 'Foley list')
    for cue in cues:
        sample = int(cue['sample_0'])
        need(0 <= sample < 1440000 and abs(sample / 48000 - float(cue['time_s'])) < 1e-6, 'Sound timestamp')
        need(sample//240000 + 1 == int(cue['shot']), 'Wrong sound cut')
        need(abs(sample % 240000/2000 + 1 - int(cue['near_frame_1'])) <= .51, 'Sound frame')
    with wave.open(str(ROOT / '06_audio/Mishi_Foley.wav'), 'rb') as w:
        need(w.getparams()[:4] == (2, 3, 48000, 1440000) and w.getcomptype() == 'NONE', 'Audio format')
        need(len(w.readframes(1440000)) == 8640000, 'Truncated PCM')

def plans():
    meta = load('manifest.json')
    need(meta['project'] == 'Mishi' and meta['directories'] == DIRS and
         meta['blender'] == '4.5.18 LTS' and meta['fps'] == 24 and meta['length_frames'] == 720 and
         meta['resolution'] == [1280, 720] and meta['duration_s'] == 30, 'Wrong manifest')
    need(meta['rights']['third_party_assets'] == [] and meta['rights']['evidence'] == 'RIGHTS.md'
         and meta['rights']['attachment'] == 'DELIVERY.md' and meta['inventory'] == 'SHA256SUMS', 'Rights records')
    rows = table('shotlist.csv')
    need(len(rows) == len(meta['shots']) == 6, 'Missing shot')
    for i, (entry, spec) in enumerate(zip(rows, meta['shots']), 1):
        need(spec == {**row(i), 'title_zh': spec['title_zh'], 'action_zh': spec['action_zh']}, 'Shot metadata')
        need(entry == {k: str(v) for k, v in spec.items()}, f'Mismatch in shotlist row {i}')
    qc = load('08_preview/QC.json')
    need(qc['scene']['frames'] == 720 and qc['scene']['external_files'] == 0 and
         qc['scene']['active_slot_frames'] == 1027117 and qc['scene']['kernels'] == 5110, 'Scene check record')
    need(len(qc['replay']) == 6 and [x['shot'] for x in qc['replay']] == list(range(1, 7)), 'Replay check record')
    return qc

def main():
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('--ffprobe', action='store_true', help='Also decode all video frames using ffprobe on PATH.')
    a = cmd.parse_args()
    need(sys.version_info >= (3, 10), 'Use Python 3.10+')
    names, dirs = inventory()
    sums = read_sums()
    expected = expected_files()
    need(set(sums) == expected, 'Checksum list does not cover this delivery exactly')
    want = expected | {'SHA256SUMS'}
    need(names == want, f'Missing {sorted(want-names)[:3]}, extra {sorted(names-want)[:3]}')
    all_dirs = {p.as_posix() for name in want for p in Path(name).parents if p != Path('.')}
    need(dirs == all_dirs, 'Unexpected or missing directory')
    for name in sorted(sums):
        if not name.startswith('04_render/'):
            need(digest((ROOT / name).read_bytes()) == sums[name], 'Checksum '+name)
    qc = plans()
    audio()
    mist = load('03_cache/mist.json')
    need(mist['slots'] == 3392 and mist['fps'] == 24 and len(mist['shots']) == 6, 'Steam metadata')
    seen = set()
    active = 0
    for i in range(1, 7):
        s = row(i)
        record = qc['replay'][i-1]
        need(sums[s['project']] == record['project_sha256'], 'Reopen record project')
        active += cache(i, ROOT / s['cache'], mist['shots'][i-1])
        movie(ROOT / s['preview'], 640, 5, a.ffprobe)
        for t in range(1, 121):
            name = s['frames'] % t
            raw = (ROOT / name).read_bytes()
            need(digest(raw) == sums[name], 'Checksum '+name)
            try:
                key = png(raw, s, t)
            except ValueError as exc:
                raise ValueError(name+' '+str(exc)) from exc
            need(key not in seen, 'Repeated filtered pixels '+name)
            seen.add(key)
            if t in (1, 60, 120):
                need(sums[name] == record['frames'][str(t)]['master_sha256'], 'Reopen record frame')
    need(active == 1027117 and len(seen) == 720, 'Wrong frame totals')
    movie(ROOT / '07_output/Mishi.mp4', 1280, 30, a.ffprobe)
    print(f'MISHI inventory {len(want)} files {len(sums)} checksums 8 folders 6 projects')
    print('MISHI renders 6 x 120 = 720 RGB16 PNG 1280x720 CRC and scanlines OK')
    print('MISHI caches 6 x 120 x 3392 xyzr 1027117 active slot-frames')
    print('MISHI audio 1440000 stereo samples/channel 48000 Hz PCM24 20 cues')
    print('MISHI cuts 6 reviews 5 s each + H264/AAC 720 frames / 24 fps = 30 s')
    if a.ffprobe:
        print('MISHI decode 1440 video presentation timestamps OK')
    print('MISHI PASS')

if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, OSError, TypeError, IndexError, EOFError, wave.Error, zlib.error,
            struct.error, zipfile.BadZipFile, subprocess.SubprocessError) as problem:
        sys.exit('MISHI FAIL '+str(problem))

