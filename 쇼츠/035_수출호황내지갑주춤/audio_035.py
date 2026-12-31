"""Leda 보존, 2:1 음성 압축과 035 고유의 3막 소리."""

import numpy as np
from scipy.ndimage import uniform_filter1d
from timeline import WAV, N, CONTACTS
import sound

SETTINGS = dict(
    compressor_ratio=2,
    threshold_dbfs=-17,
    bgm_relative_db=-19,
    voice_duck_db=7,
    pitch=[],
    emphasis=[],
    breaths=[],
    breaks=[],
)


def voice_pcm():
    # 프로필의 고역 보정과 21ms 프리롤만 적용. 시간 변환, 삽입, 잘라내기 없음.
    x = sound.narration(WAV, N, [])
    rms = np.sqrt(np.maximum(1.0e-12, uniform_filter1d(x * x, 1440)))
    above = np.maximum(0, 20 * np.log10(rms) - SETTINGS["threshold_dbfs"])
    gain = uniform_filter1d(above * (1 / SETTINGS["compressor_ratio"] - 1), 720)
    return x * sound.linear(gain)


def motif(m):
    # 112.5 BPM. 배의 세 음이 지갑 앞에서 한 박자 늦게 되돌아온다.
    step = 8 / 15
    chords = [(50, 57, 66, 69, 73), (47, 54, 62, 66, 69), (43, 50, 59, 62, 66), (45, 52, 61, 64, 71)]
    for bar in range(20):
        t = bar * 4 * step
        bass, fifth, low, mid, high = chords[bar % 4]
        m.pluck(t, bass, 0.71, 0.116, -0.08, 1)
        m.pluck(t + step * 2.5, fifth, 0.43, 0.076, 0.05, 1)
        for j in (1, 3):
            m.brush(t + j * step, 0.016 if bar < 6 else 0.011)
        if bar in (2, 5, 8, 10, 14, 18):
            continue
        if bar < 6:
            notes = [(0, low), (0.5, mid), (1.5, high), (3, mid)]
        elif bar < 13:
            notes = [(0.5, mid), (2, low), (3.5, low - 5)]
        else:
            notes = [(0, low), (1, high), (1.5, mid), (2.5, high)]
            m.bell(t + 1.5 * step, high + 12, 0.49, 0.045, 0.3)
        for j, (offset, note) in enumerate(notes):
            m.pluck(t + offset * step, note, 0.39, 0.069, (-1) ** j * 0.22, bar % 3)
    for j, n in enumerate((50, 57, 66, 73, 76)):
        m.pluck(42.52 + j * 0.047, n, 0.6, 0.076, 0.08, 1)


def prepare_score(voice):
    # 미리 만든 반주의 RMS를 해설과 대조해 보정한 뒤, 공통 믹서에서 발화에만 덕킹한다.
    music = np.zeros((len(voice), 2))
    motif(sound.instruments(music, 350))
    start, stop = round(16.00 * 48000), round(16.20 * 48000)
    music[start:stop] = 0
    ramp = np.linspace(0, 1, 720)[:, None]
    music[start - 720 : start] *= 1 - ramp
    music[stop : stop + 720] *= ramp
    gain = (
        np.std(voice)
        / np.std(music)
        * sound.linear(SETTINGS["bgm_relative_db"] - sound.settings["score_db"])
    )
    sound.settings["voice_duck_db"] = SETTINGS["voice_duck_db"]

    def score(m):
        # 공통 패너의 좌·우 끝은 각각 sqrt(2) 증폭된다.
        for ch, pan in enumerate((-1, 1)):
            m.add(0, music[:, ch], gain / np.sqrt(2), pan)

    return score


def foley(f):
    for frame, name in CONTACTS:
        t = frame / 15
        if name in ("신문", "장부", "전달", "메모", "봉투개봉"):
            f.crisp(t, 0.038, 0.135)
            f.sw(t + 0.012, 0.15, 0.022, 690, 6000)
            if name == "메모":
                f.tick(t, 662, 0.083, 0.15)
        elif name == "접시":
            f.clink(t, 0.79)
        elif name == "연필":
            for i in range(11):
                f.sw(t + i * 0.059, 0.065, 0.023, 1750 + i * 100, 6600, 0.04 * i - 0.2)
            f.tick(t, 811, 0.062, 0.1)
        elif name == "지갑":
            f.tick(t, 380, 0.112, 0.11)
            f.brush(t + 0.032, 0.039)
        elif name in ("걸쇠", "팻말", "사원증"):
            f.tick(t, 472 if name == "걸쇠" else 294, 0.105, 0.17, -0.13)
            f.thud(t, 0.082)
            f.tick(t + 0.055, 210, 0.067, 0.13, 0.1)
        elif name in ("화물", "바구니", "봉투"):
            f.thud(t, 0.135)
            f.crisp(t, 0.031, 0.18)
            if name == "화물":
                f.water(t + 0.04, 0.44, 0.025)
        elif name == "유리":
            f.tick(t, 1220, 0.062, 0.19)
            f.bell(t + 0.02, 78, 0.42, 0.089, 0.13)
            f.sw(t + 0.07, 0.36, 0.011, 600, 2560)
        elif name == "도장":
            f.thud(t, 0.184)
            f.brush(t, 0.053)
            f.ping(t + 0.077, 0.69)
        else:
            raise ValueError(name)
    for frame in (76, 115, 243, 338, 382, 496, 572, 610):
        f.sw(frame / 15, 0.135, 0.018, 290, 3540)
    f.slide(155 / 15, 900, 336, 0.19, 0.032)
    f.slide(302 / 15, 211, 760, 0.38, 0.036)
    f.slide(473 / 15, 358, 795, 0.22, 0.03)
