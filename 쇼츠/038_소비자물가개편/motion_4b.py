"""038. 좌표는 승인 포즈 기준의 편차. 각 곡선은 대표 원화에서 정확히 0으로 돌아온다."""

from bisect import bisect_right
from math import sin

from drawing import Pose, glints
from timeline import CUTS, START, ink


class Motion:
    def __init__(self, i):
        self.i = i
        self.j = bisect_right(START, i) - 1
        cut = CUTS[self.j]
        self.a, self.b, self.k, self.end = cut.start, cut.contact, cut.key, START[self.j + 1] - 1

    def ease(self, a, b):
        return ink.ease((self.i - a) / (b - a))

    def pulse(self, a, b):
        return ink.bump((self.i - a) / (b - a)) if a < self.i < b else 0

    def value(self, start, hit, finish=0):
        if self.i == self.k:
            return 0
        if self.i < self.b:
            return ink.blend(start, hit, self.ease(self.a, self.b))
        if self.i < self.k:
            return hit * (1 - self.ease(self.b, self.k))
        return finish * self.ease(self.k, self.end)

    def pose(self, base, start, hit, finish=(0, 0, 0)):
        """키 앞뒤 입체 동작. 변위 x, y, 회전, 선택적인 원근 배율 차이."""
        if self.i == self.k:
            return base
        x, y, a, s = [self.value(*values) for values in zip(*[(*v, 0)[:4] for v in (start, hit, finish)])]
        return Pose(base.x + x, base.y + y, base.s * (1 + s), base.a + a)

    def accents(self, *points, hearts=(), ticks=(), surprise=None, stars=()):
        if self.i == self.k:
            return glints(*points, hearts=hearts, ticks=ticks, surprise=surprise, stars=stars)
        # 접촉 뒤 지연된 반짝임. 펜촉·바퀴·판의 타격선은 닿기 전에는 보이지 않는다.
        t = self.i - self.k
        reveal = self.ease(self.b - 3, self.b + 3)

        def spark(j):
            return (0.14 + 0.86 * reveal) * (1 + 0.32 * sin(0.47 * t) * (-1) ** j)

        points = [(x, y, s * spark(j)) for j, (x, y, s) in enumerate(points)]
        hearts = [
            (x, y - 6 * sin(0.32 * t), s * spark(j) * reveal, a + 6 * sin(0.33 * t))
            for j, (x, y, s, a) in enumerate(hearts)
        ]
        ticks = [(x, y, a, s * reveal * (1 + 0.21 * sin(0.56 * t))) for x, y, a, s in ticks]
        if surprise:
            x, y, s, a = surprise
            surprise = x, y - 6 * self.pulse(86, 92), s * reveal * (1 + 0.26 * self.pulse(86, 92)), a
        if self.j == 5 and self.i > 178:
            stars = ((213, 274, 1.03 * self.pulse(178, 187)), (438, 237, 0.8 * self.pulse(179, 188)))
        glints(*points, hearts=hearts, ticks=ticks, surprise=surprise, stars=stars)
