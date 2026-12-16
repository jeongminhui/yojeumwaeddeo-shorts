"""음향·속도 기준 도구 자체 검사. 실행: python3 tools/audio/test_standard.py

합성 신호로 체인(하이셸프·컴프·트루피크 리미터)·음압 맞춤·쉼 통계·밴드 판정이
기준대로 동작하는지 확인한다. 실제 완성본 검사는 tools/longform/audio_audit.py가 한다.
"""
import json, sys, tempfile
from pathlib import Path
import numpy as np
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import standard


def speech_like(sr=48000, dur=3.0, seed=3):
    """말소리 근사: 기본 주파수 120Hz + 포먼스, 문장 사이 쉼 2곳."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(sr * dur)) / sr
    f0 = 120 + 25 * np.sin(2 * np.pi * 0.7 * t)
    x = 0.5 * np.sin(2 * np.pi * np.cumsum(f0) / sr) + 0.2 * np.sin(2 * np.pi * 700 * t) + 0.05 * rng.normal(size=len(t))
    env = (0.55 + 0.45 * np.sin(2 * np.pi * 2.3 * t) ** 2)
    x = x * env
    for a, b in ((1.0, 1.3), (2.2, 2.5)):
        x[int(a * sr):int(b * sr)] = 0
    return (x / np.abs(x).max() * 0.6).astype('f4')


def test_profiles():
    for fmt in ('shorts', 'long'):
        p = standard.load(fmt)
        assert p['format'] == fmt
        assert p['mix']['target_lufs'] == -14.0
        assert p['mix']['true_peak_ceiling_dbtp'] == -1.5
    s, l = standard.load('shorts'), standard.load('long')
    assert s['pacing']['pause_sec'][1] <= l['pacing']['pause_sec'][0], '쇼츠 쉼이 롱폼보다 길면 안 된다'
    assert s['speed']['speech_chars_per_sec'][1] <= l['speed']['speech_chars_per_sec'][0]
    assert s['mix']['duck_db'][0] < l['mix']['duck_db'][0], '쇼츠 덕킹이 더 깊다'


def test_chain_keeps_dynamics():
    sr = 48000
    x = speech_like(sr)
    p = standard.load('shorts')
    y = standard.voice_chain(x, sr, p)
    assert np.isfinite(y).all()
    assert standard.db(y) > standard.db(x) - 6, '컴프가 과하게 눌렀다'
    # tanh 포화를 쓰지 않는다: 입력과 출력의 파형 상관이 높아야 한다
    n = min(len(x), len(y))
    c = np.corrcoef(x[:n], y[:n])[0, 1]
    assert c > 0.5, c


def test_limiter_ceiling():
    sr = 48000
    rng = np.random.default_rng(7)
    x = np.clip(rng.normal(0, 0.5, (sr, 2)), -1, 1).astype('f4')
    x[1000] = 0.99
    y = standard.true_peak_limiter(x, sr, -1.5)
    assert standard.peak(y) <= -1.4, standard.peak(y)
    assert np.isfinite(y).all()


def test_undo_saturation():
    x = np.array([0.1, -0.3, 0.5, -0.7], 'f4')
    y = np.tanh(x * 0.79) / 0.79
    back = standard.undo_saturation(y)
    assert np.allclose(back, x, atol=1e-4), (back, x)


def test_loudness_and_check(tmp=Path(tempfile.mkdtemp())):
    sr = 48000
    p = standard.load('shorts')
    x = standard.stereo(speech_like(sr) * 0.5)
    src = tmp / 'in.wav'
    wavfile.write(src, sr, (np.clip(x, -1, 1) * 32767).astype('int16'))
    m = standard.normalize(src, str(tmp / 'out.wav'), -14.0, -1.5, sr)
    assert abs(m['lufs'] + 14.0) <= 0.5, m
    assert m['true_peak_dbtp'] <= -1.0, m
    r = standard.check(dict(m, silence_ratio=0.09, gap_mean=0.28, gap_max=0.4,
                            speech_chars_per_sec=6.0, total_chars_per_sec=5.6), p, chars=100)
    assert r['passed'], r
    bad = standard.check(dict(m, silence_ratio=0.02, gap_mean=0.1, gap_max=0.9,
                              speech_chars_per_sec=7.2, total_chars_per_sec=6.4), p, chars=100)
    assert not bad['passed'] and len(bad['failures']) >= 4, bad


def test_silence_and_chars():
    sr = 48000
    x = speech_like(sr)
    spans = standard.silences_array(x, sr, -40, 0.15)
    assert 2 <= len(spans) <= 4, spans
    total = sum(b - a for a, b in spans)
    assert 0.4 <= total <= 0.9, total
    assert standard.char_count('이 바나나 라떼, 7.5배!') == 9
    m = standard.speech_metrics(3.0, dict(total=0.6), 15)
    assert abs(m['speech_chars_per_sec'] - 6.25) < 0.01 and abs(m['total_chars_per_sec'] - 5.0) < 0.01, m


if __name__ == '__main__':
    fails = 0
    for name, fn in sorted(globals().items()):
        if name.startswith('test_') and callable(fn):
            try:
                fn()
                print('ok  ', name)
            except AssertionError as e:
                fails += 1
                print('FAIL', name, e)
    print('실패', fails)
    sys.exit(1 if fails else 0)
