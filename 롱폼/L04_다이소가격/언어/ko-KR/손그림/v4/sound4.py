"""L04 v4 음향. v3 편집 음성(Leda)을 시간 변경 없이 쓰고, 자체 합성한 반주와 효과음을 얹는다.

L06 v1 sound6.py의 음색 합성을 바탕으로 막 구성(5막)과 효과음 위치만 이 편에 맞춰 새로 정했다.
"""
from pathlib import Path
import numpy as np, wave, math, json, subprocess, os
F = os.getenv('FFMPEG', 'ffmpeg')
S = 48000
D = json.loads(Path('timing.json').read_text('utf8'))
CUE = D['cue']
ACTS = [0, 13, 33, 47, 56, 69]


def command(*args):
    return subprocess.check_output([F, '-nostdin', '-loglevel', 'error', '-y', *map(str, args)])


def write(path, x):
    with wave.open(path, 'wb') as w:
        w.setparams((2, 2, S, 0, 'NONE', 'NONE'))
        w.writeframes((np.clip(x, -.998, .998) * 32767).astype('<i2').tobytes())


def word(n, s):
    a, b, c = CUE[n]
    flat = c.replace(' ', '')
    i = flat.find(s.replace(' ', ''))
    return a + (b - a) * max(0, i) / max(1, len(flat))


def voice():
    # 시각은 그대로 두고 저역 잡음 정리와 가벼운 잡음 감소만 한다.
    v = np.frombuffer(command('-i', '../../내레이션/L04_ko-KR_편집음성_v3.wav', '-af',
                              'highpass=f=70,afftdn=nr=8:nf=-50,acompressor=threshold=0.14:ratio=2:attack=8:release=110:makeup=1.15',
                              '-ar', S, '-ac', 1, '-f', 'f32le', '-'), '<f4').copy()
    v *= .122 / (np.mean(v[np.abs(v) > .01] ** 2) ** .5) * .62
    total = D['frames'] * S // 12
    return np.pad(v, [0, max(0, total - len(v))])[:total]


