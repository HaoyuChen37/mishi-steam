"""MISHI • cuts only. Rebuild a new master or a single review clip.
Python 3.10+, FFmpeg with PNG decoder, libx264 and native AAC. No shell.
"""
from pathlib import Path
import argparse, subprocess as sp, sys, shutil, wave, struct
ROOT=Path(__file__).resolve().parents[1]
HEAD=b'\x89PNG\r\n\x1a\n'+struct.pack('>I4sIIBBBBB',13,b'IHDR',1280,720,16,2,0,0,0)
def check_source(base,shots):
    frames=[]
    for i in shots:
        d=base/'04_render'/f'shot_{i:02d}'
        expected=[d/f'mishi_{j:04d}.png'for j in range(1,121)]
        if not d.is_dir() or d.is_symlink():raise ValueError(f'Shot {i} is missing')
        if {f.name for f in d.iterdir() if f.suffix.lower()=='.png'}!={f.name for f in expected}:
            raise ValueError(f'Expect frames 0001–0120 in shot {i}')
        for f in expected:
            if f.is_symlink() or not f.is_file():raise ValueError(f'Not a regular file in shot {i}')
            with f.open('rb') as h:
                if h.read(len(HEAD))!=HEAD:raise ValueError(f'Expected RGB16 1280×720 in shot {i} {f.name}')
        frames.extend(expected)
    sound=base/'06_audio'/'Mishi_Foley.wav'
    if sound.is_symlink() or not sound.is_file():raise ValueError('Missing PCM effects')
    with wave.open(str(sound),'rb') as w:
        if w.getparams()[:4]!=(2,3,48000,1440000):raise ValueError('30 seconds of 48 kHz stereo 24-bit PCM are required')
    return frames,sound
def resample(width):
    if width not in (1280,768,640,512):raise ValueError('Unexpected viewing width')
    # AgX has been applied by Blender. Convert the encoded RGB samples once to
    # video-range YUV with the BT.709 matrix; no second creative look or LUT.
    return (f'scale={width}:{width*9//16}:flags=lanczos+accurate_rnd+full_chroma_int'
            ':in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1')
def command(audio,out,shots,width):
    ff=shutil.which('ffmpeg')
    if not ff:raise SystemExit('FFmpeg was not found on PATH')
    if not (tuple(shots)==tuple(range(1,7)) or len(shots)==1 and 1<=shots[0]<=6):raise ValueError('Invalid cut')
    if out.exists() or out.is_symlink():raise FileExistsError(out.name)
    small=width<1280
    start=(shots[0]-1)*5
    force=','.join(str(j*5) for j in range(len(shots)))
    return [ff,'-hide_banner','-loglevel','error','-nostdin','-xerror','-n','-filter_threads','2',
        '-f','image2pipe','-threads','2','-framerate','24','-vcodec','png','-i','pipe:0',
        '-ss',str(start),'-t',str(len(shots)*5),'-i',str(audio),'-map','0:v:0','-map','1:a:0',
        '-map_metadata','-1','-map_chapters','-1','-vf',resample(width),
        '-c:v','libx264','-threads:v','3','-profile:v','high','-pix_fmt','yuv420p','-preset','medium' if small else 'slow',
        '-crf','25' if small else '15','-g','48' if small else '120','-force_key_frames',force,
        '-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-color_range','tv',
        '-video_track_timescale','24000','-c:a','aac','-ar','48000','-b:a','112k' if small else '192k',
        '-movflags','+faststart',str(out)]
def stream(cmd,paths):
    # Send bytes in shot order. Asset paths, timestamps and commands are not
    # part of the output video metadata.
    with sp.Popen(cmd,stdin=sp.PIPE) as proc:
        try:
            for p in paths:
                data=p.read_bytes()
                if len(data)<45 or not data.startswith(b'\x89PNG\r\n\x1a\n') or not data.endswith(b'IEND\xaeB\x60\x82'):
                    raise ValueError('Not a complete PNG '+p.name)
                proc.stdin.write(data)
        finally:
            proc.stdin.close()
        code=proc.wait()
        if code:raise sp.CalledProcessError(code,cmd)
def encode(base,out,shots=(1,2,3,4,5,6),width=1280):
    paths,sound=check_source(base,shots)
    stream(command(sound,out,shots,width),paths)
    print('MISHI',out.name,len(paths),'frames at 24 fps',len(paths)//24,'s',width,'px',flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description='Conform the Mishi delivery into a new directory.')
    ap.add_argument('--out',type=Path,required=True,help='New output directory')
    ap.add_argument('--shot',type=int,choices=range(1,7),help='Encode only the selected 5-second preview')
    ap.add_argument('--reviews',action='store_true',help='Also create six low-bitrate review clips')
    opt=ap.parse_args()
    if opt.shot and opt.reviews:ap.error('Choose either one preview or the full cut with reviews')
    shots=[opt.shot] if opt.shot else list(range(1,7))
    check_source(ROOT,shots)
    if not shutil.which('ffmpeg'):raise SystemExit('Install FFmpeg with PNG, libx264 and AAC')
    out=opt.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    if not opt.shot:encode(ROOT,out/'Mishi.mp4')
    if opt.reviews or opt.shot:
        for i in shots:encode(ROOT,out/f'S{i:02d}.mp4',[i],640)

