"""038 게이트 4A. 한 컷당 한 포즈, 접촉은 나중에 사용할 원화 번호만 기록한다."""

import os
import sys
import wave
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
os.environ["YOJEUM_STYLE_LOCK"] = str(HERE / "style-lock.json")

from tools import story_v1, style_profile
from tools.handdrawn_v3 import ink, still_review

STORY = HERE / "story_v2.json"
PLAN = story_v1.read(STORY)
WAV = ROOT / PLAN["voice"]["file"]
REVIEW = HERE / "stills_4a/still_review_v1.json"
FONTS = ROOT / "롱폼/L06_AI사주/언어/ko-KR/손그림/v1"
ink.load_fonts(FONTS)
FPS = 15
N = round(PLAN["seconds"] * FPS)
KEYS = {3: "hook", 6: "evidence", 10: "reaction", 13: "ending"}


class Cut(NamedTuple):
    start: int
    contact: int
    key: int
    cue: int
    angle: str
    title: str
    prepare: str
    action: str
    result: str
    foley: str


CUTS = [
    Cut(
        0,
        8,
        26,
        1,
        "렌즈 너머 한쪽 눈 밀착",
        "마라탕 옆에 챗GPT?",
        "딱지가 명세서에서 마라탕을 찾고 빨간 펜을 든다.",
        "돋보기를 한쪽 눈에 붙이고 아래 구독료 줄로 시선을 옮긴다.",
        "렌즈 안에서 한쪽 눈썹만 치켜올라간다.",
        "돋보기 손잡이 톡",
    ),
    Cut(
        32,
        49,
        55,
        1,
        "펜 끝과 종이 사선 밀착",
        "내 명세서가 왜?",
        "마라탕을 두른 붉은 선 끝에서 빨간 펜을 살짝 뗀다.",
        "딱지가 챗GPT 구독료에도 동그라미를 친다.",
        "두 줄을 잇던 빨간 펜 끝이 두 번째 원에서 멎는다.",
        "빨간 펜 사각",
    ),
    Cut(
        63,
        74,
        81,
        1,
        "명세서 너머 정면",
        "5년 만에 바뀐 건?",
        "딱지가 옆에서 나는 소리에 눈만 돌린다.",
        "소비자물가 바구니 팻말이 달린 바퀴가 명세서 옆에 멎는다.",
        "돋보기를 내리자 두 눈이 동그래진다. 89번에서 말없이 놀란다.",
        "바퀴 달그락",
    ),
    Cut(
        93,
        108,
        119,
        2,
        "바구니 손잡이 옆",
        "바구니를 새로?",
        "딱지가 내민 종이 쪽으로 덥석의 손부터 나간다.",
        "명세서를 받자마자 다른 손으로 물가 바구니 손잡이를 당긴다.",
        "꼬리는 뒤에 남고 바구니 입구만 앞으로 쏠린다.",
        "손잡이 달칵",
    ),
    Cut(
        123,
        137,
        149,
        2,
        "바구니 안쪽에서 위로",
        "뭘 새로 담았지?",
        "덥석이 바구니 안으로 두 손을 뻗는다.",
        "밀키트와 전기차 충전료를 펼치고 챗GPT 구독료 팻말까지 집어 든다.",
        "세 팻말이 부채꼴로 드러나고 뒤늦게 별눈이 된다.",
        "종이 팻말 파르륵",
    ),
    Cut(
        153,
        168,
        176,
        2,
        "바구니 왼쪽, 떨어지는 팻말 오른쪽",
        "들어오고, 빠지고",
        "덥석이 바구니 위로 새 팻말 세 개를 차례로 내려놓는다.",
        "한 손은 새 줄을 누르고 다른 손등은 고사리와 부탄가스를 밀어낸다.",
        "두 팻말이 바구니 밖으로 떨어진다. 감은 눈으로 183번에서 만족감을 드러낸다.",
        "팻말 탁, 모서리 툭",
    ),
    Cut(
        187,
        200,
        211,
        3,
        "바구니 입구 정면",
        "매달 빠져나가는 돈",
        "왜콩은 덥석이 비운 바구니 안을 먼저 흘겨본다.",
        "바구니 양쪽을 받치고 살짝 들어 안쪽을 기울인다.",
        "말린 자동결제 내역 아래에 배달 앱과 월세 고지서가 겹쳐 있다.",
        "바구니 삐걱",
    ),
    Cut(
        217,
        231,
        238,
        3,
        "고지서와 막대 사이로 기운 얼굴",
        "전월세 비중도 쑥",
        "왜콩이 구독료 줄을 젖히니 월세 고지서가 보인다.",
        "한 손으로 월세를 짚고 다른 손으로 전월세 비중 막대를 올린다.",
        "종이 눈금 사이로 막대 끝이 한 뼘 나온다.",
        "종이 눈금 스륵",
    ),
    Cut(
        250,
        268,
        298,
        3,
        "회전판 뒤에서 정면",
        "같은 11월인데?",
        "왜콩이 바구니 뒤에서 고리 달린 숫자판을 꺼낸다.",
        "손끝으로 판을 넘겨 11월 소비자물가 상승률을 내보인다.",
        "고리가 멈추고 개편 전 수치가 먼저 보인다.",
        "고리 철컥",
    ),
    Cut(
        300,
        315,
        332,
        3,
        "판과 표정 정면",
        "한 칸 올랐네!",
        "왜콩의 시선이 개편 전 막대에서 옆 칸으로 간다.",
        "손이 새 판을 받치자 2.7% 옆에 2.8% 막대가 한 칸 더 올라온다.",
        "왜콩이 바구니와 판을 번갈아 보며 뒤늦게 고개를 기울인다.",
        "막대 딸깍",
    ),
    Cut(
        344,
        362,
        377,
        4,
        "첫 장면의 렌즈와 같은 눈높이",
        "바뀐 건 뭘까?",
        "숫자판을 내려놓은 자리에 첫 명세서를 다시 펼친다.",
        "왜콩이 딱지의 돋보기를 빌려 명세서의 붉은 원을 짚는다.",
        "처음과 같은 두 줄 곁에 구독료 팻말을 놓을 틈이 생긴다.",
        "명세서 바스락",
    ),
    Cut(
        393,
        407,
        422,
        4,
        "두 팻말 쪽으로 기운 얼굴과 손",
        "이번 달 구독료는?",
        "왜콩이 동그라미 옆에 작은 받침을 벌린다.",
        "구독료 팻말들을 명세서 옆에 세우고 마지막 팻말에 손을 얹는다.",
        "한쪽 손이 아쉬운 듯 팻말 모서리에 남는다.",
        "접힌 받침 톡",
    ),
    Cut(
        431,
        448,
        454,
        4,
        "명세서 위로 모인 세 친구",
        "이번 달 제일 아까운 구독료는?",
        "왜콩이 명세서를 가운데로 밀자 딱지가 먼저 고개를 숙인다.",
        "왜콩이 재생 팻말을 세우자 덥석도 한 박자 늦게 끄덕인다.",
        "처음 표시한 두 줄과 나란한 구독료 팻말 위로 질문이 남는다.",
        "팻말 받침 톡, 종이 사락",
    ),
]