def music(v):
    n = len(v); m = np.zeros((n, 2), 'f'); fx = np.zeros_like(m); rng = np.random.default_rng(4104)

    def tone(a, d, h, level, pan=0, style='key', end=None, target=m):
        k = round(a * S); l = min(n - k, round(S * d))
        if k < 0 or l < 10: return
        t = np.arange(l) / S; r = t / d
        p = 2 * np.pi * (h * t + .5 * ((end or h) - h) * t * r)
        env = (1 - np.exp(-330 * t)) * np.exp(-r * 4.7) * np.minimum(1, (1 - r) * 64)
        z = np.sin(p) + .23 * np.sin(p * 2.005) * np.exp(-t * 7) + .12 * np.sin(3.01 * p) * np.exp(-t * 5)
        if style == 'felt': z = np.sin(p) + .48 * np.sin(p * 1.003) + .3 * np.sin(p * 2) * np.exp(-t * 5); env *= (1 - np.exp(-115 * t))
        if style == 'tock': z = np.sin(p) + .6 * np.sin(p * 1.47) + .24 * np.sin(p * 3.51)
        if style == 'pluck': z = np.sin(p) + .5 * np.sin(2 * p) * np.exp(-t * 18) + .2 * np.sin(3 * p) * np.exp(-t * 25); env = (1 - np.exp(-600 * t)) * np.exp(-t * 9)
        if style == 'air':
            noise = rng.normal(0, 1, l)
            z = np.convolve(noise, np.ones(int(h)) / np.sqrt(h), 'same'); env = np.sin(np.pi * r) ** 2
        if style == 'bell': z += .3 * np.sin(p * 2.71) + .08 * np.sin(p * 5.38)
        target[k:k + l] += ((z * env * level)[:, None]) * np.array([1 - pan, 1 + pan])

    hz = lambda key: 440 * 2 ** ((key - 69) / 12)
    T = lambda i: CUE[i][0] if i < 69 else CUE[-1][1] + 1.2

    def quiet(a, b, db):
        x, y = max(0, int(a * S)), int(b * S); up = int(S * .3)
        m[x:y] *= db
        m[max(0, x - up):x] *= np.linspace(1, db, x - max(0, x - up))[:, None]
        m[y:y + up] *= np.linspace(db, 1, len(m[y:y + up]))[:, None]

    # 막별 반주: 가벼운 발현악기와 우드블록. 계산 막은 마림바처럼 박자를 세운다.
    for j in range(5):
        a = T(ACTS[j]) if j else 0.05; z = T(ACTS[j + 1]) - .45
        root = [62, 57, 60, 55, 62][j]
        pattern = [[0, 5, 7, 5], [9, 5, 7, 4], [0, 4, 5, 7, 0, 9, 5, 7], [9, 7, 5, 4], [0, 5, 9, 7, 5, 0, 7, 0]][j]
        beat = 60 / [118, 108, 122, 98, 94][j]
        for i in range(math.floor((z - a) / beat)):
            u = a + i * beat; bar = i // 4; step = i % 4
            if z - u < .3: break
            off = pattern[bar % len(pattern)]; h = root + off; third = 3 if off in [2, 4, 9] else 4
            if step in (0, 2):
                tone(u, .8, hz(h - 24 + (7 if step == 2 else 0)), .048, style='felt')
            if step % 2: tone(u, .12, 540, .019, .14, 'tock', 390)
            if j == 2:
                for pos, note in enumerate([0, third, 7, 12]):
                    if pos == step: tone(u, .5, hz(h + note), .030, .2 * (pos - 1.5), 'pluck')
            else:
                if (bar % 4 < 3 and step != 3) or step == 1:
                    for pos, note in enumerate([0, third, 7]):
                        tone(u + beat * .5 + pos * .016, .36, hz(h - 12 + note), .013, .11 * (pos - 1), 'pluck')
                if (bar + j) % 4 < 2 and step in [0, 3]:
                    shift = [0, 7, third, 12, 14, 7, 0, third][(i + j * 3) % 8]
                    tone(u, .5, hz(h + shift), .021, (-1) ** step * .27, 'bell' if j in (0, 4) else 'key')
    # 반전 직전에는 반주를 비운다.
    for a, b, db in [(word(1, '1,100원') - .25, word(1, '1,100원') + .55, .1), (T(20), T(21) + .2, .25),
                     (T(42) + 2.0, T(43), .15), (T(53) + 1.0, T(53) + 2.2, .05), (T(64), T(65) + .4, .35)]:
        quiet(a, b, db)
    for j in range(1, 5): quiet(T(ACTS[j]) - .45, T(ACTS[j]) - .03, .06)
    # 마지막 문장 뒤 짧은 종지
    end = CUE[-1][1] + .1
    for i, x in enumerate([62, 66, 69, 74]): tone(end + i * .11, 1.5, hz(x), .03, (-1) ** i * .2, 'bell')
    m[int((end + 2.2) * S):] *= 0

    def sound(a, what):
        def play(dt, d, h, q, style='key', end=None, p=0): tone(a + dt, d, h, q, p, style, end, fx)
        if what in ('ding', 'cash', 'spark', 'scan'):
            notes = {'ding': [81], 'cash': [83, 88, 92], 'spark': [72, 76, 79, 84], 'scan': [88]}[what]
            for i, x in enumerate(notes): play(i * .09, .5, hz(x), .045 if what != 'cash' else .055, 'bell', p=.17 * (-1) ** i)
        if what == 'thud': play(0, .34, 189, .075, 'tock', 68); play(.025, .14, 26, .018, 'air')
        if what == 'tick': play(0, .11, 860, .045, 'tock', 553)
        if what == 'bloop': play(0, .18, 320, .068, 'key', 824)
        if what == 'drop': play(0, .42, 494, .066, 'key', 118)
        if what == 'swipe': play(0, .33, 26, .02, 'air')
        if what == 'rise': play(0, .55, 300, .045, 'key', 1100); play(0, .45, 19, .014, 'air')
        if what == 'keys':
            for i in range(5): play(i * .084, .045, 760 + i * 21, .025, 'tock', 590, p=-.12)
        if what == 'clink': play(0, .6, 2350, .03, 'bell'); play(.01, .5, 3130, .02, 'bell')
        if what == 'rumble': play(0, 1.6, 40, .05, 'air'); play(0, 1.6, 55, .03, 'felt', 52)
        if what == 'pour': play(0, 1.5, 9, .03, 'air')
        if what == 'crack': play(0, .2, 1800, .035, 'tock', 900); play(.07, .15, 1500, .03, 'tock', 700)

    W = word
    plan = [
        (.85, 'swipe'), (1.05, 'clink'), (1.2, 'spark'),
        (T(1) + .1, 'bloop'), (W(1, '1,100원'), 'thud'), (W(1, '1,100원') + .1, 'drop'),
        (T(2) + .1, 'swipe'), (W(2, '1,100원'), 'thud'),
        (W(4, '500원'), 'tick'), (W(4, '1,000원'), 'tick'), (W(4, '1,500원'), 'tick'),
        (W(5, '2,000원'), 'tick'), (W(5, '3,000원'), 'tick'), (W(5, '5,000원'), 'tick'), (W(5, '5,000원') + .25, 'bloop'),
        (T(6) + 1.4, 'cash'), (T(7) + .3, 'keys'), (W(8, '100원'), 'bloop'), (T(8) + .2, 'rise'),
        (T(9) + 1.0, 'drop'), (T(9) + 1.25, 'thud'), (T(10) + .05, 'rise'), (T(10) + .3, 'bloop'),
        (T(12) + .1, 'bloop'), (T(13) + .05, 'bloop'), (T(14) + .2, 'drop'), (T(14) + .9, 'crack'),
        (T(15) + .2, 'swipe'), (T(16) + .1, 'swipe'), (T(18) + .05, 'bloop'), (T(18) + .9, 'thud'),
        (T(19) + .05, 'spark'), (T(20) + .45, 'thud'), (T(21) + .1, 'tick'), (T(21) + 1.35, 'tick'), (T(21) + 1.6, 'ding'),
        (T(22), 'rumble'), (T(23) + .1, 'bloop'), (T(23) + 1.2, 'keys'), (T(24) + .05, 'thud'),
        (T(25) + .2, 'drop'), (T(26) + .1, 'rumble'), (T(27) + .1, 'swipe'), (T(27) + 2.0, 'bloop'),
        (T(28) + .1, 'spark'), (T(29) + .1, 'swipe'), (T(30) + .3, 'bloop'),
        (T(31) + .1, 'bloop'), (T(32) + .3, 'keys'), (T(32) + 1.4, 'keys'),
        (T(33) + .1, 'bloop'), (T(33) + .8, 'thud'), (T(34) + .7, 'thud'), (T(35) + .05, 'bloop'), (W(36, '600원'), 'tick'),
        (T(37) + .1, 'bloop'), (T(38) + .05, 'thud'), (T(40) + .05, 'bloop'), (T(41) + .05, 'spark'),
        (T(42) + .05, 'cash'), (T(43) + .05, 'bloop'), (W(44, '실어'), 'bloop'), (W(44, '진열'), 'bloop'),
        (T(45) + .1, 'swipe'), (T(46) + .05, 'thud'), (T(47) + .05, 'spark'), (T(48) + .2, 'bloop'),
        (T(49) + .1, 'keys'), (T(50) + 1.5, 'cash'), (T(51) + .3, 'swipe'), (T(52) + .05, 'bloop'),
        (T(53) + 1.0, 'thud'), (T(53) + 1.4, 'drop'), (T(54) + .05, 'bloop'), (T(55) + .2, 'drop'),
        (T(56) + .05, 'scan'), (T(56) + 1.35, 'scan'), (T(57) + .5, 'thud'),
        (T(58) + .05, 'bloop'), (T(59) + .05, 'bloop'), (T(61) + .05, 'swipe'), (T(61) + .5, 'bloop'),
        (T(62) + .1, 'swipe'), (T(62) + 1.0, 'rise'), (T(63) + .2, 'pour'), (T(63) + 1.7, 'clink'),
        (T(64) + .1, 'swipe'), (T(65) + .05, 'spark'), (T(66) + .3, 'clink'), (T(68) + 1.2, 'ding'),
    ]
    for a, w in plan: sound(a, w)
    for j in range(5): sound(T(60) + .05 + j * .3, 'bloop')
    for j in range(12): sound(T(39) + .1 + j * .18, 'tick')
    for j in range(8): sound(T(26) + .2 + j * .32, 'tick')
    for j in range(10): sound(T(67) + .1 + j * .25, 'tick')
    # 목소리가 있을 때 반주를 낮춘다.
    amp = np.sqrt((np.pad(v, [0, (-len(v)) % 2000]).reshape(-1, 2000) ** 2).mean(axis=1))
    duck = 1 - .30 * np.clip(np.convolve(amp, np.ones(5) / 5, 'same') / .06, 0, 1)
    mm = np.pad(m, [(0, (-len(m)) % 2000), (0, 0)])
    mm.reshape(-1, 2000, 2)[:] *= duck[:, None, None]
    m = mm[:n]
    return .91 * np.tanh((v[:, None] + m + fx) / .91)


if __name__ == '__main__':
    v = voice()
    x = music(v); write('raw4.wav', x)
    af = 'loudnorm=I=-14.5:TP=-1.5:LRA=9:print_format=json'
    log = subprocess.run([F, '-i', 'raw4.wav', '-af', af, '-f', 'null', '-'], capture_output=True, check=True).stderr.decode('utf8', 'replace')
    info = json.loads(log[log.rindex('{'):log.rindex('}') + 1])
    af += ':linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}'.format(**info)
    command('-i', 'raw4.wav', '-af', af, '-ar', S, 'mix4.wav')
    print('ok', len(v) / S)
