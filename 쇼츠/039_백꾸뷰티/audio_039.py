"""Kore 원음 보존, 2:1 음성 압축과 039 고유의 반주·효과음."""

from math import ceil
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
    # 112.5 BPM. 가방에 달린 고리들이 짤랑거리는 밝은 반주.
    step = 8 / 15
    chords = [(55, 62, 67, 71, 74), (52, 59, 64, 67, 71), (48, 55, 60, 64, 67), (50, 57, 62, 66, 69)]
    for bar in range(ceil(N / 15 / (4 * step))):
        t = bar * 4 * step
        bass, fifth, low, mid, high = chords[bar % 4]
        m.pluck(t, bass, 0.71, 0.112, -0.08, 1)
        m.pluck(t + step * 2.5, fifth, 0.43, 0.074, 0.05, 1)
        for j in (1, 3):
            m.brush(t + j * step, 0.016 if bar < 5 else 0.011)
        if bar in (2, 5, 8, 10):
            continue
        if bar < 5:
            notes = [(0, low), (0.5, mid), (1.5, high), (3, mid)]
        elif bar < 11:
            notes = [(0.5, mid), (2, low), (3.5, low - 5)]
        else:
            notes = [(0, low), (1, high), (1.5, mid), (2.5, high)]
            m.bell(t + 1.5 * step, high + 12, 0.49, 0.043, 0.3)
        for j, (offset, note) in enumerate(notes):
            m.pluck(t + offset * step, note, 0.39, 0.066, (-1) ** j * 0.22, bar % 3)
    for j, n in enumerate((67, 71, 74, 79, 86)):
        m.pluck(N / 15 - 1.18 + j * 0.045, n, 0.58, 0.072, 0.08, 1)


def prepare_score(voice):
    # 미리 만든 반주의 RMS를 해설과 대조해 보정한 뒤, 공통 믹서에서 발화에만 덕킹한다.
    music = np.zeros((len(voice), 2))
    motif(sound.instruments(music, 350))
    # 만족 반응(202번 그림)이 들리도록 그 직전 0.3초 반주를 비운다.
    react_at = 202 / 15
    start, stop = round((react_at - 0.08) * 48000), round((react_at + 0.22) * 48000)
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
        if name == "가방":
            f.thud(t, 0.13)
            f.sw(t + 0.012, 0.15, 0.022, 560, 4200)
            f.tick(t, 520, 0.085, 0.14)
        elif name == "립밤":
            f.lidpop(t, 0.92)
            f.tick(t + 0.05, 1180, 0.06, 0.12, 0.12)
        elif name == "키링":
            f.clink(t, 0.84)
            f.tick(t + 0.03, 1320, 0.07, 0.12, 0.2)
        elif name == "팬":
            f.sw(t, 0.3, 0.028, 480, 5200)
            for i in range(6):
                f.tick(t + 0.028 * i, 760 + 95 * i, 0.05, 0.1, -0.2 + 0.08 * i)
        elif name == "선크림":
            f.tick(t, 640, 0.095, 0.16)
            f.bell(t + 0.04, 76, 0.36, 0.072, 0.16)
            f.sw(t + 0.02, 0.2, 0.02, 700, 4200)
        elif name == "화살표":
            f.tick(t, 880, 0.09, 0.14, 0.1)
            f.sw(t + 0.03, 0.26, 0.022, 900, 3600)
        elif name == "하트":
            f.ping(t, 0.9)
            f.bell(t + 0.05, 84, 0.4, 0.06, -0.2)
        elif name == "스티커":
            f.crisp(t, 0.05, 0.12)
            f.tick(t + 0.02, 980, 0.06, 0.1, 0.15)
        elif name == "보석":
            f.clink(t, 0.8)
            f.bell(t + 0.03, 86, 0.44, 0.068, 0.2)
        elif name == "달기":
            f.clink(t, 0.8)
            f.tick(t, 500, 0.1, 0.15)
            f.sw(t + 0.02, 0.14, 0.02, 600, 3800)
        elif name == "도장":
            f.thud(t, 0.184)
            f.brush(t, 0.053)
            f.ping(t + 0.077, 0.69)
        else:
            raise ValueError(name)
    for frame in (73, 111, 160, 205, 244, 285, 332, 359, 392):
        f.sw(frame / 15, 0.13, 0.017, 280, 3300)
