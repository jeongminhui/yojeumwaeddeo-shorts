#!/usr/bin/env python3
"""Build media track, audio mix and final composite from timeline.json.

usage: build.py <workdir> media|audio|final|preview <args>
"""
import json, os, subprocess, sys

WORK = os.path.abspath(sys.argv[1])
STEP = sys.argv[2]
TL = json.load(open(os.path.join(WORK, os.environ.get('TIMELINE', 'timeline.json')), encoding='utf-8'))
FPS = TL['fps']
DUR = TL['duration']
MIX = os.path.join(WORK, 'src', 'mixkit')
BUILD = os.path.join(WORK, 'build')
os.makedirs(BUILD, exist_ok=True)
MW, MH = 1080, 960          # media window
MEDIA_TOP = 560


def run(cmd):
    print('$', ' '.join(cmd[:6]), '...')
    subprocess.run(cmd, check=True)


def probe_size(f):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                                   '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f]).decode().strip()
    w, h = out.split(',')
    return int(w), int(h)


def build_media():
    inputs, chains, labels = [], [], []
    for k, seg in enumerate(TL['media']):
        f0, f1 = round(seg['start'] * FPS), round(seg['end'] * FPS)
        n = f1 - f0
        lab = f'v{k}'
        if seg['type'] == 'clip':
            src = os.path.join(MIX, 'hd', seg['src'] + '.mp4')
            w, h = probe_size(src)
            s = max(MW / w, MH / h) * seg.get('zoom', 1.0)
            sw, sh = int(round(w * s / 2) * 2), int(round(h * s / 2) * 2)
            x = int(seg.get('cx', .5) * (sw - MW))
            y = int(seg.get('cy', .5) * (sh - MH))
            sp = seg.get('speed', 1.0)
            need = n / FPS * sp + 0.5
            idx = sum(1 for a in inputs if a == '-i')
            inputs += ['-ss', f"{seg['in']:.3f}", '-t', f'{need:.3f}', '-i', src]
            chains.append(
                f"[{idx}:v]setpts=(PTS-STARTPTS)/{sp},fps={FPS},"
                f"scale={sw}:{sh}:flags=lanczos,crop={MW}:{MH}:{x}:{y},"
                f"eq=contrast=1.04:saturation=1.08:gamma=0.98,"
                f"trim=end_frame={n},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[{lab}]")
        else:
            chains.append(f"color=c=0x151515:s={MW}x{MH}:r={FPS}:d={n / FPS:.4f},format=yuv420p,"
                          f"trim=end_frame={n},setpts=PTS-STARTPTS,setsar=1[{lab}]")
        labels.append(f'[{lab}]')
    fc = ';'.join(chains) + ';' + ''.join(labels) + f'concat=n={len(labels)}:v=1:a=0[out]'
    run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', fc, '-map', '[out]',
         '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-r', str(FPS),
         os.path.join(BUILD, 'media.mp4')])


def build_audio():
    """music is optional (timeline "music": null), voice is optional ("voice": {"file", "gainDb", "offset"})."""
    aud = os.path.join(MIX, 'audio')
    inputs = ['-f', 'lavfi', '-t', str(DUR + 0.5), '-i', 'anullsrc=r=48000:cl=stereo']
    chains = [f"[0:a]atrim=0:{DUR}[base]"]
    labs = ['[base]']
    m = TL.get('music')
    if m:
        inputs += ['-ss', str(m['offset']), '-t', str(DUR + 0.5), '-i', os.path.join(aud, m['file'])]
        i = inputs.count('-i') - 1
        chains.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={m['gainDb']}dB,"
                      f"afade=t=in:st=0:d=0.04,afade=t=out:st={DUR - 0.9:.2f}:d=0.9,atrim=0:{DUR}[mus]")
        labs.append('[mus]')
    v = TL.get('voice') or []
    if isinstance(v, dict):
        v = [v]
    for k, seg in enumerate(v):   # one file per sentence, placed at seg['t'] seconds
        inputs += ['-i', os.path.join(WORK, seg['file'])]
        i = inputs.count('-i') - 1
        ms = int(round(seg.get('t', seg.get('offset', 0)) * 1000))
        chains.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=80,"
                      f"volume={seg.get('gainDb', 0)}dB,adelay={ms}|{ms}[voi{k}]")
        labs.append(f'[voi{k}]')
    for k, s in enumerate(TL['sfx']):
        inputs += ['-i', os.path.join(aud, s['file'])]
        i = inputs.count('-i') - 1
        ms = int(round(s['t'] * 1000))
        chains.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={s['gainDb']}dB,"
                      f"adelay={ms}|{ms}[s{k}]")
        labs.append(f'[s{k}]')
    fc = ';'.join(chains) + ';' + ''.join(labs) + \
        f"amix=inputs={len(labs)}:normalize=0:duration=first,atrim=0:{DUR},alimiter=limit=0.89[a]"
    raw = os.path.join(BUILD, 'mix_raw.wav')
    run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', fc, '-map', '[a]', raw])
    if TL.get('loudnorm', True):
        # normalize to -14 LUFS (Shorts playback target), limiter keeps AAC peaks under 0 dBFS
        af = 'loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.63:level=false'
    else:
        af = 'alimiter=limit=0.63:level=false'
    run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', af, '-ar', '48000', os.path.join(BUILD, 'mix.wav')])


def build_final(out):
    ov = os.path.join(BUILD, 'ov', '%05d.png')
    fc = (f"color=c=black:s=1080x1920:r={FPS}:d={DUR}[bg];"
          f"[bg][0:v]overlay=0:{MEDIA_TOP}:shortest=1[b1];"
          f"[b1][1:v]overlay=0:0:shortest=1,format=yuv420p[v]")
    run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(BUILD, 'media.mp4'),
         '-framerate', str(FPS), '-i', ov, '-i', os.path.join(BUILD, 'mix.wav'),
         '-filter_complex', fc, '-map', '[v]', '-map', '2:a',
         '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
         '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', str(DUR), out])


def build_preview(times, out):
    """Composite overlay stills (rendered as t<time>.png) on media frames for a contact sheet."""
    tiles = []
    for t in times:
        frame = os.path.join(BUILD, f'pv_{t}.png')
        run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', os.path.join(BUILD, 'media.mp4'),
             '-i', os.path.join(BUILD, 'pv', f't{t}.png'),
             '-filter_complex', f"color=c=black:s=1080x1920:d=1[bg];[bg][0:v]overlay=0:{MEDIA_TOP}[b];[b][1:v]overlay=0:0",
             '-frames:v', '1', frame])
        tiles.append(frame)
    run(['convert', *tiles, '-resize', '360x640', '+append', out])


if STEP == 'media':
    build_media()
elif STEP == 'audio':
    build_audio()
elif STEP == 'final':
    build_final(sys.argv[3])
elif STEP == 'preview':
    build_preview(sys.argv[3].split(','), sys.argv[4])
