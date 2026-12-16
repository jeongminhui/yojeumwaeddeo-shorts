"""쇼츠·롱폼 공통 음향 기준 — 음성 체인, 음압, 쉼 통계, 검사.

기준값은 tools/audio/profiles/{shorts,long}.json에 있다. 렌더 파이프라인(tools/cut7/tempo.py,
tools/cut7/mixdown.py)과 검사(tools/longform/audio_audit.py, tools/audio/conform.py)가 함께 쓴다.
"""
import json, math, re, subprocess as sp
from pathlib import Path
import numpy as np
from scipy import signal, ndimage

HERE = Path(__file__).resolve().parent
PROFILES = {'shorts': HERE / 'profiles/shorts.json', 'long': HERE / 'profiles/long.json'}


def load(fmt):
    return json.loads(PROFILES[fmt].read_text(encoding='utf-8'))


def db(x):
    return 20 * math.log10(max(1e-12, float(np.sqrt(np.mean(np.square(np.asarray(x, dtype='f8')))))))


# ---------------------------------------------------------------- 음성 체인

def high_shelf(x, sr, gain_db, f0=9000):
    """TTS 원음(24kHz)의 좁은 음색을 8~12kHz에서 살린다. +1.5~2dB."""
    if abs(gain_db) < 0.01:
        return x
    a = 10 ** (gain_db / 40)
    w = 2 * math.pi * f0 / sr
    c, s = math.cos(w), math.sin(w)
    alpha = s / 2 * math.sqrt((a + 1 / a) * (1 / 0.7 - 1) + 2)
    b = np.array([a * ((a + 1) + (a - 1) * c + 2 * math.sqrt(a) * alpha),
                  2 * a * ((a - 1) - (a + 1) * c),
                  a * ((a + 1) + (a - 1) * c - 2 * math.sqrt(a) * alpha)])
    d = np.array([(a + 1) - (a - 1) * c + 2 * math.sqrt(a) * alpha,
                  -2 * ((a - 1) + (a + 1) * c),
                  (a + 1) - (a - 1) * c - 2 * math.sqrt(a) * alpha])
    return signal.lfilter(b / d[0], d / d[0], x).astype('f4')


def deess(x, sr, band=(5000, 8500), max_db=-6.0, thresh_dbfs=-28.0):
    """치찰음을 밴드 에너지로 눌러 하이셸프가 '쌔다' 소리를 만들지 않게 한다."""
    lo, hi = band
    sos = signal.butter(2, [lo, hi], 'bandpass', fs=sr, output='sos')
    b = signal.sosfilt(sos, x).astype('f4')
    step = max(1, int(sr * 0.005))
    env = np.sqrt(np.pad(b, (0, (-len(b)) % step)).reshape(-1, step).astype('f8').__pow__(2).mean(axis=1))
    env = np.repeat(env, step)[:len(b)]
    t = 10 ** (thresh_dbfs / 20)
    k = np.minimum(1.0, (t / np.maximum(env, 1e-9)) ** 0.5)
    k = ndimage.uniform_filter1d(k, step * 4)
    k = np.clip(k, 10 ** (max_db / 20), 1.0)
    return (x - b + b * k).astype('f4')


def compressor(x, sr, ratio=2.0, threshold_dbfs=-18.0, attack_ms=30, release_ms=150, makeup_max_db=2.0):
    """2:1·완만한 어택. 예전 tanh 포화 대신 다이내믹을 남긴다(LRA 4~6 목표)."""
    step = max(1, int(sr * 0.005))
    v = np.sqrt(np.pad(x, (0, (-len(x)) % step)).astype('f8').__pow__(2).reshape(-1, step).mean(axis=1))
    env = ndimage.maximum_filter1d(v, max(1, int(attack_ms / 5)))
    env = ndimage.gaussian_filter1d(env, max(1.0, release_ms / 5 / 2))
    env = np.maximum(env, 1e-7)
    over = 20 * np.log10(env) - threshold_dbfs
    gain_db = np.where(over > 0, -over * (1 - 1 / ratio), 0.0)
    gain_db = np.maximum(gain_db, -24.0)
    make = min(makeup_max_db, 0.5 * (1 - 1 / ratio) * 12)
    g = np.interp(np.arange(len(x)), np.arange(len(gain_db)) * step, gain_db + make)
    return (x * 10 ** (g / 20)).astype('f4')


def undo_saturation(y, drive=0.79):
    """tempo.py가 남긴 tanh(x*drive)/drive 포화를 되돌린다(포화 제거 기준)."""
    z = np.clip(np.asarray(y, dtype='f4') * drive, -0.995, 0.995)
    return (np.arctanh(z) / drive).astype('f4')


def voice_chain(x, sr, profile):
    sp_ = profile['speech']
    y = high_shelf(x, sr, float(np.mean(sp_['high_shelf_db'])), sp_['high_shelf_hz'])
    y = deess(y, sr, sp_['deess'])
    y = compressor(y, sr, **{k: sp_['compressor'][k] for k in ('ratio', 'threshold_dbfs', 'attack_ms', 'release_ms', 'makeup_max_db')})
    return y


