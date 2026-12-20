"""026 v2 악기, 접촉음, 모음 합성기와 48 kHz 스테레오 믹스."""

import json
import os
from math import pi
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d, maximum_filter1d
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parents[2]
if os.environ.get("YOJEUM_STYLE_LOCK"):
    from tools.style_profile import runtime_config
    settings = runtime_config("handdrawn_v3")["audio"]
else:
    settings = json.loads((ROOT / "기획/새쇼츠/손그림/profile.json").read_text(encoding="utf8"))["mix"]
sr = settings["sample_rate"]


def linear(db):
    return 10 ** (db / 20)


def curve(t, arr):
    k, v = zip(*arr)
    return np.interp(t, k, v)


def instruments(M, seed=40):
    """모든 시간은 초. 호출마다 난수와 출력 트랙을 분리한다."""
    from types import SimpleNamespace

    rng = np.random.default_rng(seed)

    def t_(d):
        return np.arange(int(sr * d)) / sr

    def add(a, v, g=1, p=0):
        i = round(sr * a)
        lo, hi = max(0, i), min(len(M), i + len(v))
        if lo >= hi:
            return
        M[lo:hi] += v[lo - i : hi - i, None] * g * np.array([(1 - p) ** 0.5, (1 + p) ** 0.5])

    def tick(a, f, g, d=0.31, p=0, bright=0.5):
        t = t_(d)
        e = (1 - np.exp(-t / 0.0015)) * np.exp(-5 * t / d)
        w = t * f * 2 * np.pi
        v = (
            np.sin(w)
            + 0.26 * np.sin(2.003 * w)
            + bright * np.sin(4.05 * w) * np.exp(-33 * t)
            + 0.05 * np.sin(5.99 * w)
        ) * e
        add(a, v, g, p)
        add(a + 0.066, v, 0.12 * g, -p)

    def slide(a, f, h, d, g, p=0, k=3):
        t = t_(d)
        w = (f - h) * np.exp(-t / d * k) + h
        v = np.sin(np.cumsum(w) * np.pi * 2 / sr) * (1 - np.exp(-t / 0.001)) * np.exp(-4 * t / d)
        add(a, v, g, p)

    def noise(d, f, h):
        t = t_(d)
        n = sosfilt(butter(3, [f, h], btype="band", fs=sr, output="sos"), rng.normal(size=len(t)))
        return n / (0.01 + np.std(n))

    def sw(a, d, g, f=500, h=4500, p=0):
        t = t_(d)
        add(a, noise(d, f, h) * np.sin(t * np.pi / d) ** 2, g, p)

    def crisp(a, g, d):
        for i in range(int(d * 210)):
            b = (rng.uniform(0, 1) ** 1.6) * d
            length = rng.uniform(0.006, 0.027)
            low = rng.uniform(320, 4600)
            v = noise(length, low, low + rng.uniform(1800, 6900))
            tt = t_(length)
            add(
                a + b,
                v * np.exp(-6 * tt / length),
                g * (1 - b / d) ** 0.56 * rng.uniform(0.54, 1.5),
                rng.uniform(-0.45, 0.45),
            )

    def jingle(t0, f, g, p):
        t = t_(0.72)
        w = 2 * np.pi * f * t
        y = (
            np.sin(w)
            + 0.28 * np.sin(w * 2.005)
            + 0.12 * np.sin(w * 3.07)
            + 0.31 * np.sin(w * 4.015) * np.exp(-t * 12)
        )
        y *= np.exp(-t * 6.5) * (1 - np.exp(-t * 540))
        add(t0, y, g, p)
        add(t0 + 0.1, y, 0.19 * g, -p)

    def hz(n):
        return 440 * 2 ** ((n - 69) / 12)

    def pluck(a, n, d, g, p=0, kind=0):
        t = t_(d)
        f = hz(n) * np.pi * 2
        z = t * f + 0.06 * np.sin(12 * np.pi * t) + 0.1 * (1 - np.exp(-45 * t))
        harm = (
            [1, 0.51, 0.24, 0.34, 0.14, 0.07, 0.04],
            [1, 0.13, 0.29, 0.039, 0.085, 0.01],
            [1, 0.34, 0.16, 0.11, 0.08, 0.025],
        )[kind]
        v = sum(
            np.sin(z * (i + 1) + i * 0.05) * h * np.exp(-t / d * (3.65 + i * 0.97))
            for i, h in enumerate(harm)
        )
        v *= np.minimum(1, t / (0.004 if not kind else 0.013)) * np.minimum(1, (d - t) / 0.02)
        if not kind:
            v += noise(d, 1400, 4500) * 0.069 * np.exp(-95 * t)
        add(a, v, g, p)
        add(a + 0.064, v, 0.13 * g, -p)
        add(a + 0.146, v, 0.056 * g, -p)

    def thud(a, g):
        t = t_(0.163)
        v = np.sin(2 * pi * (62 * t + 1.9 * (1 - np.exp(-56 * t)))) * np.exp(-28 * t)
        add(a, v, g)

    def brush(a, g):
        t = t_(0.12)
        v = noise(0.12, 1100, 8700) * np.exp(-40 * t) + 0.61 * np.sin(213 * 2 * pi * t) * np.exp(-45 * t)
        add(a, v, g)

    def bell(a, n, d, g, p):
        t = t_(d)
        ph = 2 * pi * hz(n) * t + 0.087 * np.sin(t * 37)
        v = (
            (np.sin(ph) + 0.2 * np.sin(ph * 3.018) + 0.12 * np.sin(ph * 4.6))
            * (1 - np.exp(-t * 128))
            * np.exp(-t * 4.9 / d)
        )
        add(a, v, g, p)
        add(a + 0.072, v, g * 0.15, -p)

    # 무언 감탄은 음정과 공명대를 따로 조정한다.
    def vowel(a, d, g, contour, formants):
        t = t_(d)
        fr = curve(t / d, contour)
        ph = np.cumsum(fr) * 2 * pi / sr
        w = sum(
            np.sin(i * ph + 0.12 * i)
            * (
                (0.63 if i == 1 else 0)
                + sum(amp * np.exp(-0.5 * ((i * fr - f) / band) ** 2) for f, band, amp in formants)
            )
            / i**0.62
            for i in range(1, 14)
        )
        w *= np.sin(np.pi * t / d) ** 0.78
        add(a, w, g)
        add(a + 0.048, w, g * 0.08, 0.21)

    def ping(a, level=1):
        for i, n in enumerate([78, 81, 86]):
            bell(a + i * 0.065, n, 0.44, [0.075, 0.059, 0.08][i] * level, (-1) ** i * 0.26)

    def crunch(a, level):
        slide(a, 350, 78, 0.183, 0.207 * level)
        crisp(a + 0.014, 0.084 * level, 0.143)
        crisp(a + 0.12, 0.044 * level, 0.111)

    def water(a, d, g):
        t = t_(d)
        v = noise(d, 530, 2450)
        n = noise(d, 65, 186)
        add(a, (v * 0.29 + n * 0.52) * np.sin(pi * t / d) ** 1.7, g, 0.27)
        for j in range(7):
            slide(
                a + d * 0.47 + rng.uniform(-0.19, 0.13),
                rng.uniform(345, 966),
                rng.uniform(180, 469),
                0.088,
                0.014,
                -0.23,
            )

    def lidpop(a, g):
        for f, gg in [(712, 0.075), (1262, 0.042), (2621, 0.035), (3306, 0.023)]:
            tick(a, f, gg * g, 0.29, -0.05, 0.16)
        crisp(a + 0.034, 0.039 * g, 0.072)
        slide(a + 0.015, 1210, 230, 0.122, 0.090 * g)

    def squeak(a, f, g, d):
        t = t_(d)
        freq = f * (1 + 0.17 * np.sin(38 * t)) * (1 + 1.51 * t / d)
        v = np.sin(np.cumsum(freq) * 2 * pi / sr) * np.sin(pi * t / d)
        add(a, v, g)

    def dip(a):
        slide(a, 475, 86, 0.17, 0.14)
        slide(a + 0.07, 870, 188, 0.13, 0.066, 0.11)
        sw(a + 0.005, 0.1, 0.02, 190, 2000)

    def clink(a, g):
        for i, f in enumerate([792, 1197, 1871, 2062, 3767]):
            tick(a, f, g * [0.061, 0.036, 0.032, 0.021, 0.01][i], 0.2 + 0.033 * i, 0.12, 0.12)

    return SimpleNamespace(**{k: v for k, v in locals().items() if callable(v)})


