"""L05 서울역 마트 롱폼 렌더.

python3 -B render.py 자료폴더 [--preview] [--cache 폴더]
자료폴더에는 restore.py로 받은 사진·영상·음악·글꼴과 장별 Leda 원음(ch01~07.wav)이 있어야 한다.
장 사이 0.35초, 첫 목소리 0.2초, 마지막 목소리 뒤 1.6초 정지 후 6초 끝 화면(종료 화면 요소용).
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import wave

import numpy as np
from PIL import Image, ImageFilter

import graphics as art

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FPS = 30
LEAD, GAP, HOLD, OUTRO = 0.2, 0.35, 1.6, 6.0
OUTPUT = ROOT / '영상' / 'L05_SeoulMart_ko-KR_v1.mp4'
CREDITS = {
    'wm_Seoul_Station_West_Side.jpg': '사진: Minseong Ki · CC BY-SA 4.0 · Wikimedia Commons',
    "wm_AREX_Seoul_Station_building.jpg": '사진: Minseong Ki · CC BY-SA 4.0 · Wikimedia Commons',
    'wm_AREX_Seoul_Station_Terminal.jpg': '사진: 阿貴 · CC BY-SA 3.0 · Wikimedia Commons',
    'wm_AREX-Seoul_Stn-gate.jpg': '사진: IRTC1015 · 퍼블릭 도메인 · Wikimedia Commons',
    'wm_Lotte_mart_Sangmu.jpg': '사진: LERK · CC BY-SA 4.0 · Wikimedia Commons (롯데마트 상무점)',
    'fl_lottemart_watchsmart.jpg': '사진: watchsmart · CC BY 2.0 · Flickr (서울역 롯데마트, 2008)',
    'fl_myeongdong_crowd.jpg': '사진: el_ave · CC BY 2.0 · Flickr (명동)',
    'fl_korean_snackfoods.jpg': '사진: kawanet · CC BY 2.0 · Flickr',
    'fl_shin_ramyun.jpg': '사진: bigbirdz · CC BY 2.0 · Flickr',
    'fl_shibuya_damasio.jpg': '사진: J. Damasio · CC BY 2.0 · Flickr (도쿄 시부야)',
    'fl_shibuya_dtj.jpg': '사진: Dick Thomas Johnson · CC BY 2.0 · Flickr (도쿄 시부야)',
}


def wav_seconds(path):
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


def frame(t):
    return round(t * FPS)


def timeline(assets):
    timing = json.loads((HERE / 'timing.json').read_text(encoding='utf-8'))
    plan = json.loads((HERE / 'shots.json').read_text(encoding='utf-8'))
    clock, chapters, captions, shots = LEAD, [], [], []
    for key, info in timing.items():
        length = wav_seconds(assets / f'{key}.wav')
        chapters.append({'file': f'{key}.wav', 'time': round(clock, 3), 'length': round(length, 3)})
        cues = info['cues']
        for i, cue in enumerate(cues):
            end = cues[i + 1]['start'] if i + 1 < len(cues) else info['speech_end'] + 0.25
            captions.append({'id': f'{key}:{i}', 'start': clock + cue['start'], 'end': clock + end,
                             'text': cue['text'], 'highlight': plan['highlight'].get(f'{key}:{i}', [])})
        for shot in plan['chapters'][key]:
            at = cues[shot['cue']]['start'] if 'cue' in shot else shot['t']
            item = dict(shot, start=clock + at)
            item.pop('cue', None)
            item.pop('t', None)
            shots.append(item)
        clock += length + GAP
    voice_end = clock - GAP
    end = voice_end + HOLD
    shots.append({'graphic': 'outro', 'start': end})
    total = end + OUTRO
    # 내레이션이 쉬는 장 사이에도 자막은 다음 문장 전까지 둔다(0.35초 깜빡임 방지).
    for a, b in zip(captions, captions[1:]):
        if b['start'] - a['end'] < 0.6:
            a['end'] = b['start']
    return {'chapters': chapters, 'captions': captions, 'shots': shots,
            'voice_end': round(voice_end, 3), 'duration': round(total, 3)}


def units(tl):
    """컷과 자막이 바뀌는 모든 지점으로 잘라 한 조각에 화면 하나·자막 하나만 둔다."""
    total = frame(tl['duration'])
    marks = {0, total}
    for s in tl['shots']:
        marks.add(frame(s['start']))
    for c in tl['captions']:
        marks.add(frame(c['start']))
        marks.add(min(total, frame(c['end'])))
    marks = sorted(m for m in marks if 0 <= m <= total)
    out = []
    shot_frames = [frame(s['start']) for s in tl['shots']]
    for a, b in zip(marks, marks[1:]):
        if b <= a:
            continue
        idx = max(i for i, f in enumerate(shot_frames) if f <= a) if any(f <= a for f in shot_frames) else 0
        shot = tl['shots'][idx]
        shot_end = shot_frames[idx + 1] if idx + 1 < len(shot_frames) else total
        cap = next((c for c in tl['captions'] if frame(c['start']) <= a < frame(c['end'])), None)
        if shot.get('graphic') == 'outro':
            cap = None
        out.append({'n': len(out), 'from': a, 'frames': b - a, 'shot': idx, 'shot_from': shot_frames[idx],
                    'shot_frames': shot_end - shot_frames[idx], 'caption': cap})
    return out


def check(cmd, data=None):
    return subprocess.run(cmd, input=data, check=True, stdout=subprocess.PIPE).stdout


ENC = ['-c:v', 'libx264', '-crf', '21', '-maxrate', '2800k', '-bufsize', '5600k', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', str(FPS),
       '-video_track_timescale', '15360', '-an']


@__import__('functools').lru_cache(None)
def photo_base(path):
    img = Image.open(path).convert('RGB')
    scale = max(art.W * 1.2 / img.width, art.H * 1.2 / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    if scale > 1.3:
        img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    return img


def kb_frame(img, z, fx, fy):
    """사진 천천히 밀기: z는 화면 기준 확대율(1.0=꽉 참)."""
    # 보이는 영역은 원본에서 (W/zs, H/zs), zs = 꽉 차는 배율 × z
    zs = max(art.W / img.width, art.H / img.height) * z
    vw, vh = art.W / zs, art.H / zs
    cx = min(max(fx * img.width, vw / 2), img.width - vw / 2)
    cy = min(max(fy * img.height, vh / 2), img.height - vh / 2)
    box = (cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2)
    return img.resize((art.W, art.H), Image.BICUBIC, box=box)


def layer_for(tl, unit):
    shot = tl['shots'][unit['shot']]
    cap = unit['caption']
    tag = shot.get('tag')
    return art.overlay(cap['text'] if cap else '', cap['highlight'] if cap else (), shot.get('step'),
                       tl['tags'][tag] if tag else None, CREDITS.get(shot.get('photo')))


def encode(tl, unit, assets, cache):
    shot = tl['shots'][unit['shot']]
    key = json.dumps([unit, shot], sort_keys=True, ensure_ascii=False).encode()
    stamp = hashlib.sha256(key + (HERE / 'graphics.py').read_bytes() + (HERE / 'render.py').read_bytes()).hexdigest()
    dest = cache / f"{unit['n']:04d}.mp4"
    mark = dest.with_suffix('.sha')
    if dest.exists() and mark.exists() and mark.read_text() == stamp:
        return dest
    layer = layer_for(tl, unit)
    n = unit['frames']
    out = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y']
    if 'video' in shot:
        png = cache / f"{unit['n']:04d}.png"
        layer.save(png, compress_level=1)
        offset = shot['in'] + (unit['from'] - unit['shot_from']) / FPS
        out += ['-ss', f'{offset:.3f}', '-i', str(assets / shot['video']), '-i', str(png), '-filter_complex',
                f'[0:v]fps={FPS},scale={art.W}:{art.H}:force_original_aspect_ratio=increase:flags=bicubic,'
                f'crop={art.W}:{art.H},setsar=1,tpad=stop_mode=clone:stop_duration=10[bg];[bg][1:v]overlay=0:0',
                '-frames:v', str(n)] + ENC + [str(dest)]
        check(out)
    elif 'photo' in shot:
        img = photo_base(assets / shot['photo'])
        z0, z1, fx, fy = shot['kb']
        out += ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{art.W}x{art.H}', '-r', str(FPS), '-i', 'pipe:0',
                '-frames:v', str(n)] + ENC + [str(dest)]
        with subprocess.Popen(out, stdin=subprocess.PIPE) as proc:
            for k in range(n):
                p = (unit['from'] - unit['shot_from'] + k) / max(1, unit['shot_frames'] - 1)
                p = p * p * (3 - 2 * p)
                z = z0 + (z1 - z0) * p
                frame_img = kb_frame(img, z, fx, fy).convert('RGBA')
                frame_img.alpha_composite(layer)
                proc.stdin.write(frame_img.convert('RGB').tobytes())
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError(f"photo unit {unit['n']}")
    else:
        img = art.graphic(shot['graphic'], shot.get('phase', 0))
        img.alpha_composite(layer)
        png = cache / f"{unit['n']:04d}.png"
        img.convert('RGB').save(png, compress_level=1)
        out += ['-loop', '1', '-framerate', str(FPS), '-i', str(png), '-frames:v', str(n)] + ENC + [str(dest)]
        check(out)
    got = int(check(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                     'stream=nb_read_frames', '-of', 'csv=p=0', str(dest)]))
    if got != n:
        raise ValueError((unit['n'], got, n))
    mark.write_text(stamp)
    return dest


def voice_track(tl, assets, dest):
    rate = 24000
    total = np.zeros(round(tl['duration'] * rate), np.float32)
    for ch in tl['chapters']:
        with wave.open(str(assets / ch['file'])) as w:
            assert w.getframerate() == rate and w.getnchannels() == 1
            data = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        start = round(ch['time'] * rate)
        data[:120] *= np.linspace(0, 1, 120)
        data[-240:] *= np.linspace(1, 0, 240)
        total[start:start + len(data)] += data
    with wave.open(str(dest), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes((np.clip(total, -1, 1) * 32767).astype(np.int16).tobytes())


def loudness(path):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(path), '-af',
                          'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                         stderr=subprocess.PIPE, text=True).stderr
    return json.loads(out[out.rindex('{'):out.rindex('}') + 1])


def mix(tl, assets, cache):
    """목소리 -13 LUFS 안팎, 음악 gain -3dB 약한 덕킹(threshold 0.1, ratio 2), 전체 -14 LUFS."""
    voice = cache / 'voice.wav'
    voice_track(tl, assets, voice)
    music_len = tl['duration']
    graph = (f"[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[v][sc];"
             f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{music_len:.3f},"
             f"loudnorm=I=-24:TP=-3:LRA=11,volume=-3dB,"
             f"afade=t=out:st={music_len - 3.5:.3f}:d=3.5[m];"
             f"[m][sc]sidechaincompress=threshold=0.1:ratio=2:attack=20:release=300[duck];"
             f"[v][duck]amix=inputs=2:duration=first:normalize=0[out]")
    raw = cache / 'mix_raw.wav'
    check(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(voice), '-stream_loop', '-1',
           '-i', str(assets / '970.mp3'), '-filter_complex', graph, '-map', '[out]', '-t', f"{tl['duration']:.3f}",
           str(raw)])
    m = loudness(raw)
    final = cache / 'mix.wav'
    check(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(raw), '-af',
           f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
           f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
           f"aresample=48000", str(final)])
    return final


def srt_time(seconds):
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'


def write_meta(tl):
    (HERE / 'timeline.json').write_text(json.dumps(tl, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    blocks = [f"{i}\n{srt_time(c['start'])} --> {srt_time(c['end'] - 0.03)}\n{c['text']}"
              for i, c in enumerate(tl['captions'], 1)]
    (ROOT / '자막').mkdir(exist_ok=True)
    (ROOT / '자막' / 'L05_ko-KR.srt').write_text('\n\n'.join(blocks) + '\n', encoding='utf-8')


def storyboard(tl, us, assets, dest):
    picks, seen = [], set()
    for u in us:
        if u['shot'] not in seen:
            seen.add(u['shot'])
            picks.append(u)
    cols, w, h = 6, 320, 180
    board = Image.new('RGB', (cols * w, -(-len(picks) // cols) * (h + 4)), (40, 40, 40))
    for i, u in enumerate(picks):
        shot = tl['shots'][u['shot']]
        if 'video' in shot:
            raw = check(['ffmpeg', '-v', 'error', '-ss', str(shot['in'] + 0.5), '-i', str(assets / shot['video']),
                         '-vf', f'scale={art.W}:{art.H}:force_original_aspect_ratio=increase,crop={art.W}:{art.H}',
                         '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
            img = Image.frombytes('RGB', (art.W, art.H), raw).convert('RGBA')
        elif 'photo' in shot:
            img = kb_frame(photo_base(assets / shot['photo']), shot['kb'][0], shot['kb'][2], shot['kb'][3]).convert('RGBA')
        else:
            img = art.graphic(shot['graphic'], shot.get('phase', 0))
        img.alpha_composite(layer_for(tl, u))
        board.paste(img.convert('RGB').resize((w, h)), (i % cols * w, i // cols * (h + 4)))
    board.save(dest, quality=85)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('assets', type=Path)
    parser.add_argument('--cache', type=Path, default=Path(tempfile.gettempdir()) / 'l05-seoulmart')
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    art.FONTS = args.assets
    tl = timeline(args.assets)
    tl['tags'] = json.loads((HERE / 'shots.json').read_text(encoding='utf-8'))['tags']
    us = units(tl)
    write_meta(tl)
    print(len(tl['shots']), 'shots', len(us), 'units', tl['duration'], 's', flush=True)
    (ROOT / '미리보기').mkdir(exist_ok=True)
    if args.preview:
        storyboard(tl, us, args.assets, ROOT / '미리보기' / 'storyboard.jpg')
        return
    args.cache.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        clips = list(pool.map(lambda u: encode(tl, u, args.assets, args.cache), us))
    concat = args.cache / 'clips.txt'
    concat.write_text(''.join(f"file '{c.name}'\n" for c in clips))
    audio = mix(tl, args.assets, args.cache)
    OUTPUT.parent.mkdir(exist_ok=True)
    check(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(concat),
           '-i', str(audio), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-cutoff', '18000', '-movflags', '+faststart',
           '-shortest', str(OUTPUT)])
    print(OUTPUT)


if __name__ == '__main__':
    main()
