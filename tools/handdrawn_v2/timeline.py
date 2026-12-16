"""All cues refer to the original recording, in seconds after the leading trim."""

from studio import *
from bisect import bisect_right
import re

# Insert reaction beats only at quiet joins. Remove selected dead air, never compress speech.
EDITS = {
    23: [(2.49, 0.34), (10.22, 0.15)],
    24: [(5.54, 0.28), (19.98, 0.27)],
    25: [(2.48, 0.28), (7.78, 0.36)],
    29: [(4.24, -0.30), (8.82, -0.23), (15.20, -0.35), (29.24, -0.31)],
    30: [(8.25, -0.34), (10.19, -0.44), (19.65, -0.54), (24.34, -0.55)],
    31: [(8.87, -0.41), (21.94, -0.43)],
    32: [],
}


class Clock:
    def __init__(self, edits=()):
        self.edits = sorted(edits)
        if any(
            a + max(0, -b) >= c for (a, b), (c, d) in zip(self.edits, self.edits[1:])
        ):
            raise ValueError("Overlapping edits")

    def at(self, t):
        return t + sum(max(d, a - t) if d < 0 else d for a, d in self.edits if t >= a)

    def source(self, t):
        for a, d in self.edits:
            if t < a:
                break
            if t < a + d:
                return a, (t - a) / d
            t -= d
        return t, None


def srt_clock(stamp):
    h, m, s = stamp.replace(",", ".").split(":")
    return 3600 * int(h) + 60 * int(m) + float(s)


def stamp(t):
    s = round(t * 1000)
    return f"{s // 3600000:02}:{s // 60000 % 60:02}:{s // 1000 % 60:02},{s % 1000:03}"


def write_srt(name, cap):
    text = "".join(
        f"{i + 1}\n{stamp(a)} --> {stamp(b)}\n{c}\n\n"
        for i, (a, b, c) in enumerate(cap)
    )
    (OUT / (name + ".srt")).write_text(text, "utf8")


def subtitle(caps, t):
    return next((c for a, b, c in caps if a <= t < b), "")


def load(n):
    import wave

    clock = Clock(EDITS.get(n, []))
    if n <= 6 or 29 <= n <= 31:
        num = n if n <= 6 else n - 22
        plan = data(SRC / "gym" / f"plan{num}.json")
        r = plan["rate"]
        cap = [
            [a * r, min(plan["end"] - plan["start"], b * r), s]
            for a, b, s in plan["cap"]
        ]
        shots = [[a * r, d] for a, d in plan["shots"]]
        begin = plan["start"]
        end = plan["end"]
        path = ROOT / f"gym{num}.wav"
    else:
        path = ROOT / f"{n}.wav"
        with wave.open(str(path)) as f:
            end = f.getnframes() / f.getframerate()
        begin = 0
        cap = [
            [srt_clock(a), srt_clock(b), c.strip()]
            for a, b, c in re.findall(
                r"(\d\d:\d\d:\d\d,\d+) --> (\d\d:\d\d:\d\d,\d+)\n([^\n]+)",
                (ROOT / f"{n}.srt").read_text("utf-8-sig"),
            )
        ]
        shots = []
    frames = math.ceil((clock.at(end - begin) + (0.31 if n < 6 else 0.78)) * 15)
    captions = []
    for a, b, s in cap:
        for point, dt in clock.edits:
            if dt > 0 and a < point < b:
                b = point
        captions.append([clock.at(a), clock.at(b - 1e-6), s])
    return path, begin, end, clock, frames, cap, captions, shots