# 유지 시간, 음정 곡선(Hz), 공명대(Hz, 폭, 상대 진폭), 짧은 동작음
CAST = {
    "왜콩": (0.236, [245, 333, 475, 467], [(338, 88, 1.4), (1250, 170, 0.59), (2430, 255, 0.14)], "톡"),
    "줄리": (0.18, [420, 610, 540, 685], [(510, 115, 1), (1950, 280, 0.74)], "발"),
    "덥석": (0.215, [546, 690, 614, 392], [(750, 158, 0.94), (1540, 240, 0.42)], "별"),
    "텅이": (0.32, [310, 214, 162, 122], [(395, 82, 1), (907, 145, 0.8)], "동전"),
    "딱지": (0.16, [330, 340, 368, 304], [(440, 99, 0.8), (2180, 175, 0.8)], "종이"),
    "쟁여": (0.255, [285, 365, 264, 329], [(302, 87, 1.32), (802, 142, 0.48)], "바삭"),
    "두리": (0.23, [501, 408, 588, 720], [(599, 122, 1), (2420, 271, 0.68)], "날개"),
    "뒷북": (0.29, [212, 274, 305, 180], [(532, 89, 1.03), (1150, 170, 0.49)], "북"),
}


def react(fx, at, name, tone="놀람", gain=1):
    d, notes, formants, accent = CAST[name]
    if tone == "만족":
        notes = [notes[2] * 0.88, notes[1] * 0.91, notes[0] * 0.94, notes[0] * 0.8]
    elif tone == "의심":
        notes = [notes[0], notes[0] * 0.91, notes[1], notes[2] * 1.1]
    elif tone != "놀람":
        raise ValueError(tone)
    fx.vowel(at, d, 0.14 * gain, list(zip([0, 0.48, 0.82, 1], notes)), formants)
    a = at + 0.042
    if accent == "발":
        for k in range(2):
            fx.brush(a + k * 0.072, 0.024 * gain)
    elif accent == "별":
        fx.bell(a, 89, 0.32, 0.052 * gain, 0.18)
    elif accent == "동전":
        fx.clink(a, 0.72 * gain)
    elif accent == "종이":
        fx.sw(a, 0.115, 0.026 * gain, 1300, 5900)
    elif accent == "바삭":
        fx.crisp(a, 0.032 * gain, 0.122)
    elif accent == "날개":
        for k in range(2):
            fx.sw(a + k * 0.09, 0.09, 0.03 * gain, 180, 3500)
    elif accent == "북":
        fx.thud(a + 0.08, 0.1 * gain)
    else:
        fx.tick(a, 1020, 0.024 * gain, 0.18)


