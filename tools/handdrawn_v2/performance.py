"""Performance pass on clean stems. Control points describe this take, not all episodes."""

import numpy as np, parselmouth as pm
from parselmouth.praat import call
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
from timeline import *

SR = 48000
# Cue -> (peak location within the phrase, semitones, emphasis dB).
# Each cue has a neutral attack and release. Do not reuse 026's absolute timestamps.
READINGS = {
    23: {
        0: (0.44, 1.1, 1.5),
        1: (0.64, 0.65, 1.1),
        2: (0.08, -0.46, -1),
        3: (0.48, 1.2, 1.85),
        4: (0.5, 0.65, 1),
        6: (0.47, 0.57, 0.85),
        7: (0.15, -0.95, -1.1),
        10: (0.23, 0.88, 1.3),
        11: (0.43, 0.42, 1),
        13: (0.36, 0.5, 1.75),
        14: (0.36, -0.65, -0.5),
        16: (0.6, 0.56, 1),
        17: (0.7, -0.32, 0.6),
    },
    24: {
        0: (0.62, 0.94, 1.35),
        1: (0.54, 0.34, 0.5),
        2: (0.59, 1.13, 1.85),
        3: (0.42, 0.58, 1),
        6: (0.22, 0.93, 1.4),
        7: (0.19, -0.83, -0.83),
        8: (0.67, 0.53, 0.6),
        9: (0.4, 0.3, 0.4),
        11: (0.4, 0.41, 1.1),
        12: (0.66, 0.84, 1.1),
        13: (0.2, 0.66, 1.25),
        14: (0.58, -0.55, 0.73),
        15: (0.65, 0.87, 1.2),
        17: (0.25, 0.6, 0.7),
        18: (0.77, -0.4, -0.4),
    },
    25: {
        0: (0.4, 0.56, 0.5),
        1: (0.55, 1.08, 1.7),
        3: (0.44, 0.4, 0.55),
        4: (0.49, 0.74, 1),
        5: (0.56, 1, 1.7),
        6: (0.24, -0.61, -0.3),
        7: (0.38, 0.8, 1.3),
        9: (0.29, 0.69, 1),
        11: (0.34, -0.33, 0.7),
        12: (0.26, 0.86, 1.7),
        13: (0.52, -0.48, -0.6),
        16: (0.16, -0.75, -0.4),
        17: (0.4, 0.51, 1),
        18: (0.28, 0.58, 0.8),
        19: (0.31, 0.77, 1.65),
    },
    29: {
        0: (0.76, 1.03, 1.5),
        1: (0.73, 1, 2),
        2: (0.42, 0.54, 0.97),
        4: (0.41, -0.6, -0.6),
        5: (0.35, 0.56, 0.75),
        7: (0.62, 0.61, 0.88),
        8: (0.19, -0.81, -1.2),
        9: (0.46, 0.75, 1.23),
        10: (0.45, 1.32, 0.9),
        11: (0.58, -0.55, 1.28),
        13: (0.37, 0.51, 1),
        14: (0.55, -0.77, 1.8),
        15: (0.26, 0.54, 0.7),
        17: (0.36, 0.76, 1.05),
    },
    30: {
        0: (0.76, 0.8, 1.1),
        1: (0.65, 0.9, 1.5),
        3: (0.49, 0.72, 1),
        4: (0.41, 0.7, 0.72),
        5: (0.35, -0.8, 1),
        7: (0.48, 0.6, 0.9),
        9: (0.48, 0.71, 0.72),
        10: (0.66, -0.58, -0.7),
        12: (0.51, 0.6, 1),
        14: (0.2, 0.74, 0.6),
        16: (0.55, -0.54, 1.6),
        18: (0.2, -0.65, 1.2),
    },
    31: {
        0: (0.81, 0.96, 1.4),
        1: (0.34, 0.45, 0.6),
        3: (0.64, 0.53, 0.55),
        5: (0.49, 0.62, 0.8),
        7: (0.38, 0.96, 1.2),
        9: (0.56, 0.85, 1.2),
        10: (0.56, 0.73, 1.1),
        11: (0.38, -0.87, 1.75),
        13: (0.31, 0.7, 0.7),
        14: (0.68, 0.9, 1.34),
        16: (0.63, -0.46, 0.48),
    },
    32: {
        0: (0.22, 0.98, 1.1),
        1: (0.42, 0.86, 1.3),
        2: (0.58, 0.63, 0.87),
        4: (0.67, 0.66, 0.77),
        5: (0.37, -0.53, -0.63),
        7: (0.68, 0.75, 1.3),
        8: (0.39, 0.75, 1),
        10: (0.72, 0.48, 0.7),
        12: (0.64, -0.6, 0.86),
        13: (0.42, 0.59, 0.9),
        14: (0.6, 0.7, 1),
        15: (0.27, 0.68, 1.2),
    },
}
# Long form emphasis is set per chapter, with lighter inflection on data.
FOCUS = {
    1: [0, 2, 4, 7, 10, 12],
    2: [0, 2, 5, 7, 10, 12],
    3: [1, 4, 5, 7, 8],
    4: [0, 3, 5, 7, 12, 14, 17, 19, 22, 25, 27, 29, 32],
    5: [1, 4, 7, 10, 13, 15, 18, 20],
    6: [1, 3, 7, 10, 12, 15, 18, 21, 24, 27],
}
FORTUNE = [
    0,
    1,
    3,
    4,
    8,
    12,
    15,
    19,
    21,
    22,
    24,
    26,
    30,
    32,
    33,
    36,
    39,
    40,
    43,
    48,
    49,
    52,
    56,
    59,
    61,
    62,
    65,
    68,
    71,
    75,
    78,
    82,
    85,
    86,
    90,
    92,
    94,
    95,
    97,
    99,
    100,
    103,
    107,
    108,
    109,
    111,
    112,
    113,
    114,
    119,
    120,
    125,
    128,
    130,
    132,
    135,
    137,
    139,
    141,
    145,
    147,
    148,
    150,
    151,
    152,
]
QUIET = [
    1,
    12,
    26,
    39,
    52,
    59,
    65,
    85,
    94,
    100,
    107,
    109,
    132,
    137,
    139,
    141,
    145,
    147,
    148,
    150,
    151,
    152,
]
BREATHS = {
    23: [(2.42, 2.55), (3.10, 3.29), (10.01, 10.48), (18.84, 19.15)],
    24: [(5.35, 5.67), (8.7, 8.83), (19.91, 20.15), (23.98, 24.26)],
    25: [(2.4, 2.54), (7.46, 7.77), (16.38, 16.68), (20.49, 20.78)],
    29: [(4.19, 5.31), (8.73, 9.09), (15.22, 16.1), (21.87, 22.36), (29.13, 30.06)],
    30: [
        (4.84, 5.57),
        (6.52, 6.74),
        (8.17, 8.62),
        (10.11, 10.88),
        (19.55, 20.39),
        (24.23, 25),
    ],
    31: [(3.16, 3.54), (8.75, 9.38), (13.59, 14), (21.91, 22.56)],
    32: [(2.41, 2.49), (25.37, 25.47)],
}