# ---------------------------------------------------------------- 음압과 리미터

def peak(x):
    return 20 * math.log10(max(1e-9, float(np.max(np.abs(x)))))


def true_peak_limiter(x, sr, ceiling_dbtp=-1.5, lookahead_ms=4.0, release_ms=90.0, true_peak=True):
    """트루피크 기준 리미터. tanh 포화를 대신한다."""
    x = np.asarray(x, dtype='f4')
    c = 10 ** (ceiling_dbtp / 20)
    n = len(x)
    if true_peak:
        if x.ndim == 2:
            over = signal.resample_poly(x, 4, 1, axis=0)[:n * 4].reshape(n, 4, x.shape[1])
            tp = np.abs(over).max(axis=(1, 2))
        else:
            over = signal.resample_poly(x, 4, 1)[:n * 4].reshape(n, 4)
            tp = np.abs(over).max(axis=1)
    else:
        tp = np.abs(x)
    need = np.minimum(1.0, c / np.maximum(tp, 1e-9))
    L = max(1, int(sr * lookahead_ms / 1000))
    need = ndimage.minimum_filter1d(need, size=2 * L + 1, mode='nearest')
    need = ndimage.gaussian_filter1d(need, max(1.0, sr * release_ms / 4000))
    need = np.minimum(need, 1.0)
    gain = need.astype('f4')
    return (x * (gain[:, None] if x.ndim == 2 else gain)).astype('f4')


def stereo(voice, stem=None, width=0.12, sr=48000):
    """음성은 중앙, 음악은 좌우 폭 10~15%. 위상 comb을 피하려고 allpass로 옆을 만든다."""
    voice = np.asarray(voice, dtype='f4')
    m = voice.copy()
    side = np.zeros_like(m)
    if stem is not None:
        s = np.asarray(stem, dtype='f4').mean(axis=1) if np.ndim(stem) == 2 else np.asarray(stem, dtype='f4')
        m = m + s
        # 1차 allpass 두 단(약 3ms, 7ms)으로 음악만 폭을 준다
        for d in (int(sr * 0.003), int(sr * 0.007)):
            a = 0.6
            s = signal.lfilter([-a, 1.0], [1.0, -a], s).astype('f4')
            s = np.roll(s, d)
        side = (s * width).astype('f4')
    return np.stack([m + side, m - side], axis=1).astype('f4')


def normalize(path_in, path_out, target_lufs=-14.0, ceiling_dbtp=-1.5, sample_rate=48000, limit=True):
    """측정한 음압에 맞춰 게인을 잡고, 리미터를 건 뒤 다시 측정한다. ffmpeg 한 번으로 파일을 쓴다."""
    m = measure_file(path_in)
    gain = target_lufs - m['lufs']
    sp.run(['ffmpeg', '-y', '-v', 'error', '-i', str(path_in), '-af', f'volume={gain:.2f}dB', '-ar', str(sample_rate), '-ac', '2', str(path_out)], check=True)
    if not limit:
        return measure_file(path_out)
    for _ in range(3):
        m = measure_file(path_out)
        if m['true_peak_dbtp'] <= ceiling_dbtp + 0.05 and abs(m['lufs'] - target_lufs) <= 0.2:
            break
        g = min(target_lufs - m['lufs'], ceiling_dbtp - 0.2 - m['true_peak_dbtp'])
        sp.run(['ffmpeg', '-y', '-v', 'error', '-i', str(path_out), '-af', f'volume={g:.2f}dB', '-ar', str(sample_rate), '-ac', '2', str(path_out) + '.tmp.wav'], check=True)
        Path(path_out).unlink()
        Path(path_out + '.tmp.wav').rename(path_out)
    return measure_file(path_out)


