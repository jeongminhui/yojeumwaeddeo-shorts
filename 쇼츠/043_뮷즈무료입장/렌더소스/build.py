#!/usr/bin/env python3
"""Build media track, audio mix and final composite from timeline.json.

usage: build.py <workdir> plates|media|audio|final|preview <args>
"""
import json, os, subprocess, sys

WORK = os.path.abspath(sys.argv[1])
STEP = sys.argv[2]
TL = json.load(open(os.path.join(WORK, 'timeline.json'), encoding='utf-8'))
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


def build_media(plates=None):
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
            base = (f"[{idx}:v]setpts=(PTS-STARTPTS)/{sp},fps={FPS},"
                    f"scale={sw}:{sh}:flags=lanczos,crop={MW}:{MH}:{x}:{y},")
            key = seg.get('key')
            if key:
                # green-screen screen → plain dark screen (no fake site / logo on it)
                chains.append(base + f"chromakey={key['color']}:{key.get('sim', 0.16)}:{key.get('blend', 0.06)},"
                              f"format=yuva420p[k{k}]")
                chains.append(f"color=c={key.get('fill', '0x10161D')}:s={MW}x{MH}:r={FPS}:d={need:.3f}[kb{k}]")
                chains.append(f"[kb{k}][k{k}]overlay=shortest=1,eq=contrast=1.04:saturation=1.08:gamma=0.98,"
                              f"trim=end_frame={n},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[{lab}]")
            else:
                chains.append(base +
                              f"eq=contrast=1.04:saturation=1.08:gamma=0.98,"
                              f"trim=end_frame={n},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[{lab}]")
        elif seg['type'] == 'image':
            # 040 추가: 실사 사진(공식 제품·보도 갈무리). crop=[x0,y0,x1,y1](원본 픽셀)로 고른 뒤
            # cover = 창을 가득 채움 / fit = 흐린 같은 사진 배경 위에 전체를 담음. z0→z1 천천히 밀기만 한다.
            src = os.path.join(WORK, 'src', 'img', seg['src'])
            idx = sum(1 for a in inputs if a == '-i')
            inputs += ['-loop', '1', '-framerate', str(FPS), '-t', f'{n / FPS + 0.2:.3f}', '-i', src]
            c = seg.get('crop')
            pre = f"[{idx}:v]format=rgb24," + (f"crop={c[2]-c[0]}:{c[3]-c[1]}:{c[0]}:{c[1]}," if c else '')
            z0, z1 = seg.get('z0', 1.0), seg.get('z1', 1.06)
            fx, fy = seg.get('fx', .5), seg.get('fy', .5)
            BW, BH = MW * 2, MH * 2
            if seg.get('fit'):
                chains.append(pre + f"split[a{k}][b{k}]")
                chains.append(f"[a{k}]scale={BW}:{BH}:force_original_aspect_ratio=increase,crop={BW}:{BH},boxblur=40:2,eq=brightness=-0.18[bg{k}]")
                chains.append(f"[b{k}]scale={BW}:{BH - 80}:force_original_aspect_ratio=decrease[fg{k}]")
                chains.append(f"[bg{k}][fg{k}]overlay=(W-w)*{seg.get('fitx', .5)}:(H-h)/2,setsar=1[im{k}]")
            else:
                chains.append(pre + f"scale={BW}:{BH}:force_original_aspect_ratio=increase:flags=lanczos,crop={BW}:{BH}:(iw-{BW})*{fx}:(ih-{BH})*{fy},setsar=1[im{k}]")
            chains.append(f"[im{k}]zoompan=z='{z0}+({z1}-{z0})*on/{max(n - 1, 1)}':x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}'"
                          f":d=1:s={MW}x{MH}:fps={FPS},eq=contrast=1.03:saturation=1.05,"
                          f"trim=end_frame={n},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[{lab}]")
        else:
            chains.append(f"color=c=0x151515:s={MW}x{MH}:r={FPS}:d={n / FPS:.4f},format=yuv420p,"
                          f"trim=end_frame={n},setpts=PTS-STARTPTS,setsar=1[{lab}]")
        labels.append(f'[{lab}]')
    fc = ';'.join(chains) + ';' + ''.join(labels) + f'concat=n={len(labels)}:v=1:a=0[out]'
    if plates:
        # 041 추가(4A): MP4를 만들지 않고 같은 그래프에서 컷별 한 프레임만 PNG로 뽑는다
        fc = fc[:-5] + ',select=' + "'" + '+'.join(f'eq(n,{n})' for n in plates) + "'" + '[out]'
        os.makedirs(os.path.join(BUILD, 'plates'), exist_ok=True)
        run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', fc, '-map', '[out]',
             '-fps_mode', 'passthrough', os.path.join(BUILD, 'plates', '%02d.png')])
        return
    run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', fc, '-map', '[out]',
         '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-r', str(FPS),
         os.path.join(BUILD, 'media.mp4')])


def build_audio():
    aud = os.path.join(MIX, 'audio')
    m = TL['music']
    inputs = ['-ss', str(m['offset']), '-t', str(DUR + 0.5), '-i', os.path.join(aud, m['file'])]
    chains = [f"[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={m['gainDb']}dB,"
              f"afade=t=in:st=0:d=0.04,afade=t=out:st={DUR - 0.9:.2f}:d=0.9,atrim=0:{DUR}[mus]"]
    labs = ['[mus]']
    for k, s in enumerate(TL['sfx']):
        inputs += ['-i', os.path.join(aud, s['file'])]
        ms = int(round(s['t'] * 1000))
        chains.append(f"[{k + 1}:a]aresample=48000,aformat=channel_layouts=stereo,volume={s['gainDb']}dB,"
                      f"adelay={ms}|{ms}[s{k}]")
        labs.append(f'[s{k}]')
    v = TL.get('voice')
    if v:
        k = len(TL['sfx']) + 1
        inputs += ['-i', os.path.join(WORK, 'src', 'voice', v['file'])]
        chains.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=80,"
                      f"acompressor=threshold=-22dB:ratio=3:attack=5:release=120:makeup=4,volume={v.get('gainDb', 0)}dB,"
                      f"apad,atrim=0:{DUR},asplit=2[vo][vsc]")
        if m.get('duck'):
            chains[0] = chains[0].replace('[mus]', '[mus0]')
            chains.append(f"[mus0][vsc]sidechaincompress=threshold={m.get('duckThreshold', 0.03)}:ratio={m.get('duckRatio', 5)}:attack=30:release=400:makeup=1[mus]")
        else:
            chains.append('[vsc]anullsink')
        labs.append('[vo]')
    fc = ';'.join(chains) + ';' + ''.join(labs) + \
        f"amix=inputs={len(labs)}:normalize=0:duration=first,atrim=0:{DUR},alimiter=limit=0.89[a]"
    raw = os.path.join(BUILD, 'mix_raw.wav')
    run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', fc, '-map', '[a]', raw])
    # two-pass-ish loudness: measure then normalize to -14 LUFS (Shorts playback target)
    run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af',
         'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', os.path.join(BUILD, 'mix.wav')])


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
elif STEP == 'plates':
    build_media([round((m['start'] + m['still']) * FPS) for m in TL['media']])
elif STEP == 'audio':
    build_audio()
elif STEP == 'final':
    build_final(sys.argv[3])
elif STEP == 'preview':
    build_preview(sys.argv[3].split(','), sys.argv[4])
