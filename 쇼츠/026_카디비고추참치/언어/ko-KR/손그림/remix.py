"""026편에서 사용한 음정, 강세, 반주와 효과음."""

import argparse
import json
from math import pi
from pathlib import Path

import numpy as np
import parselmouth as pm
from parselmouth.praat import call
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt

HERE = Path(__file__).resolve().parent
profile = HERE.parents[4] / "기획/새쇼츠/손그림/profile.json"
cfg = json.loads(profile.read_text(encoding="utf-8"))
ep = json.loads((HERE / "cues.json").read_text(encoding="utf-8"))
settings = cfg["mix"]
sr = settings["sample_rate"]


def linear(db):
    return 10 ** (db / 20)


def timing(t):
    return t + sum(t >= x for x in ep["pause_at_seconds"]) * cfg["timing"]["reaction_ms"] / 1000


def curve(t, arr):
    k, v = zip(*arr)
    return np.interp(t, k, v)


def process():
    base = pm.Sound(str(HERE.parent / "내레이션/026_ko-KR_편집음성_v3.wav"))
    m = call(base, "To Manipulation", 0.008, 115, 392)
    old = call(m, "Extract pitch tier")
    new = call("Create PitchTier", "actor", 0, base.duration)
    for i in range(1, call(old, "Get number of points") + 1):
        t = call(old, "Get time from index", i)
        val = call(old, "Get value at index", i)
        st = curve(t, ep["pitch_semitones"])
        val = val * 2 ** (st / 12)
        call(new, "Add point", t, val)
    call([new, m], "Replace pitch tier")
    actor = call(m, "Get resynthesis (overlap-add)")
    v = actor.resample(sr, 50).values[0]
    v = signal.sosfilt(signal.butter(2, 82, fs=sr, btype="highpass", output="sos"), v)
    v += signal.sosfilt(signal.butter(1, [2100, 4700], fs=sr, btype="bandpass", output="sos"), v) * 0.09
    v *= linear(curve(np.arange(len(v)) / sr, ep["emphasis_db"]))
    v *= linear(settings["narration_db"])
    for a, b in ep.get("breath_seconds", []):
        sl = slice(round(sr * a), round(sr * b))
        v[sl] *= linear(settings["breath_gain_db"] * signal.windows.tukey(len(v[sl]), 0.28))
    clean = np.zeros(int(ep["length"] * sr))
    cuts = [0] + [int(x * sr) for x in ep["pause_at_seconds"]] + [len(v)]
    for j, (s, e) in enumerate(zip(cuts, cuts[1:])):
        seg = v[s:e].copy()
        fade = int(0.007 * sr)
        seg[:fade] *= np.linspace(0, 1, fade)
        seg[-fade:] *= np.linspace(1, 0, fade)
        idx = s + round((0.021 + j * cfg["timing"]["reaction_ms"] / 1000) * sr)
        clean[idx : idx + len(seg)] = seg
    return clean


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="026편의 내레이션, 반주, 효과음, 최종 믹스를 새 폴더에 저장합니다."
    )
    parser.add_argument("output", type=Path)
    dest = parser.parse_args().output
    dest.mkdir(parents=True, exist_ok=False)
    voice = process()

    def out(name, y):
        wavfile.write(dest / (name + ".wav"), sr, np.int16(np.clip(y * 32767, -32767, 32767)))

    out("01_voice", voice)
    M = np.zeros((len(voice), 2))
    rng = np.random.default_rng(40)

    def t_(d):
        return np.arange(int(sr * d)) / sr

    def add(a, v, g=1, p=0):
        i = round(sr * a)
        l = min(len(v), len(M) - i)
        M[i : i + l] += v[:l, None] * g * np.array([(1 - p) ** 0.5, (1 + p) ** 0.5])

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

    beat = ep["beat_seconds"]
    # 15 bars with space for the two reactions and a separate button ending
    harmonies = [
        (50, [62, 66, 69, 73]),
        (45, [61, 64, 69, 71]),
        (47, [62, 66, 69, 71]),
        (43, [59, 62, 66, 69]),
        (50, [62, 66, 69, 73]),
        (45, [61, 64, 67, 71]),
        (43, [59, 62, 66, 69]),
        (45, [61, 64, 67, 71]),
        (50, [62, 64, 66, 69]),
        (47, [59, 62, 66, 69]),
        (40, [59, 62, 64, 67]),
        (45, [57, 61, 64, 67]),
        (43, [59, 62, 66, 69]),
        (45, [57, 61, 64, 69]),
        (50, [62, 66, 69, 73]),
    ]
    tune = [
        [74, 78, 81, 0, 83, 81, 0, 78],
        [76, 0, 73, 0, 0, 0, 78, 81],
        [83, 0, 78, 76, 74, 0, 71, 0],
        [74, 76, 78, 0, 79, 0, 0, 0],
        [81, 0, 83, 81, 78, 76, 74, 0],
        [76, 78, 81, 0, 0, 0, 0, 0],
        [71, 0, 74, 0, 76, 0, 78, 0],
        [81, 0, 76, 0, 73, 0, 0, 0],
        [74, 0, 78, 81, 83, 0, 81, 0],
        [78, 0, 74, 0, 71, 0, 0, 0],
        [76, 0, 79, 0, 78, 0, 76, 0],
        [73, 0, 0, 0, 76, 0, 0, 0],
        [71, 0, 74, 0, 78, 0, 81, 0],
        [76, 0, 78, 0, 81, 78, 76, 0],
        [74, 0, 78, 0, 81, 0, 0, 0],
    ]
    for bar, (root, notes) in enumerate(harmonies):
        for e in range(8):
            a = 0.018 + beat * (4 * bar + e / 2 + 0.062 * (e % 2))
            if any(
                x < a < y
                for x, y in [(2.24, 3.10), (9.44, 10.66), (12.88, 13.62), (19.51, 20.81), (25.42, 26)]
            ):
                continue
            lvl = 0.84 if 14.75 < a < 22 else 1.0
            if e in (0, 4):
                pluck(a, root - (12 if root > 47 else 0) if e == 0 else root - 5, 0.49, 0.094 * lvl, 0.026, 2)
                thud(a, 0.077 * lvl)
            if e in (2, 6):
                brush(a, 0.032 * lvl)
                for j, n in enumerate(notes[:3]):
                    pluck(a + 0.012 * j, n, 0.238, 0.039 * lvl, (-1) ** j * 0.39)
            if e % 2:
                sw(a - 0.008, 0.048, 0.009 * lvl, 5500, 12000, (e - 3) / 10)
            if tune[bar][e]:
                n = tune[bar][e]
                if bar in (2, 5, 9, 12, 14):
                    pluck(a, n - 12, 0.258, 0.046 * lvl, 0.34, 1)
                else:
                    tick(a, hz(n), 0.044 * lvl, 0.32, -0.25, 0.13)
    # duck before applying one master gain to all tracks
    env = np.sqrt(np.maximum(0, uniform_filter1d(voice**2, size=int(sr * 0.101))))
    duck = linear(-settings["voice_duck_db"] * np.clip(env / 0.102, 0, 1))
    music = M * duck[:, None] * linear(settings["score_db"])
    M = np.zeros_like(music)

    # Cartoony vowels, two different pitch shapes for surprise and satisfaction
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

    tick(0.084, 1385, 0.055, 0.18, -0.18)
    slide(0.21, 200, 635, 0.169, 0.081, -0.23)
    slide(0.379, 586, 234, 0.141, 0.064, 0.14)
    sw(0.676, 0.217, 0.023, 420, 4050, 0.2)
    dip(1.12)
    crisp(1.544, 0.025, 0.23)
    crisp(1.84, 0.022, 0.13)
    sw(2.203, 0.243, 0.031, 310, 3700, 0.01)
    crunch(2.497, 1.14)
    vowel(
        2.687,
        0.236,
        0.16,
        [(0, 245), (0.48, 333), (0.82, 475), (1, 467)],
        [(338, 88, 1.4), (1250, 170, 0.59), (2430, 255, 0.14)],
    )
    A = timing
    sw(A(2.67), 0.172, 0.02, 800, 4900, -0.23)
    for a, n in [(2.83, 81), (2.94, 85)]:
        bell(A(a), n, 0.275, 0.071, -0.21)
    for i in range(3):
        slide(A(3.16 + 0.213 * i), 627 + 140 * i, 1150 + 130 * i, 0.105, 0.045, 0.48)
    for i in range(9):
        t = A(3.951) + i * 0.047
        tick(t, [267, 156, 197][i % 3], 0.031, 0.061, -0.35 + i * 0.054, 0.18)
    squeak(A(4.257), 352, 0.027, 0.145)
    sw(A(4.424), 0.243, 0.024, 360, 2800)
    thud(A(4.68), 0.148)
    clink(A(4.684), 1.33)
    tick(A(4.797), 590, 0.054, 0.188)
    sw(A(5.084), 0.215, 0.024, 460, 5800, 0.32)
    for j in range(4):
        t = A(5.37 + j * 0.222)
        sw(t, 0.172, 0.023, 310, 2700, (-1) ** j * 0.24)
        crisp(t + 0.032, 0.016, 0.111)
        clink(t + 0.094, 0.45)
    for j in range(2):
        for k in range(3):
            a = A(6.377 + j * 0.636 + 0.165 * k)
            squeak(a, 244 + j * 74 + k * 35, 0.034, 0.144)
            slide(a + 0.042, 576, 131, 0.077, 0.057)
        dip(A(6.827 + j * 0.703))
    crisp(A(8.106), 0.044, 0.221)
    crisp(A(8.36), 0.038, 0.137)
    slide(A(8.467), 242, 111, 0.177, 0.089)
    sw(A(8.865), 0.261, 0.031, 310, 3900)
    crunch(A(9.245), 0.7)
    ping(A(9.52), 0.88)
    vowel(
        10.112,
        0.351,
        0.132,
        [(0, 350), (0.32, 475), (0.66, 409), (1, 278)],
        [(394, 98, 1.15), (1470, 240, 0.82), (2730, 269, 0.16)],
    )
    for j, n in enumerate([62, 66, 69, 74, 78]):
        a = A(9.995 + 0.244 * j)
        tick(a, hz(n), 0.083, 0.185, (-1) ** j * 0.26, 0.22)
        slide(a, 425 + 49 * j, 127, 0.098, 0.078)
    ping(A(11.38), 0.74)
    lidpop(A(12.66), 1)
    sw(A(12.73), 0.234, 0.037, 470, 3900, 0.27)
    slide(A(12.935), 193, 752, 0.221, 0.137)
    for j in range(3):
        a = A(13.375 + j * 0.356)
        pluck(a, 78 + j * 2, 0.137, 0.066, (-1) ** j * 0.31, 1)
        tick(a + 0.053, 367, 0.081, 0.14, -0.11, 0.2)
    for j in range(3):
        water(A(14.813 + j * 0.82), 0.738, 0.042)
    for n in [195, 245]:
        t = t_(0.416)
        v = np.sin(2 * pi * n * t + 0.38 * np.sin(16 * t)) + 0.2 * np.sin(2 * pi * n * 3 * t)
        add(A(15.23), v * np.sin(pi * t / 0.416) ** 1.5, 0.038, -0.26)
    for j in range(3):
        slide(A(16.29 + j * 0.182), 248 + j * 68, 590 + j * 82, 0.118, 0.067, 0.3)
    sw(A(17.32), 0.23, 0.023, 610, 2810)
    thud(A(17.81), 0.121)
    thud(A(18.375), 0.102)
    for j, n in enumerate([62, 66, 69, 74, 78]):
        tick(A(18.562 + 0.113 * j), hz(n), 0.05, 0.245, (-1) ** j * 0.35, 0.15)
    clink(A(19.246), 0.83)
    bell(A(19.293), 86, 0.57, 0.052, 0.25)
    squeak(A(21.235), 212, 0.033, 0.313)
    thud(A(21.68), 0.132)
    clink(A(22.06), 0.82)
    sw(A(22.18), 0.344, 0.027, 342, 3309, -0.18)
    for j in range(2):
        slide(A(23.106 + j * 0.096), 189 + j * 55, 364 + j * 63, 0.156, 0.084, (-1) ** j * 0.39)
    ping(A(23.969), 0.62)
    crunch(A(24.572), 0.44)
    for j, n in enumerate([74, 78, 81, 86]):
        bell(A(25.32) + j * 0.071, n, 0.56, 0.088, (-1) ** j * 0.27)
    for i, n in enumerate([50, 57, 66, 73]):
        pluck(26.037 + i * 0.014, n, 0.62, 0.084, 0.14, 0)
    sw(26.095, 0.183, 0.027, 630, 4230)
    slide(26.167, 187, 484, 0.17, 0.153)
    lidpop(26.307, 0.58)
    vowel(
        26.584,
        0.303,
        0.137,
        [(0, 339), (0.34, 432), (0.64, 352), (1, 288)],
        [(399, 99, 1.3), (1400, 191, 0.85), (2450, 205, 0.23)],
    )
    for i, n in enumerate([50, 57, 62, 66, 74, 81]):
        pluck(26.698 + 0.011 * i, n, 0.445, 0.103 / (1 + 0.19 * i), (-1) ** i * 0.18)
    effects = M * linear(settings["effects_db"])
    effects[-2880:] *= np.linspace(1, 0, 2880)[:, None]
    mix = voice[:, None] + music + effects

    pk = maximum_filter1d(abs(mix).max(axis=1), int(sr * 0.018))
    reduction = np.minimum(1, linear(settings["ceiling_dbfs"]) / np.maximum(1e-7, pk))
    mix *= uniform_filter1d(reduction, int(sr * 0.014))[:, None]
    print("Peak and RMS", np.max(abs(mix)), np.std(mix))
    out("02_music", music)
    out("03_effects", effects)
    out("04_mix", mix)
