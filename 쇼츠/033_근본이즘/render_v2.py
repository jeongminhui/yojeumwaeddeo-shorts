"""033 근본이즘 · v2 손그림 쇼츠. 026 공통 엔진(tools/handdrawn_v3)을 그대로 쓴다.

v1(render_v1.py)은 손대지 않고 보존한다. 이 파일은 4.3~7초 '우지 혼합유에 튀긴 면' 장면
(SCENES[1])의 손 포즈만 바꿔 끼운다. 다른 장면·자막·음성·음악·효과음은 v1과 같다.

v1의 손은 면이 기름에 닿은 직후(5.07초) 1.2초 만에 200(화면 400px)만큼 솟아 화면 밖으로
빠져나가, 면과 손이 끊긴 채 손만 붕 떠 올라갔다. v2는 손이 면의 오른쪽 가장자리를 계속
쥔 채 면과 함께 눌리고, 면이 기름에서 천천히 뒤집히는 만큼 손목만 따라간다.
"""
from pathlib import Path
import argparse
import sys
from math import sin, cos, pi

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools/handdrawn_v3"))

import ink as k
from ink import at, oval, shape, ln, dot, txt, ease, bump
import render_v1 as v1

OIL = v1.OIL
ROSE = v1.ROSE
d1 = v1.d1
grow = v1.grow
arm = v1.arm
dust = v1.dust

# 손이 쥐는 자리: 면 그림의 오른쪽 가장자리(면 좌표 238×120 안쪽)
GRIP_X, GRIP_Y = 112, 4


def grip(cx, cy, rot, lx=GRIP_X, ly=GRIP_Y):
    """면 그림 안의 한 점을, 면이 회전한 뒤의 화면 좌표로 옮긴다. 손은 이 점에 붙어 있다."""
    a = rot * pi / 180
    return cx + lx * cos(a) - ly * sin(a), cy + lx * sin(a) + ly * cos(a)


def pot(t):
    """우지 혼합유에 면을 튀기는 공정. 손이 면을 기름에 넣고, 놓지 않은 채 함께 움직인다."""
    k.bg("#2f4a46")
    for i in range(6):
        ln(18 + i * 96, 118, 18 + i * 96, 196, w=3, col="#3d5c57")
    oval(268, 596, 204, 136, "#4a827b", 5)
    oval(268, 596, 180, 116, "#2b5c57", 4)
    oval(262, 592, 160, 98, OIL, 4)
    for i in range(11):
        u = (t * .85 + i * .17) % 1
        dot(140 + i * 25 + 14 * sin(i * 2.1 + t * 3), 660 - u * 150, 4 + 6 * (1 - u), "#ffe9a8")

    dip = grow(t, 0, .93)
    settle = bump(min(1, max(0, (t - .93) / 1.4)))
    # 기름에 닿은 뒤 면이 잠깐 가라앉았다가 떠오르는 만큼 손도 함께 오르내린다.
    ny = 160 + 330 * dip + 12 * settle + 10 * d1(t, 2.1)
    # 닿은 뒤 면이 기름 속에서 천천히 뒤집힌다. 손목은 이 회전만 따라간다.
    flip = ease(min(1, max(0, (t - 2.0) / 3.4)))
    rot = -8 + 10 * d1(t, 2.1) - 9 * flip
    cx = 266 + 8 * sin(t * 2)
    with at(cx, ny, 1, rot):
        shape([-118, 24, -92, -44, -10, -62, 92, -38, 120, 22, 92, 58, -88, 58], "#f6dfa4", 4, k=0.5)
        for i in range(4):
            ln(-92 + i * 55, -12, -84 + i * 55, 38, w=4, col="#d8b273")
        for i in range(4):
            ln(-88 + i * 57, 6, -72 + i * 57, 50, w=4, col="#e6c88f")
    if dip > .55:
        for i in range(6):
            a = -0.7 + i * .28
            ln(266 + 118 * sin(a), 552, 266 + 150 * sin(a), 500 - 40 * dip, w=3.6, col="#ffdd8a")
        dust(t, 150, 560, 3, "#ffeebb")
    # 손은 면의 오른쪽 가장자리에서 떨어지지 않는다. 손목 각도는 면의 회전을 조금만 따라간다.
    hx, hy = grip(cx, ny, rot)
    arm(hx, hy, 148 + .7 * (rot + 8), 1, ROSE, (600, 78), 30)
    txt("우지 혼합유에 튀긴 면", 270, 848, 27, "#d8f0e6", 0, 1, 0)


SCENES = list(v1.SCENES)
SCENES[1] = pot
CAPS = v1.CAPS


def scene(t):
    j = next((i for i in range(len(SCENES) - 1) if t < v1.STARTS[i + 1] / 15), len(SCENES) - 1)
    SCENES[j](t - v1.STARTS[j] / 15)


def main():
    p = argparse.ArgumentParser()
    for name in ("wav", "fonts", "out", "story"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    n = 630
    voice = v1.narration(a.wav, n, [])
    k.load_fonts(a.fonts)
    v1.render(a.out, a.fonts, n, scene, CAPS, voice, v1.music, v1.foley, None, v1.CONTACTS,
              beats=v1.BEATS, sample=False, story=a.story)
    k.frame(0, v1.cover, "").save(a.out / "cover.png")


if __name__ == "__main__":
    main()
