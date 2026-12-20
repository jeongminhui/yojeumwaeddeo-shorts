"""두 손으로 한입 먹는 장면용. 음식의 모양과 찌꺼기는 편별로 그린다."""

from math import sin

import ink as k


def bite(i, start, hit, end, food, trace=None):
    """Draw a seated bite in 540×960 space. hit is the first closed-mouth drawing.

    food(fold, eaten) draws a roughly 240×155 prop around its grip midpoint.
    trace(puff) draws the consequence on the cheek in local face coordinates.
    Pass the same hit to foley. No background, text, or baked-in food.
    """
    if not start <= i < end or not start < hit < end:
        raise ValueError("한입 구간과 접촉 원화 번호를 확인하세요.")
    # Re-time the 026 face action around contact. The follow-through has its own clock.
    u = (i - start) / (hit - start)
    v = k.sat((i - hit) / (end - hit))
    fold = k.ease(u / .53)
    lift = k.ease((u - .6) / .38)
    eaten = k.ease((u - .82) / .18)
    opened = k.ease((u - .39) / .38) * (1 - k.ease((u - .9) / .1))
    puff = k.spring((u - .94) / .21)
    chew = sin(v * 9.3) * k.bump(v)
    eyes = ("squeeze" if u >= .64 and i <= hit + 1 else
            "blink" if .30 < u < .40 else "look")

    # Only the actor leans closer. The table, camera and lettering stay put.
    with k.at(264, 459, 1 + .07 * fold + .12 * opened + .12 * puff):
        k.torso(0, -21, .98)
        with k.at(0, -51 - 18 * opened + 7 * chew, 1, 4 * (1-puff)):
            k.closeup(i/15, puff=puff, chew=chew, open_=opened, eyes=eyes,
                      look=(0, 6*(1-lift)))
            if trace is not None and i >= hit:
                trace(puff)
        # Forearms behind the prop, hands in front, all sharing the grip position.
        drop = k.ease(v * 2.7)
        y = 177 - 166 * lift + 197 * drop
        grip = 126 - 25 * fold - 53 * eaten + 72 * drop
        for side in (-1, 1):
            with k.at(0, 0, side, 0, 1):
                # When the hands rest, the elbow stays behind the cuff.
                elbow = 203 + 22 * lift - 70 * drop
                k.shape([83, elbow, 141, elbow+5, grip+29, y+20, grip+16, y-13,
                         grip-19, y-18, grip-26, y+19], k.W, 4.1)
                with k.at(111, elbow, 1, 12 * side - 25 * drop):
                    k.shape([-34,-14, 23,-19, 36,10, 29,28, -28,25], "#ff7054", 4)
                    k.ln(-26,6,0,4,28,3,col="#fff4dd",w=7)
        if i < hit:
            with k.at(0, y, (.97 + .05 * lift) * (1 - .84 * eaten), -6 + 5 * fold):
                food(fold, eaten)
        for side in (-1, 1):
            with k.at(side * grip, y+6, .9, side*(23 - 13*drop)):
                k.oval(0, 0, 32, 42, k.W, 4.5)
                k.ln(-8, -35, -10, -28, w=2.5)