START = [c.start for c in CUTS] + [N]
CONTACTS = [(c.contact, c.foley) for c in CUTS]
BEATS = [(c.start, c.contact, end - 1, c.angle, " → ".join(c[6:9])) for c, end in zip(CUTS, START[1:])]

# 낭독 큐와 장면 속 질문·품목 표기를 분리한다. 쉼에는 다음 문장을 미리 띄우지 않는다.
CAPTIONS = [
    (0, 14, "*마라탕이랑*"),
    (14, 35, "*챗GPT 구독료가*"),
    (36, 60, "나라 *물가표에* 들어갔습니다."),
    (64, 87, "*5년* 만이에요."),
    (96, 114, "*국가데이터처가*"),
    (115, 140, "*물가 바구니를* 새로 짰어요."),
    (143, 163, "*새로 담긴* 품목도,"),
    (165, 181, "*빠진* 품목도 있죠."),
    (187, 216, "매달 자동으로 빠지는 *구독료와*"),
    (216, 243, "*전월세 비중이* 커졌어요."),
    (250, 270, "*바구니만* 바꿨더니"),
    (271, 290, "*11월* 물가가"),
    (290, 310, "*2.7%에서*"),
    (311, 339, "*2.8%로* 올랐어요."),
    (346, 369, "*물가표가* 바뀐 게 아니라"),
    (370, 393, "*우리 사는 모습이* 바뀐 거예요."),
    (397, 417, "이번 달 제일 *아까운*"),
    (417, 435, "*구독료는* 뭐예요?"),
    (438, 461, "다음 편에서 *또 짚어줄게요.*"),
]
QUESTION = "이번 달 제일 아까운 구독료는?"
ITEMS = ("새로 담김: 밀키트 · 전기차 충전료 · 챗GPT 구독료", "빠짐: 고사리 · 부탄가스")


def caption(i):
    return next((s for a, b, s in CAPTIONS if a <= i < b), "")


def check_timing():
    profile = style_profile.for_story(PLAN, STORY)
    voice = PLAN["voice"]
    assert profile["id"] == voice["preset"] == "character-ink@2"
    assert profile["production"]["motion"]["art_fps"] == FPS and N == 461
    assert (
        still_review.digest(STORY) == "9b1286e7756632c871b2f23a52c76efcaed3498e9e2564b7a87dcbc24967c844"
    )
    assert still_review.digest(WAV) == voice["sha256"] and voice["speed"] == 1
    with wave.open(str(WAV)) as wav:
        assert (wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes()) == (
            1,
            2,
            voice["sample_rate"],
            voice["samples"],
        )
    assert len(CUTS) == 13 and START[0] == 0 and CUTS[0].contact < 2 * FPS
    for c, end in zip(CUTS, START[1:]):
        assert 30 <= end - c.start <= 51 and c.start < c.contact <= c.key < end
    for index, cue in enumerate(PLAN["cues"], 1):
        group = [c for c in CUTS if c.cue == index]
        assert 3 <= len(group) <= 4 and group[0].start == round(cue["at"] * FPS)
    story_v1.bind(PLAN, N, BEATS, story_v1.track(PLAN))
    assert " ".join(s.replace("*", "") for _, _, s in CAPTIONS) == " ".join(
        c["say"] for c in PLAN["cues"]
    )
    last = 0
    for a, b, s in CAPTIONS:
        assert last <= a < b <= N
        ink.caption_blocks(s, max_width=384)
        last = b
    for i, *_ in story_v1.track(PLAN):
        assert not caption(i)
    assert all(caption(c.key) for c in CUTS)


if __name__ == "__main__":
    check_timing()
