"""이미 뽑아 둔 재편집본을 새 음향·속도 기준(쇼츠/롱폼)으로 다시 뽑는다.

컷과 화면은 그대로 두고 음성 쉼만 기준 길이로 바꾼다. 영상은 그 시간 변화만큼만 다시 시간축을
맞추고, 음악·효과음은 완성본에서 음성을 빼 되살린 뒤 같은 시간축으로 옮겨 다시 얹는다.

    python3 tools/audio/conform.py \
        --media 쇼츠/023_.../영상/023_ko-KR_v3.mp4 \
        --voice 쇼츠/023_.../내레이션/023_ko-KR_편집음성_v3.wav \
        --timeline 쇼츠/023_.../편집/timeline_v3.json \
        --format shorts --chars 153 --out 작업폴더

쉼은 편집 음성에서, 음압은 완성본에서 잰다(tools/longform/audio_audit.py와 같은 자).
"""
import argparse, json, math, subprocess as sp, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy import signal, ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import standard

R = 48000


# ---------------------------------------------------------------- 입출력

def decode(path, sr=R):
    raw = sp.check_output(['ffmpeg', '-v', 'error', '-i', str(path), '-vn', '-f', 'f32le', '-ac', '2', '-ar', str(sr), '-'])
    return np.frombuffer(raw, 'f4').reshape(-1, 2).copy()


def read_wav(path):
    sr, y = wavfile.read(path)
    y = y.astype('f4') / 32768 if y.dtype == np.int16 else y.astype('f4')
    return sr, (y.mean(axis=1) if y.ndim == 2 else y)


def write_wav(path, x, sr=R, mono=False):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    y = np.clip(x, -1, 1)
    wavfile.write(path, sr, (y * 32767).astype('int16'))


def atempo(x, sr, factor, tmp_dir):
    """편당 단일 배속. ffmpeg atempo는 음높이를 유지한다."""
    if abs(factor - 1) < 1e-4:
        return np.asarray(x, dtype='f4')
    src = Path(tmp_dir) / 'stretch_in.wav'; dst = Path(tmp_dir) / 'stretch_out.wav'
    write_wav(src, x, sr)
    sp.run(['ffmpeg', '-y', '-v', 'error', '-i', str(src), '-af', f'atempo={factor:.6f}', str(dst)], check=True)
    return read_wav(dst)[1]


# ---------------------------------------------------------------- 시간 늘이기