def narration(path, frames, breaks, *, until=None, pitch=(), emphasis=(), breaths=()):
    """원음 초 단위를 쓴다. 지정한 원화 수만큼만 쉬며 일괄 배속하지 않는다."""
    from scipy.signal import resample_poly
    from math import gcd

    rate, x = wavfile.read(path)
    if x.ndim != 1 or x.dtype != np.int16:
        raise ValueError("모노 PCM16 원음이 필요합니다")
    x = x[: None if until is None else round(until * rate)].astype(float) / 32768
    if pitch:
        import parselmouth as pm
        from parselmouth.praat import call

        base = pm.Sound(x, sampling_frequency=rate)
        m = call(base, "To Manipulation", 0.008, 115, 392)
        old = call(m, "Extract pitch tier")
        new = call("Create PitchTier", "actor", 0, base.duration)
        for i in range(1, call(old, "Get number of points") + 1):
            t = call(old, "Get time from index", i)
            call(new, "Add point", t, call(old, "Get value at index", i) * 2 ** (curve(t, pitch) / 12))
        call([new, m], "Replace pitch tier")
        x = call(m, "Get resynthesis (overlap-add)").values[0]
    div = gcd(rate, sr)
    x = resample_poly(x, sr // div, rate // div)
    x = sosfilt(butter(2, 82, fs=sr, btype="highpass", output="sos"), x)
    x += 0.09 * sosfilt(butter(1, [2100, 4700], fs=sr, btype="bandpass", output="sos"), x)
    x *= linear(settings["narration_db"])
    if emphasis:
        x *= linear(curve(np.arange(len(x)) / sr, emphasis))
    for start, stop in breaths:
        from scipy.signal.windows import tukey

        if not 0 <= start < stop <= len(x) / sr:
            raise ValueError("숨 구간 확인")
        breath = x[round(start * sr) : round(stop * sr)]
        breath *= linear(settings["breath_gain_db"] * tukey(len(breath), 0.28))
    y = np.zeros(frames * 3200)
    pos = 0
    delay = round(0.021 * sr)
    for end, pause in [*breaks, (len(x) / sr, 0)]:
        stop = round(end * sr)
        if type(pause) is not int or pause < 0 or not pos < stop <= len(x) or stop + delay > len(y):
            raise ValueError("원음 또는 쉼이 영상 경계를 넘습니다")
        seg = x[pos:stop].copy()
        fade = min(round(0.007 * sr), len(seg) // 2)
        if not fade:
            raise ValueError("발화 길이")
        seg[:fade] *= np.linspace(0, 1, fade)
        seg[-fade:] *= np.linspace(1, 0, fade)
        y[pos + delay : stop + delay] = seg
        delay += pause * 3200
        pos = stop
    return y


def mix(folder, voice, score, foley, reactions, *, optional_reactions=False,
        direct=False, silent_stems=()):
    """반주와 효과는 완성본 시간을 사용한다."""
    music = np.zeros((len(voice), 2))
    effects = np.zeros_like(music)
    cast = np.zeros_like(music)
    if not direct and silent_stems:
        raise ValueError("이전 버전은 트랙을 생략할 수 없습니다.")
    if "music" not in silent_stems:
        score(instruments(music))
    if "foley" not in silent_stems:
        foley(instruments(effects, 41))
    fx = instruments(cast, 42)
    for i, name, tone in reactions:
        react(fx, i / 15, name, tone)
    env = np.sqrt(np.maximum(0, uniform_filter1d(voice**2, size=int(sr * 0.101))))
    duck = linear(-settings["voice_duck_db"] * np.clip(env / 0.102, 0, 1))
    dip = 0
    if not direct:
        space = maximum_filter1d(np.max(abs(cast), axis=1), size=int(sr * 0.16))
        dip = uniform_filter1d(np.clip(space / 0.08, 0, 1), size=int(sr * 0.08))
    music *= (duck * linear(settings["score_db"] - 7 * dip))[:, None]
    effects *= linear(settings["effects_db"])
    for track in (cast, music, effects):
        track[-2880:] *= np.linspace(1, 0, 2880)[:, None]
    full = voice[:, None] + music + effects + cast
    pk = maximum_filter1d(abs(full).max(axis=1), int(sr * 0.018))
    reduction = np.minimum(1, linear(settings["ceiling_dbfs"]) / np.maximum(1e-7, pk))
    full *= uniform_filter1d(reduction, int(sr * 0.014))[:, None]
    for key, y in zip(("voice", "music", "foley", "cast", "mix"), (voice, music, effects, cast, full)):
        silent = key in silent_stems or (optional_reactions and key == "cast" and not reactions)
        if not np.all(np.isfinite(y)) or (np.any(y) if silent else np.max(abs(y)) < 0.005):
            raise ValueError(f"{key} 트랙이 비었습니다")
        wavfile.write(folder / (key + ".wav"), sr, np.int16(np.clip(y * 32767, -32767, 32767)))
