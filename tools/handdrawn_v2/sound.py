"""Music, foley and word-level sound direction on the same timebase as the animation."""

import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
from timeline import *
from performance import SR

pi = np.pi


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


# The cue is the CONTACT, not the cut. 'oh' and 'yum' have space on the speech stem.
BOOK = {
    23: "0.09 ice 1.08 flip 2.49 oh 3.07 door 4.41 ice 5.88 ice 6.28 pour 7.55 pour 8.24 whirl 9.42 tap 10.22 yum 11.6 door 14.33 lift 15.98 lift 17.15 bell 19.47 walk 20.07 wheel 21.83 pop 23.43 sip 24.47 yum",
    24: "0.12 cloth 1.34 tap 2.35 flip 3.45 cash 5.54 oh 6.22 slide 7.64 walk 8.98 tap 10.03 wind 11.78 wind 12.72 walk 14.39 walk 15.66 bell 17.19 zip 18.66 shine 19.98 yum 20.64 slide 22.36 flip 23.44 click 24.48 slide 26.15 shine",
    25: "0.19 plate 0.88 door 1.54 cloth 2.48 oh 2.79 plate 3.38 tap 4.12 tap 4.99 pop 5.21 pop 5.43 pop 5.65 pop 5.87 pop 6.48 tumble 7.78 oh 8.06 door 9.16 plate 10.32 tap 10.58 tap 10.87 plate 12.19 flip 14.31 lift 15.51 cash 16.77 slide 18.26 plate 19.65 thud 20.67 air 22.8 crunch 23.46 plate 25.19 yum",
    29: "0.68 stamp 1.5 run 2.68 flip 3.19 cash 4.52 oh 5.48 slide 6.54 tap 9.27 run 10.14 run 11.34 click 12.62 tap 13.32 flip 14.1 cash 16.24 stamp 17.28 tumble 18.77 tick 19.5 drop 20.32 wind 22.49 slide 24.66 tap 26.48 flip 27.61 cash 28.39 drop 30.9 stamp 32.05 slide 33.5 lift 35.58 bell",
    30: "0.03 cloth 1.23 tick 2.2 tick 2.98 drop 4.6 flip 5.36 cash 6.83 iron 8.76 drop 10.65 oh 11.52 click 13.33 tick 14.19 tick 15.79 tap 17.56 phone 18.38 keys 20.61 cash 22.41 cash 23.89 drop 25.21 wheel 27.75 walk 28.83 wind 30.97 flip 32.7 click 34.28 thud",
    31: "0.07 shine 1.62 lift 3.26 oh 3.85 run 5.59 run 7.46 run 9.47 cloth 11.44 bell 13.02 lift 14.27 flip 15.36 drop 16.59 run 18.8 cash 20.61 click 21.92 yum 22.64 stamp 24.25 shine 25.61 run 27.8 stamp 29.12 shine",
    32: "1.63 air 2.37 tap 7.23 plate 9.23 stamp 12.52 keys 17.39 cloth 20.41 flip 24.91 lift 29.52 cloth 31.54 yum",
    1: "0.22 cloth 1.95 click 3.3 drop 4.6 cash 6.49 iron 7.76 thud 9.78 click 13.62 tick 15.83 wind 18.04 phone 19.43 keys 22.02 cash 23.2 cash 24.4 cash 26.14 drop 28.77 lift",
    2: "0.21 run 1.85 run 4.81 run 6.71 click 8.11 drop 9.97 run 13.74 cloth 14.97 cloth 17.32 cash 19.54 slide 21.54 thud 24.87 pour 27.22 flip 29.31 tick 30.6 run 32.11 run 34.53 door 37.88 click 39.9 keys",
    3: "0.22 flip 1.81 cash 3.48 keys 5.99 slide 8.23 drop 11.21 keys 12.57 click 14.91 thud 17.78 stamp 20.91 keys 24.22 cash 26.17 lift",
    4: "0.11 slide 2.66 keys 4.84 click 6.82 drop 8.92 cash 12.37 flip 15.92 lift 18.43 shine 21.92 keys 26.37 run 28.87 phone 31.65 keys 34.11 tap 37.9 drop 39.54 tick 42.36 shine 45.53 tick 47.14 tick 49.91 stamp 51.56 stamp 53.64 tap 55.83 keys 58.17 cash 59.77 tumble 62.98 run 65.91 wind 68.87 tap 72.62 slide 75.36 cash 77.52 keys 82.27 click 84.71 phone 88.22 lift",
    5: "0.44 flip 3.75 drop 5.26 tick 6.67 tick 8.59 wind 11.78 cash 14.04 cash 16.12 walk 19.58 door 22.28 cloth 24.56 cloth 26.28 cash 28.56 flip 32.27 run 35.31 run 37.79 slide 40.56 lift 44.98 lift 47.45 click 49.38 run 51.13 run 53.43 click 55.98 drop 58.28 stamp 60.24 drop 62.73 shine",
    6: "0.21 iron 2.64 iron 4.7 slide 6.82 plate 9.37 crunch 10.51 plate 12.66 cloth 14.8 tick 16.87 bell 19.5 lift 21.7 plate 25.83 shine 30.4 door 32.41 plate 35.01 run 37.42 run 39.32 plate 42.83 wheel 46.77 walk 50.23 phone 53.14 keys 54.67 bell 58.19 phone 60.53 keys 62.12 keys 64.56 keys 66.47 keys 68.12 drop 71.76 tick 73.63 slide 74.66 keys 76.94 phone 79.37 shine",
}