def wsola(x, factor, sr, frame_ms=40, tol_ms=12):
    """WSOLA(파형 유사도 정렬 중첩) — 음높이를 건드리지 않고 길이만 factor배로."""
    x = np.asarray(x, dtype='f4')
    if abs(factor - 1) < 1e-4:
        return x
    F = max(512, int(sr * frame_ms / 1000) // 2 * 2); Hs = F // 2; Ha = max(1, int(round(Hs / factor)))
    win = np.sin(np.linspace(0, np.pi, F, endpoint=False)) ** 2
    win = win.astype('f4')
    n_out = int(round(len(x) * factor))
    out = np.zeros(n_out + F + Ha, 'f4'); norm = np.zeros(n_out + F + Ha, 'f4')
    tol = max(4, int(sr * tol_ms / 1000))
    pos = 0; anchor = 0
    while pos < n_out:
        if anchor + F > len(x):
            anchor = max(0, len(x) - F)
        if anchor > tol and anchor + F <= len(x):
            ref = x[anchor:anchor + F:8]
            best, bs = -1e18, anchor
            for c in range(max(0, anchor - tol), min(len(x) - F, anchor + tol) + 1, 4):
                sc = float(np.dot(ref, x[c:c + F:8]))
                if sc > best:
                    best, bs = sc, c
            anchor = bs
        seg = x[anchor:anchor + F]
        seg = np.pad(seg, (0, max(0, F - len(seg))))[:F]
        out[pos:pos + F] += seg * win
        norm[pos:pos + F] += win
        pos += Ha; anchor += Hs
    m = norm > 1e-3
    out[m] /= norm[m]
    return out[:n_out].astype('f4')


# ---------------------------------------------------------------- 쉼 계획

def speech_rate(voice_path, profile, chars):
    det = profile['pacing']['silence_detect']
    dur = standard.measure_file(voice_path)['duration']
    speech = dur - standard.silences_file(voice_path, det['noise_db'], det['min_sec'])['total']
    return chars / max(1e-3, speech)


def plan(voice_path, sr, profile, factor=1.0, count=None):
    """편집 음성의 쉼을 기준 길이로 바꿀 구간표 (종류, 옛 시작, 옛 끝, 새 시작, 새 길이)."""
    det = profile['pacing']['silence_detect']
    dur = standard.measure_file(voice_path)['duration']
    pacing = profile['pacing']
    plan_det = pacing.get('plan', {})
    cand = standard.silences_file(voice_path, det['noise_db'], plan_det.get('min_sec', det['min_sec']))['spans']
    cand = [(s, e) for s, e in cand if s > 0.05 and e < dur - 0.05]
    lo, hi = pacing['pause_sec']
    chapter = pacing.get('chapter_silence_sec')
    keep = set()
    if plan_det.get('ratio_center') and cand:
        n = count if count is not None else int(round(plan_det['ratio_center'] * dur / plan_det['pause_center']))
        n = max(0, min(len(cand), n))
        keep = set(sorted(range(len(cand)), key=lambda i: cand[i][1] - cand[i][0], reverse=True)[:n])
    segs, t = [], 0.0
    for i, (s, e) in enumerate(cand):
        g = e - s
        if i in keep:
            target = min(max(g, chapter[0]), chapter[1]) if (chapter and g >= 1.0) else min(max(g, lo + 0.01), hi - 0.01)
            segs.append(('speech', t, s, (s - t) / factor))
            segs.append(('pause', s, e, target))
        else:
            segs.append(('speech', t, e, (e - t) / factor))
        t = e
    segs.append(('speech', t, dur, (dur - t) / factor))
    out, new = [], 0.0
    for kind, a, b, nl in segs:
        out.append([kind, a, b, new, nl])
        new += nl
    return out, new


def warp(segs, t):
    for kind, oa, ob, na, nl in segs:
        if t < ob - 1e-9:
            k = 0.0 if ob - oa < 1e-9 else (t - oa) / (ob - oa)
            return na + nl * min(max(k, 0.0), 1.0)
    kind, oa, ob, na, nl = segs[-1]
    return na + nl


def stretch_piece(y, a, b, want, sr, pad=None):
    """[a,b)를 want 길이로 늘인다. 앞뒤를 실제 소리로 채워 늘여 가장자리 페이드를 잘라 낸다."""
    pad = pad if pad is not None else max(512, int(sr * 0.05))
    a, b = int(round(a * sr)), int(round(b * sr))
    if b - a < int(sr * 0.06):
        z = np.pad(y[a:b], (0, max(0, want - (b - a))))[:want]
        return z.astype('f4')
    pa, pb = max(0, a - pad), min(len(y), b + pad)
    f = want / max(1, b - a)
    z = wsola(y[pa:pb], f, sr)
    off = int(round((a - pa) * f))
    z = z[off:off + want]
    return np.pad(z, (0, max(0, want - len(z))))[:want].astype('f4')


def build_voice(y, sr, segs):
    """늘이거나 줄인 음성에서 쉼만 정확한 길이로 다시 놓는다(발화는 손대지 않는다)."""
    out = []
    for kind, oa, ob, na, nl in segs:
        want = int(round(nl * sr))
        if kind == 'speech':
            piece = np.asarray(y[int(round(oa * sr)):int(round(ob * sr))], dtype='f4')
            piece = np.pad(piece, (0, max(0, want - len(piece))))[:want]
        else:
            piece = np.zeros(max(1, want), 'f4')
        out.append(piece)
    return np.concatenate(out).astype('f4')


def warp_stem(stem, segs, sr):
    out = []
    for kind, oa, ob, na, nl in segs:
        want = int(round(nl * sr))
        piece = stretch_piece(stem, oa, ob, want, sr) if (ob - oa) > 0.01 else np.zeros(max(1, want), 'f4')
        if out and len(piece) > 480:
            out[-1][-240:] *= np.linspace(1, 0, 240)
            piece[:240] *= np.linspace(0, 1, 240)
        out.append(piece)
    return np.concatenate(out).astype('f4')


def trim_tail(voice, sr, segs, keep_sec=0.2):
    """끝에 남은 무음이 무음비를 부풀리지 않게 꼬리를 정리하고 구간표를 맞춘다."""
    spans = standard.silences_array(voice, sr, -40, 0.1)
    dur = len(voice) / sr
    if not spans or spans[-1][1] < dur - 0.03:
        return voice, segs
    tail = spans[-1][1] - spans[-1][0]
    cut = int(round((spans[-1][0] + min(tail, keep_sec)) * sr))
    if 0 < cut < len(voice):
        voice = voice[:cut]
        segs[-1][4] = len(voice) / sr - segs[-1][3]
    return voice, segs


# ---------------------------------------------------------------- 믹스

def stem_of(master, voice48):
    """완성본에서 알려진 음성을 빼 음악·효과음만 되살린다(최소제곱 게인)."""
    m = np.asarray(master)
    m = m.mean(axis=1) if m.ndim == 2 else m
    n = min(len(m), len(voice48))
    g = float((m[:n] * voice48[:n]).sum() / max(1e-9, (voice48[:n] * voice48[:n]).sum()))
    return (m - g * voice48[:len(m)]).astype('f4'), g


def levels(stem, voice, sr):
    """음악은 음성이 가장 낮은 구간에서, 음성은 말하는 구간에서 잰다."""
    step = int(sr * 0.02)
    n = min(len(stem), len(voice)) // step
    if n < 4:
        return standard.db(stem), standard.db(voice)
    ev = np.sqrt((voice[:n * step].astype('f8').reshape(n, step) ** 2).mean(axis=1))
    es = np.sqrt((stem[:n * step].astype('f8').reshape(n, step) ** 2).mean(axis=1))
    loud = ev >= np.percentile(ev, 55)
    block = int(sr * 0.2)  # 200ms 창으로 재는 RMS(구 파이프라인의 bed/voice dBFS와 같은 자)
    k = len(stem) // block
    m = len(voice) // block
    if k < 2 or m < 2:
        return standard.db(stem), standard.db(voice)
    rs = np.sqrt((stem[:k * block].astype('f8').reshape(k, block) ** 2).mean(axis=1))
    rv = np.sqrt((voice[:m * block].astype('f8').reshape(m, block) ** 2).mean(axis=1))
    return standard.db(rs), standard.db(rv[rv >= np.percentile(rv, 55)])


def duck_envelope(voice, sr, depth_db, release_sec):
    step = int(sr * 0.02)
    v = np.sqrt(np.pad(voice, (0, (-len(voice)) % step)).astype('f8').reshape(-1, step).__pow__(2).mean(axis=1))
    det = np.clip(v / 0.09, 0, 1)
    det = ndimage.gaussian_filter1d(ndimage.maximum_filter1d(det, 9), max(1.0, release_sec / 0.02 / 1.4))
    return np.interp(np.arange(len(voice)), np.arange(len(det)) * step, 10 ** (-depth_db * det / 20)).astype('f4')


def mixdown(voice, stem, sr, profile, bed_rel_db=-19.0):
    music_db, voice_db = levels(stem, voice, sr)
    gain = 10 ** ((voice_db + bed_rel_db - music_db) / 20)
    duck_db = float(np.mean(profile['mix']['duck_db']))
    env = duck_envelope(voice, sr, duck_db, profile['mix'].get('duck_release_sec', 0.5))
    st = stem * gain * env
    mix = standard.stereo(voice, st, float(np.mean(profile['mix']['music_width'])), sr)
    mix = standard.true_peak_limiter(mix, sr, profile['mix']['true_peak_ceiling_dbtp'] - 0.4)
    return mix, dict(music_gain_db=round(20 * math.log10(max(1e-9, gain)), 2), music_db=music_db,
                     voice_db=voice_db, duck_db=duck_db, bed_rel_db=bed_rel_db)


def loudness(x, sr, path, target, ceiling):
    """음압 목표와 트루피크 천장을 함께 맞춘다. 게인 뒤에는 매번 리미터를 다시 건다."""
    for _ in range(8):
        x = standard.true_peak_limiter(x, sr, ceiling)
        write_wav(path, x, sr)
        m = standard.measure_file(path)
        d = target - m['lufs']
        if abs(d) <= 0.12 and m['true_peak_dbtp'] <= ceiling + 0.05:
            return x, m
        x = x * 10 ** (d / 20)
    x = standard.true_peak_limiter(x, sr, ceiling)
    write_wav(path, x, sr)
    return x, standard.measure_file(path)


# ---------------------------------------------------------------- 영상 시간축

def expr(segs):
    terms = []
    for kind, oa, ob, na, nl in segs:
        if ob - oa < 1e-6:
            continue
        terms.append('(gte(T\\,' + f'{oa:.6f})*lt(T\\,{ob:.6f}))*({na:.6f}+(T-{oa:.6f})*{nl / (ob - oa):.8f})')
    tail = segs[-1][3] + segs[-1][4]
    return 'setpts=(' + '+'.join(terms) + f'+gte(T\\,{segs[-1][2]:.6f})*{tail:.6f})/TB,fps=30'


def render_video(media, segs, dst):
    tmp = Path(dst).with_name(Path(dst).stem + '_v.mp4')
    sp.run(['ffmpeg', '-y', '-v', 'error', '-i', str(media), '-an', '-vf', expr(segs),
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-threads', '4', str(tmp)], check=True)
    return tmp


def mux(video, audio, dst):
    sp.run(['ffmpeg', '-y', '-v', 'error', '-i', str(video), '-i', str(audio), '-map', '0:v', '-map', '1:a',
            '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
            '-metadata:s:a:0', 'language=kor', '-movflags', '+faststart', str(dst)], check=True)
    return standard.measure_file(dst)


def retime(tl, segs, dur):
    out = json.loads(json.dumps(tl))
    for c in out['captions']:
        c['at'] = round(warp(segs, c['at']), 4)
        if 'end' in c:
            c['end'] = round(max(c['at'] + 0.2, warp(segs, c['end'])), 4)
    for ch in out.get('chapters', []):
        ch['time'] = round(warp(segs, ch['time']), 4)
    out['duration'] = round(dur, 3)
    return out


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('--media', required=True)
    cli.add_argument('--voice', required=True)
    cli.add_argument('--timeline')
    cli.add_argument('--format', default='shorts', choices=['shorts', 'long'])
    cli.add_argument('--factor', default='auto', help='편당 단일 배속 계수(숫자 또는 auto)')
    cli.add_argument('--chars', type=int, help='낭독문 글자 수(auto일 때 필요)')
    cli.add_argument('--bed-rel-db', type=float, default=-19.0)
    cli.add_argument('--out', required=True)
    a = cli.parse_args()
    profile = standard.load(a.format)
    pacing = profile['pacing']
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    voice_sr, v_old = read_wav(a.voice)
    v_old = standard.undo_saturation(v_old)

    # 1) 편당 단일 배속. 원음 발화 속도가 밴드를 벗어났을 때만 준다.
    factor = float(a.factor) if str(a.factor) != 'auto' else 1.0
    slo, shi = profile['speed']['speech_chars_per_sec']
    if str(a.factor) == 'auto':
        if not a.chars:
            raise SystemExit('--factor auto에는 --chars가 필요합니다.')
        rate0 = speech_rate(a.voice, profile, a.chars)
        if rate0 > shi - 0.01:
            factor = max(0.90, round((shi - 0.03) / rate0, 4))
        elif rate0 < slo + 0.01:
            factor = min(1.12, round((slo + 0.04) / rate0, 4))
    stretched = atempo(v_old, voice_sr, factor, out)
    write_wav(out / 'voice_stretched.wav', stretched, voice_sr)

    # 2) 쉼 자리 수로 무음비를, 배속으로 발화 속도를 맞춘다
    lo, hi = pacing['silence_ratio']

    def build(factor_, count_):
        st_ = atempo(v_old, voice_sr, factor_, out)
        write_wav(out / 'voice_stretched.wav', st_, voice_sr)
        segs_, nd_ = plan(out / 'voice_stretched.wav', voice_sr, profile, 1.0, count_)
        vn_ = build_voice(st_, voice_sr, segs_)
        vn_, segs_ = trim_tail(vn_, voice_sr, segs_)
        d_ = len(vn_) / voice_sr
        write_wav(out / 'voice_check.wav', vn_, voice_sr)
        sil_ = standard.silences_file(out / 'voice_check.wav', pacing['silence_detect']['noise_db'], 0.15)
        return vn_, segs_, d_, sil_['total'], sil_['total'] / d_

    count = 0
    for _ in range(16):
        voice_new, segs, new_dur, total, ratio = build(factor, count)
        n_sel = sum(1 for x in segs if x[0] == 'pause')
        if ratio < lo + 0.004 and n_sel < 60:
            count += 1
            continue
        if ratio > hi - 0.004 and n_sel > 0:
            count -= 1
            continue
        break
    rate = a.chars / max(1e-3, new_dur - total) if a.chars else None
    if rate is not None and str(a.factor) == 'auto' and not (slo + 0.02 <= rate <= shi - 0.02):
        # 쉼 자리를 늘리면 '발화 시간'이 줄어 속도가 올라 보이므로, 자리 수는 그대로 두고 배속만 고친다
        aim = (shi - 0.04) if rate > shi else (slo + 0.05)
        factor = max(0.90, min(1.12, round(factor * (aim / rate), 4)))
        voice_new, segs, new_dur, total, ratio = build(factor, count)
        rate = a.chars / max(1e-3, new_dur - total) if a.chars else None
        for _ in range(6):
            n_sel = sum(1 for x in segs if x[0] == 'pause')
            if ratio < lo + 0.004 and n_sel < 60:
                count = n_sel + 1
            elif ratio > hi - 0.004 and n_sel > 0:
                count = n_sel - 1
            else:
                break
            voice_new, segs, new_dur, total, ratio = build(factor, count)
            rate = a.chars / max(1e-3, new_dur - total) if a.chars else None

    voice48 = signal.resample_poly(voice_new, 2, 1).astype('f4')
    n = int(round(new_dur * R))
    voice48 = np.pad(voice48, (0, max(0, n - len(voice48))))[:n]

    # 3) 완성본에서 음악·효과음을 되살려 같은 시간축으로 옮긴다
    master = decode(a.media).mean(axis=1)
    old48 = signal.resample_poly(v_old, 2, 1).astype('f4')
    old48 = np.pad(old48, (0, max(0, len(master) - len(old48))))[:len(master)]
    stem, gain = stem_of(master, old48)
    stem_st = atempo(stem, R, factor, out)
    stem_new = warp_stem(stem_st, segs, R)
    stem_new = np.pad(stem_new, (0, max(0, n - len(stem_new))))[:n]

    # 4) 새 기준으로 다시 믹스하고 음압을 맞춘다
    mix, info = mixdown(voice48, stem_new, R, profile, a.bed_rel_db)
    write_wav(out / 'voice.wav', voice48)
    write_wav(out / 'stem.wav', stem_new)
    mix, m = loudness(mix, R, out / 'mix.wav', profile['mix']['target_lufs'], profile['mix']['true_peak_ceiling_dbtp'] - 1.4)

    # 5) 영상은 원래 시간축 기준으로 다시 건다(발화 구간만 배속, 쉼에서만 시간이 늘고 준다)
    segs_org = [(k, oa * factor, ob * factor, na, nl) for k, oa, ob, na, nl in segs]
    video = render_video(a.media, segs_org, out / 'video.mp4')
    final = out / Path(a.media).name
    ceiling = profile['mix']['true_peak_ceiling_dbtp']
    target = profile['mix']['target_lufs']
    fm = mux(video, out / 'mix.wav', final)
    for _ in range(4):
        d = 0.0
        if fm['lufs'] < target - 0.2:
            d = target - 0.05 - fm['lufs']
        elif fm['lufs'] > target + 0.2:
            d = target + 0.05 - fm['lufs']
        if fm['true_peak_dbtp'] > ceiling:
            d = min(d, ceiling - 0.05 - fm['true_peak_dbtp'])
        if abs(d) < 0.15:
            break
        mix = mix * 10 ** (d / 20)
        write_wav(out / 'mix.wav', mix, R)
        fm = mux(video, out / 'mix.wav', final)

    tl = retime(json.load(open(a.timeline)), segs_org, new_dur) if a.timeline else None
    if tl:
        (out / 'timeline.json').write_text(json.dumps(tl, ensure_ascii=False, indent=1) + '\n')
    report = dict(file=final.name, duration=round(new_dur, 3), source=Path(a.voice).name, factor=round(factor, 4),
                  chars=a.chars, stem_gain=round(gain, 4), measured_silence_ratio=round(ratio, 4),
                  measured_speech_rate=round(rate, 2) if rate else None, **info,
                  lufs=fm['lufs'], true_peak_dbtp=fm['true_peak_dbtp'], lra=fm['lra'],
                  channels=fm['channels'], sample_rate_hz=fm['sample_rate_hz'],
                  plan=[[k, round(oa, 3), round(ob, 3), round(na, 3), round(nl, 3)] for k, oa, ob, na, nl in segs])
    (out / 'conform.json').write_text(json.dumps(report, ensure_ascii=False, indent=1) + '\n')
    print(json.dumps({k: report[k] for k in ('file', 'duration', 'factor', 'measured_speech_rate', 'measured_silence_ratio',
                                             'music_gain_db', 'lufs', 'true_peak_dbtp', 'lra')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
