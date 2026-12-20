"""038 · 승인 Kore PCM과 장바구니의 리듬, 종이·금속·바퀴의 접촉음."""

import numpy as np
from scipy.ndimage import uniform_filter1d
from timeline import WAV, N, PLAN, FPS, CUTS, CONTACTS, story_v1

from tools.handdrawn_v3 import sound


def voice_pcm():
    # 035·039와 같은 -17 dBFS 기준 2:1 압축. 추가 쉼·피치·배속 변경 없음.
    samples = sound.narration(WAV, N, [])
    rms = np.sqrt(np.maximum(1e-12, uniform_filter1d(samples**2, 1440)))
    excess_db = np.maximum(0, 20 * np.log10(rms) + 17)
    gain_db = uniform_filter1d(-0.5 * excess_db, 720)
    return samples * sound.linear(gain_db)


VOICE_FADER_DB = -2.0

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


def motif(m):
    # 120 BPM. 두 번 짚고 한 음 쉬는 펜촉 리듬을 11월 판에서 뒤집는다.
    chords = [(50, 57, 66, 69, 76), (47, 54, 62, 69, 73), (43, 50, 62, 71, 74), (45, 52, 64, 69, 71)]
    for bar, chord in enumerate((0, 1, 2, 3, 0, 2, 1, 2, 0, 3, 0, 2, 1, 3, 0)):
        t = 2 * bar
        root, fifth, a, b, c = chords[chord]
        m.pluck(t, root, 0.75, 0.115, -0.08, 1)
        m.pluck(t + 1.13, fifth, 0.51, 0.081, 0.08, 1)
        if bar < 4:
            phrase = ((0.24, a), (0.49, b), (1.25, c), (1.61, b))
        elif bar < 10:
            phrase = ((0.36, b), (0.73, a), (1.49, c)) if bar % 2 else ((0.24, a), (0.88, b))
        else:
            phrase = ((0.12, c), (0.49, b), (0.74, a), (1.37, b))
            m.bell(t + 0.21, c + 12, 0.61, 0.042, 0.24)
        for j, (dt, note) in enumerate(phrase):
            m.pluck(t + dt, note, 0.38 if j % 2 else 0.52, 0.066, (-1) ** j * 0.23, 2 if bar >= 4 else 0)
        m.brush(t + 0.5, 0.017)
        if bar not in (2, 5, 9, 14):
            m.brush(t + 1.5, 0.013)
            m.tick(t + 1.73, 886, 0.026, 0.13, -0.32)
    # 질문 위 윙크. 짧은 펜촉 리듬을 길게 풀며 D6/9로 닫는다.
    for j, note in enumerate((50, 57, 66, 71, 76, 81)):
        m.pluck(29.91 + j * 0.045, note, 0.76, 0.061, (j - 2.5) * 0.09, 1)


def prepare_score(voice):
    sr = sound.sr
    music = np.zeros((len(voice), 2))
    motif(sound.instruments(music, 380))
    turn = CUTS[9].start / FPS
    gaps = [(turn - 0.2, turn)] + [(i / FPS - 0.08, i / FPS + 0.22) for i, *_ in story_v1.track(PLAN)]
    ramp = np.linspace(0, 1, round(0.015 * sr))[:, None]
    for start, end in gaps:
        a, b = round(start * sr), round(end * sr)
        music[a - len(ramp) : a] *= 1 - ramp
        music[a:b] = 0
        music[b : b + len(ramp)] *= ramp
    # 공통 믹서의 score_db와 패너 끝의 +3 dB를 감안한 덕킹 전 레벨.
    relative = sound.linear(SETTINGS["bgm_relative_db"] - sound.settings["score_db"])
    gain = sound.linear(VOICE_FADER_DB) * np.sqrt(np.mean(voice**2) / np.mean(music**2) / 2) * relative
    sound.settings["voice_duck_db"] = SETTINGS["voice_duck_db"]
    # 스테레오 공통 게인 +4.6 dB와 AAC 오버슈트를 위한 공통 믹서 피크 여유.
    sound.settings["ceiling_dbfs"] = -6.6

    def score(m):
        m.add(0, music[:, 0], gain, -1)
        m.add(0, music[:, 1], gain, 1)

    return score