def parse(n):
    items = BOOK[n].split()
    return [(float(a), k) for a, k in zip(items[::2], items[1::2], strict=True)]


class Band:
    def __init__(self, size, seed):
        self.fx = np.zeros((size, 2), "f")
        self.m = np.zeros_like(self.fx)
        self.rng = np.random.default_rng(seed)

    def add(self, a, y, vol, pan=0, music=False):
        i = max(0, round(a * SR))
        l = min(len(y), len(self.fx) - i)
        if l <= 0:
            return
        dst = self.m if music else self.fx
        dst[i : i + l] += y[:l, None] * vol * np.array([1 - pan, 1 + pan])

    def note(self, a, f, d, g, end=None, pan=0, kind="bell", music=False):
        t = np.arange(round(SR * d)) / SR
        u = t / d
        phase = 2 * pi * t * (f + 0.5 * ((end or f) - f) * u)
        v = np.sin(phase)
        h = {
            "bell": (2.71, 4.12),
            "wood": (1.54, 3.79),
            "pluck": (2.001, 3.017),
            "bass": (2, 3),
        }[kind]
        y = (
            v
            + (0.23 if kind == "bell" else 0.41) * np.sin(h[0] * phase) * np.exp(-5 * u)
            + 0.17 * np.sin(h[1] * phase) * np.exp(-12 * u)
        )
        x = (
            (1 - np.exp(-t * (360 if kind != "bass" else 180)))
            * np.exp(-4.7 * u)
            * np.minimum(1, 25 * (1 - u))
        )
        self.add(a, y * x, g, pan, music)

    def noise(self, a, d, g, lo, hi, pan=0, music=False):
        t = np.arange(round(d * SR)) / SR
        y = signal.sosfilt(
            signal.butter(2, [lo, hi], fs=SR, btype="bandpass", output="sos"),
            self.rng.standard_normal(len(t)),
        )
        self.add(a, y / (np.std(y) + 1e-7) * np.sin(pi * t / d) ** 1.65, g, pan, music)

    def vocal(self, a, question):
        d = 0.239 if question else 0.282
        t = np.arange(round(SR * d)) / SR
        u = t / d
        f = np.interp(
            u,
            [0, 0.28, 0.75, 1],
            [317, 333, 482, 496] if question else [406, 443, 337, 303],
        )
        ph = 2 * pi * np.cumsum(f) / SR
        y = sum(
            np.sin(j * ph)
            / j**0.9
            * (
                0.17
                + np.exp(-(((j * f - 470) / 380) ** 2))
                + 0.28 * np.exp(-(((j * f - 1640) / 300) ** 2))
            )
            for j in range(1, 10)
        )
        self.add(a, y * np.sin(pi * u) ** 0.86, 0.133, 0.045)

    def action(self, a, k):
        note = self.note
        noise = self.noise
        r = self.rng
        if k in ("oh", "yum"):
            self.vocal(a, k == "oh")
        elif k in ("cash", "bell", "door", "shine", "phone", "plate", "iron", "ice"):
            scale = {
                "cash": [81, 85, 88, 93],
                "bell": [76, 83],
                "door": [81, 78],
                "shine": [74, 78, 81, 90],
                "phone": [78, 85],
                "plate": [88, 89, 96],
                "iron": [62, 71, 82],
                "ice": [94, 83, 93, 88, 98],
            }[k]
            for j, p in enumerate(scale):
                note(
                    a
                    + j
                    * (
                        0.16
                        if k == "door"
                        else 0.08
                        if k in ("phone", "shine")
                        else 0.043
                    ),
                    hz(p),
                    0.48 if k != "ice" else 0.23,
                    0.056 if j < 2 else 0.031,
                    pan=0.15 * (-1) ** j,
                )
            if k in ("iron", "ice", "plate"):
                noise(a, 0.052, 0.032, 730, 8190)
        elif k in ("drop", "lift", "pop", "click", "tap", "thud", "tick", "stamp"):
            f, z, d = {
                "drop": (515, 98, 0.39),
                "lift": (355, 1030, 0.26),
                "pop": (335, 764, 0.14),
                "click": (1189, 663, 0.09),
                "tap": (590, 360, 0.1),
                "thud": (227, 66, 0.24),
                "tick": (976, 512, 0.1),
                "stamp": (188, 61, 0.24),
            }[k]
            note(a, f, d, 0.109, z, kind="wood")
            if k in ("stamp", "thud"):
                noise(a, 0.084, 0.061, 110, 6300)
                note(a + 0.094, 459, 0.12, 0.055, 260, kind="wood")
                if k == "stamp":
                    noise(a + 0.14, 0.12, 0.021, 1420, 8400)
        elif k in ("walk", "wheel", "keys", "run", "tumble", "zip", "crunch"):
            count, space = {
                "walk": (3, 0.246),
                "wheel": (8, 0.095),
                "keys": (6, 0.072),
                "run": (5, 0.218),
                "tumble": (9, 0.093),
                "zip": (31, 0.013),
                "crunch": (39, 0.005),
            }[k]
            for j in range(count):
                q = a + j * space + r.uniform(0, 0.01)
                if k in ("zip", "crunch"):
                    noise(
                        q,
                        0.013 + r.uniform(0.002, 0.016),
                        (0.025 if k == "zip" else 0.054) * (1 - 0.7 * j / count),
                        r.uniform(280, 2200),
                        r.uniform(5400, 9900),
                    )
                else:
                    f = 151 if k in ("walk", "run") else r.uniform(380, 690)
                    note(
                        q,
                        f,
                        0.12,
                        0.074 if k in ("walk", "run") else 0.049,
                        f * 0.43,
                        0.15 * (-1) ** j,
                        "wood",
                    )
                    noise(q, 0.044, 0.021, 600, 4770)
            if k == "zip":
                note(a, 250, 0.41, 0.048, 1220)
        elif k in ("wind", "slide", "cloth", "air", "flip"):
            noise(
                a,
                {"wind": 0.98, "slide": 0.36, "cloth": 0.25, "air": 0.21, "flip": 0.15}[
                    k
                ],
                0.028 if k != "wind" else 0.022,
                206,
                1850 if k == "wind" else 5670,
                -0.18,
            )
            if k == "flip":
                noise(a + 0.098, 0.092, 0.038, 1076, 9100, 0.16)
            if k == "slide":
                note(a + 0.07, 627, 0.24, 0.031, 253)
        elif k in ("pour", "whirl", "sip"):
            noise(a, 0.61, 0.019, 295, 3100)
            for j in range(17):
                f = r.uniform(350, 1330)
                note(
                    a + 0.034 * j,
                    f,
                    0.056,
                    0.033,
                    f * (1.5 if k != "sip" else 0.56),
                    r.uniform(-0.24, 0.24),
                    "pluck",
                )
            if k == "whirl":
                self.action(a + 0.21, "ice")
        else:
            raise KeyError(k)

    def score(self, n, duration, events):
        root, bpm = {
            1: (62, 116),
            2: (60, 122),
            3: (59, 109),
            4: (60, 124),
            5: (57, 106),
            6: (62, 110),
            23: (62, 134),
            24: (57, 126),
            25: (60, 131),
            29: (60, 127),
            30: (62, 130),
            31: (64, 135),
        }[n]
        q = 60 / bpm
        for j in range(int((duration - 0.75) / q)):
            t = j * q
            section = j // 16
            r = root + [0, 9, 5, 7, 0, 5, 2, 7][(j // 4 + n) % 8]
            third = 3 if r - root in [2, 9] else 4
            if n == 6 and t > duration - 12:
                continue
            if any(
                a - 0.27 < t < a + 0.24 and k in ("oh", "yum", "drop", "stamp", "cash")
                for a, k in events
            ):
                continue
            if j % 2 == 0:
                self.note(
                    t,
                    hz(r - 24 + 7 * (j % 4 == 2)),
                    0.47,
                    0.099,
                    kind="bass",
                    music=True,
                )
                self.note(t, 111, 0.119, 0.046, 46, music=True)
            if j % 2:
                self.note(t, 556, 0.086, 0.033, 350, -0.06, "wood", True)
                self.noise(t, 0.049, 0.011, 1980, 8150, music=True)
            if j % 4 != 3:
                for i, h in enumerate([0, third, 7, 14]):
                    self.note(
                        t + 0.51 * q + 0.009 * i,
                        hz(r - 12 + h),
                        0.28,
                        0.022,
                        pan=0.11 * (i - 2),
                        kind="pluck",
                        music=True,
                    )
            if j % 8 in [0, 1, 3, 6, 7] and (n > 6 or section % 2 == 0):
                self.note(
                    t + 0.025,
                    hz(r + [7, 12, third, 14, 7, 12, third, 7][(j + n) % 8]),
                    0.37,
                    0.034,
                    pan=0.19 * (-1) ** j,
                    kind="pluck",
                    music=True,
                )
        if n >= 6:
            for i, h in enumerate([0, 4, 7, 12, 19]):
                self.note(
                    duration - 0.58 + 0.051 * i,
                    hz(root + h),
                    0.38,
                    0.052,
                    pan=0.1 * (i - 2),
                    kind="pluck",
                    music=True,
                )

    def mix(self, v, events):
        for a, k in events:
            self.action(a, k)
            if k in ("yum", "oh", "cash", "stamp", "drop"):
                x = max(0, int(SR * (a - 0.14)))
                z = min(len(v), int(SR * (a + 0.42)))
                self.m[x:z] *= (1 - 0.80 * signal.windows.tukey(z - x, 0.52))[:, None]
        rms = np.sqrt(np.maximum(0, uniform_filter1d(v * v, 5200)))
        self.m *= 10 ** ((-3.7 / 20) * np.clip(rms / 0.089, 0, 1))[:, None]
        self.m[-18400:] *= np.linspace(1, 0, 18400)[:, None]
        return 0.94 * np.tanh((v[:, None] + self.m + self.fx) / 0.94)


def master(n):
    fs, v = wavfile.read(OUT / f"{n}.stem.wav")
    if fs != SR:
        raise ValueError("sample rate")
    if n == "winter":
        sys.path.insert(0, str(SRC / "fortune"))
        import sound6 as orig

        cfg = data(SRC / "fortune" / "timing.json")
        y = orig.music(v, cfg["cue"], cfg["acts"])
        b = Band(len(v), 612)
        for i, offset, k in [
            (0, 0.01, "cloth"),
            (3, 0.04, "lift"),
            (19, 0.16, "tap"),
            (22, 0.74, "flip"),
            (39, 0.81, "cloth"),
            (48, 0.26, "tick"),
            (59, 0.45, "cloth"),
            (86, 0.33, "tap"),
            (112, 0.03, "drop"),
            (137, 0.48, "cloth"),
            (148, 0.24, "cloth"),
        ]:
            b.action(cfg["cue"][i][0] + offset, k)
        y = np.clip(y + b.fx * 0.8, -0.98, 0.98)
    else:
        clock = Clock(EDITS.get(n, []))
        events = [(clock.at(a) - 0.012, k) for a, k in parse(n)]
        for i, (a, k) in enumerate(parse(n)):
            if any(abs(a - p) < 0.0001 and gap > 0 for p, gap in clock.edits):
                events[i] = (clock.at(a - 0.001) + 0.01, k)
        b = Band(len(v), n)
        if n == 32:
            sys.path.insert(0, str(ROOT))
            import music_v2 as tk

            tk.score()
            b.fx += tk.F
            b.m += tk.M * 1.34
        else:
            b.score(n, len(v) / SR, events)
            b.m *= 1.36 if n > 6 else 1.22
        y = b.mix(v, events)
    y[-1440:] *= np.linspace(1, 0, 1440)[:, None]
    wavfile.write(OUT / f"{n}.mix.wav", SR, y.astype("f"))
    print(n, "mix", round(len(y) / SR, 2), flush=True)


if __name__ == "__main__":
    for n in sys.argv[1:]:
        master(n if n == "winter" else int(n))