def perform(v, cues, notes, breaths=()):
    pts = [(-1, 0, 0)]
    for i, (peak, key, db) in sorted(notes.items()):
        if not 0 <= i < len(cues):
            raise ValueError(i)
        a, b, _ = cues[i]
        mid = a + (b - a) * peak
        pts.extend(
            [(max(a, mid - 0.33), 0, 0), (mid, key, db), (min(b, mid + 0.34), 0, 0)]
        )
    tm, st, gain = np.array(pts).T
    if (np.diff(tm) < 0).any():
        raise ValueError("cue order")
    # Praat PSOLA preserves formants and the original articulation clock.
    s = pm.Sound(v, sampling_frequency=SR)
    edit = call(s, "To Manipulation", 0.008, 112, 440)
    old = call(edit, "Extract pitch tier")
    new = call("Create PitchTier", "reading", 0, s.duration)
    for i in range(1, call(old, "Get number of points") + 1):
        t = call(old, "Get time from index", i)
        freq = call(old, "Get value at index", i)
        call(new, "Add point", t, freq * 2 ** (np.interp(t, tm, st) / 12))
    call([new, edit], "Replace pitch tier")
    w = call(edit, "Get resynthesis (overlap-add)").values[0].copy()
    if len(v) != len(w):
        raise ValueError("time drift")
    # Keep the original signal away from active pitch edits.
    t = np.arange(len(v)) / SR
    a = np.clip(np.abs(np.interp(t, tm, st)) * 12, 0, 1)
    y = (v + (w - v) * a) * 10 ** (np.interp(t, tm, gain) / 20)
    for x, z in breaths:
        sl = slice(round(x * SR), round(z * SR))
        y[sl] *= 10 ** (-14 * signal.windows.tukey(len(y[sl]), 0.24) / 20)
    return y.astype("f")