def foley(f):
    for frame, material in CONTACTS:
        t = frame / FPS
        match material:
            case "종이 스륵, 렌즈 손잡이 톡":
                f.sw(t - 0.18, 0.29, 0.029, 650, 6500, -0.24)
                f.tick(t, 633, 0.088, 0.16, 0.24)
                f.tick(t + 0.008, 1442, 0.035, 0.14, 0.24)
            case "펜촉 사각, 잉크 톡":
                for j in range(5):
                    f.sw(t - 0.55 + 0.107 * j, 0.136, 0.017, 1750, 8100, 0.12 * j - 0.25)
                f.slide(t, 1210, 390, 0.118, 0.107, 0.28)
                f.tick(t, 901, 0.064, 0.12)
            case "바퀴 끼익, 손잡이 달각":
                f.squeak(t - 0.10, 503, 0.053, 0.209)
                f.clink(t + 0.036, 0.79)
                f.tick(t + 0.12, 416, 0.083, 0.15, -0.29)
            case "손잡이 철컥, 발바닥 찍":
                f.tick(t, 397, 0.092, 0.12, 0.22)
                f.clink(t + 0.027, 0.92)
                f.brush(t + 0.14, 0.039)
                f.slide(t + 0.144, 244, 82, 0.128, 0.11, 0.33)
            case "팻말 파르륵":
                for j in range(3):
                    f.sw(t - 0.04 + j * 0.071, 0.11, 0.033, 840, 4200, (j - 1) * 0.36)
                    f.tick(t + j * 0.071, 620 + 131 * j, 0.051, 0.086)
            case "받침 탁, 모서리 툭":
                f.tick(t, 608, 0.115, 0.123, -0.18)
                f.crisp(t, 0.026, 0.058)
                f.tick(t + 0.142, 366, 0.078, 0.18, 0.32)
                f.sw(t + 0.14, 0.27, 0.016, 580, 2900, 0.3)
            case "바구니 삐걱, 종이 사르륵":
                f.squeak(t - 0.032, 294, 0.043, 0.18)
                f.tick(t, 302, 0.06, 0.16)
                f.sw(t + 0.06, 0.45, 0.024, 880, 5500)
                f.crisp(t + 0.13, 0.021, 0.32)
            case "종이 막대 슥":
                f.sw(t - 0.058, 0.255, 0.035, 440, 4620, -0.24)
                f.slide(t, 311, 731, 0.312, 0.066, -0.25, 1.5)
            case "달력 팔락":
                f.sw(t - 0.107, 0.144, 0.023, 760, 3800, -0.31)
                f.crisp(t, 0.041, 0.086)
                f.sw(t + 0.021, 0.164, 0.027, 1020, 6920, -0.26)
            case "막대 딸깍, 짧은 땡":
                f.tick(t, 753, 0.095, 0.121, 0.15)
                f.tick(t + 0.026, 502, 0.062, 0.11)
                f.bell(t + 0.075, 86, 0.465, 0.075, 0.24)
            case "종이 바스락, 렌즈 톡":
                f.crisp(t - 0.156, 0.026, 0.216)
                f.tick(t, 495, 0.092, 0.16, 0.17)
                f.tick(t + 0.005, 1221, 0.044, 0.19, 0.1)
            case "접힌 받침 톡":
                f.sw(t - 0.097, 0.122, 0.021, 680, 4230, 0.29)
                f.tick(t, 835, 0.098, 0.136, 0.31)
                f.slide(t + 0.004, 428, 233, 0.096, 0.071)
            case "종이 사락, 식탁 토독":
                f.sw(t - 0.21, 0.29, 0.021, 840, 6100)
                for dt, note, pan in ((0, 478, -0.2), (0.105, 589, 0.22)):
                    f.tick(t + dt, note, 0.074, 0.126, pan, 0.18)
            case _:
                raise ValueError(material)
    for j in (2, 4, 6, 8, 10):
        f.sw(CUTS[j].start / FPS, 0.147, 0.015, 300, 3100, 0.2 if j == 4 else -0.2)