def measure_file(path):
    """ffprobe + ebur128. 음압(I), 트루피크, LRA, 채널·샘플레이트."""
    pr = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,channels,sample_rate,duration', '-of', 'json', str(path)]))
    a = next(s for s in pr['streams'] if s['codec_type'] == 'audio')
    out = sp.run(['ffmpeg', '-nostats', '-hide_banner', '-i', str(path), '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                 stderr=sp.PIPE, text=True, check=True).stderr.split('Summary:')[-1]
    return dict(lufs=float(re.search(r'I:\s+([-0-9.inf]+) LUFS', out)[1]),
                true_peak_dbtp=float(re.search(r'Peak:\s+([-0-9.inf]+)', out)[1]),
                lra=float(re.search(r'LRA:\s+([-0-9.inf]+) LU', out)[1]),
                channels=int(a['channels']), sample_rate_hz=int(a['sample_rate']),
                duration=float(a.get('duration', 0)))


def silences(path, noise_db=-30, min_sec=0.2, duration=None):
    """silencedetect 기준 쉼 목록과 무음비·평균·최대 쉼."""
    out = sp.run(['ffmpeg', '-nostats', '-hide_banner', '-i', str(path), '-vn', '-af', f'silencedetect=noise={noise_db}dB:d={min_sec}',
                  '-f', 'null', '-'], stderr=sp.PIPE, text=True, check=True).stderr
    starts = [float(x) for x in re.findall(r'silence_start: ([-0-9.]+)', out)]
    ends = [float(x) for x in re.findall(r'silence_end: ([-0-9.]+)', out)]
    spans = [(s, e) for s, e in zip(starts, ends + [None]) if e is not None]
    dur = duration or measure_file(path)['duration'] or 1.0
    total = sum(e - s for s, e in spans)
    return dict(count=len(spans), total=round(total, 3), ratio=round(total / dur, 4),
                mean=round(total / len(spans), 3) if spans else 0.0,
                max=round(max((e - s for s, e in spans), default=0.0), 3), spans=spans)


def silences_array(x, sr, noise_db=-40, min_sec=0.15):
    """배열에서 쉼 구간을 찾는다(ffmpeg silencedetect와 같은 문턱)."""
    x = np.asarray(x, dtype='f8')
    if x.ndim == 2:
        x = x.mean(axis=1)
    step = max(1, int(sr * 0.01))
    v = np.sqrt(np.pad(x, (0, (-len(x)) % step)).reshape(-1, step).__pow__(2).mean(axis=1))
    t = 10 ** (noise_db / 20)
    quiet = v < t
    spans, start = [], None
    for i, q in enumerate(quiet):
        if q and start is None:
            start = i
        elif not q and start is not None:
            if (i - start) * 0.01 >= min_sec:
                spans.append((start * 0.01, i * 0.01))
            start = None
    if start is not None and (len(quiet) - start) * 0.01 >= min_sec:
        spans.append((start * 0.01, len(quiet) * 0.01))
    return spans


def silences_file(path, noise_db=-40, min_sec=0.15):
    return silences(path, noise_db, min_sec)


def char_count(text):
    """공백·문장부호를 뺀 글자 수(발화 밀도 계산용). 숫자·영문 포함."""
    return len(re.findall(r'[0-9A-Za-z가-힣]', text))


def speech_metrics(duration, sil, chars):
    speech = max(1e-3, duration - sil['total'])
    return dict(speech_chars_per_sec=round(chars / speech, 2),
                total_chars_per_sec=round(chars / duration, 2))


def check(metrics, profile, chars=None):
    """기준 대조. gating 실패(failures)와 참고 경고(advisories)를 나눈다."""
    mix = profile['mix']
    pacing = profile['pacing']
    f, w = [], []
    if abs(metrics['lufs'] - mix['target_lufs']) > mix['tolerance_lu']:
        f.append(f"음압 {metrics['lufs']} LUFS (목표 {mix['target_lufs']}±{mix['tolerance_lu']})")
    if metrics['true_peak_dbtp'] > mix['true_peak_ceiling_dbtp']:
        f.append(f"트루피크 {metrics['true_peak_dbtp']} dBTP (상한 {mix['true_peak_ceiling_dbtp']})")
    if metrics['sample_rate_hz'] != mix['sample_rate_hz']:
        f.append(f"샘플레이트 {metrics['sample_rate_hz']} (기준 {mix['sample_rate_hz']})")
    if metrics['channels'] != mix['channels']:
        f.append(f"채널 {metrics['channels']} (기준 {mix['channels']} 스테레오)")
    if 'silence_ratio' in metrics and pacing.get('silence_ratio'):
        lo, hi = pacing['silence_ratio']
        if not lo - 0.005 <= metrics['silence_ratio'] <= hi + 0.005:
            f.append(f"무음비 {metrics['silence_ratio'] * 100:.1f}% (기준 {lo * 100:.0f}~{hi * 100:.0f}%)")
    if 'gap_mean' in metrics and pacing.get('pause_sec'):
        lo, hi = pacing['pause_sec']
        if not lo - 0.01 <= metrics['gap_mean'] <= hi + 0.01:
            f.append(f"문장 간 쉼 평균 {metrics['gap_mean']}초 (기준 {lo}~{hi}초)")
    if 'gap_max' in metrics and pacing.get('max_gap_sec'):
        if metrics['gap_max'] > pacing['max_gap_sec'] + 0.01:
            f.append(f"최대 쉼 {metrics['gap_max']}초 (상한 {pacing['max_gap_sec']}초)")
    if chars is not None and 'speech_chars_per_sec' in metrics:
        lo, hi = profile['speed']['speech_chars_per_sec']
        if not lo - 0.05 <= metrics['speech_chars_per_sec'] <= hi + 0.05:
            f.append(f"발화 {metrics['speech_chars_per_sec']}자/초 (기준 {lo}~{hi})")
        lo, hi = profile['speed']['total_chars_per_sec']
        if not lo - 0.05 <= metrics['total_chars_per_sec'] <= hi + 0.05:
            w.append(f"총 발화 {metrics['total_chars_per_sec']}자/초 (기준 {lo}~{hi})")
    if profile['mix'].get('lra') and 'lra' in metrics:
        lo, hi = profile['mix']['lra']
        if not lo <= metrics['lra'] <= hi:
            (f if profile['mix'].get('lra_gate') else w).append(f"LRA {metrics['lra']} LU (목표 {lo}~{hi})")
    return dict(passed=not f, failures=f, advisories=w)