def render_voice(n):
    path, start, end, clock, frames, cap, _, _ = load(n)
    src = wavfile.read(path)
    fs, v = src
    assert v.dtype == np.int16 and v.ndim == 1
    v = v[round(start * fs) : round(end * fs)] / 32768
    v = signal.resample_poly(v, SR // math.gcd(SR, fs), fs // math.gcd(SR, fs))
    notes = (
        READINGS[n]
        if n >= 23
        else {
            i: (0.47, 0.62 if i % 3 else -0.48, 1.24 if i % 3 else 0.7)
            for i in FOCUS[n]
            if i < len(cap)
        }
    )
    v = perform(v, cap, notes, BREATHS.get(n, []))
    for start, change in reversed(clock.edits):
        j = round(start * SR)
        k = j + max(0, round(-change * SR))
        left, right = v[:j], v[k:]
        if change < 0 and np.sqrt(np.mean(v[j:k] ** 2)) > 0.026:
            raise ValueError((n, "speech cut", start))
        fade = np.linspace(0, 1, 384)
        left[-384:] *= fade[::-1]
        right[:384] *= fade
        v = np.concatenate((left, np.zeros(max(0, round(change * SR))), right))
    if n == 32:
        frames = data("timing_v2.json")["frames"]
    v = np.pad(v, (0, frames * 3200 - len(v)))
    v = np.frombuffer(
        subprocess.check_output(
            [
                FF,
                "-loglevel",
                "error",
                "-f",
                "f32le",
                "-ar",
                "48000",
                "-ac",
                "1",
                "-i",
                "-",
                "-af",
                "highpass=f=65,acompressor=threshold=.135:ratio=2:attack=8:release=90:makeup=1.2",
                "-f",
                "f32le",
                "-",
            ],
            input=v.astype("<f4").tobytes(),
        ),
        "<f4",
    ).copy()
    v *= 0.119 / np.sqrt(np.mean(v * v))
    return v


def winter_voice():
    sys.path.insert(0, str(SRC / "fortune"))
    import sound6 as orig

    os.chdir(SRC / "fortune")
    v, cap, bounds = orig.build()
    os.chdir(ROOT)
    for j, (start, end) in enumerate(zip(bounds, bounds[1:])):
        i0 = orig.A[j]
        cs = [[a - start, b - start, c] for a, b, c in cap[i0 : orig.A[j + 1]]]
        notes = {
            i - i0: (
                0.42,
                -0.68 if i in QUIET else 0.77,
                (-0.58 if i in QUIET else 1.15),
            )
            for i in FORTUNE
            if i0 <= i < orig.A[j + 1]
        }
        sl = slice(round(start * SR), round(end * SR))
        v[sl] = perform(v[sl], cs, notes)
    write_srt("winter", cap)
    return v, cap, bounds


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        v = winter_voice()[0] if arg == "winter" else render_voice(int(arg))
        print(arg, len(v) / SR, flush=True)
        wavfile.write(OUT / (arg + ".stem.wav"), SR, v.astype("f"))
