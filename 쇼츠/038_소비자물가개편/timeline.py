"""038의 원화·자막·음향 공용 시계. 끝 번호는 포함하지 않는다."""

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

FILM = "038_consumer_price_basket_ko-KR_v2.mp4"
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
        "책상 위 1인칭 탑뷰",
        "마라탕 옆에 챗GPT?",
        "딱지가 왼손으로 비스듬한 명세서 귀퉁이를 누른다.",
        "마라탕 그릇 옆에서 오른손으로 돋보기를 훑는다.",
        "렌즈에 마라탕이 커지고 아래로 챗GPT 구독료가 보인다.",
        "종이 스륵, 렌즈 손잡이 톡",
    ),
    Cut(
        32,
        49,
        55,
        1,
        "명세서 사선 극근접 부감",
        "내 명세서가 왜?",
        "마라탕에 원을 친 딱지가 눈썹 하나를 올린다.",
        "내려둔 돋보기 옆으로 펜을 돌려 챗GPT 구독료를 감싼다.",
        "두 번째 원의 오른쪽에서 펜촉이 멈추고 잉크가 튄다.",
        "펜촉 사각, 잉크 톡",
    ),
    Cut(
        63,
        74,
        81,
        1,
        "마루 높이에서 올려다본 카트 와이드",
        "5년 만에 바뀐 건?",
        "딱지가 책상 끝에서 원 두 개가 보이는 명세서를 내민다.",
        "노란 카트가 급정거하며 앞바퀴가 들리고 돋보기가 손에서 미끄러진다.",
        "딱지가 소비자물가 바구니를 보고 눈과 입을 크게 연다. 89번에 말없이 놀란다.",
        "바퀴 끼익, 손잡이 달각",
    ),
    Cut(
        93,
        108,
        119,
        2,
        "마트 외관 정면 와이드, 낮은 시점",
        "바구니를 새로?",
        "덥석이 줄무늬 천막 아래에서 한 발을 내딛는다.",
        "두 손으로 손잡이를 낚아채 뒤로 한껏 젖힌다.",
        "한쪽 바퀴가 들리고 꼬리가 뒤로 휜다.",
        "손잡이 철컥, 발바닥 찍",
    ),
    Cut(
        123,
        137,
        149,
        2,
        "바구니 안에서 올려다본 어안 시점",
        "뭘 새로 담았지?",
        "덥석이 둥근 입구 너머로 고개를 쑥 들이민다.",
        "흰 장갑 사이로 밀키트와 전기차 충전료, 챗GPT 구독료를 펼친다.",
        "부채꼴 팻말 위에서 별눈이 반짝인다.",
        "팻말 파르륵",
    ),
    Cut(
        153,
        168,
        176,
        2,
        "매대 선반 높이의 측면 근접",
        "들어오고, 빠지고",
        "덥석이 사선 선반에 새 팻말 셋을 나란히 꽂는다.",
        "하나는 붙잡고 다른 손등으로 고사리와 부탄가스를 밀어낸다.",
        "두 팻말이 선반 밖으로 돌며 떨어지고 183번에 덥석이 눈을 감고 웃는다.",
        "받침 탁, 모서리 툭",
    ),
    Cut(
        187,
        200,
        211,
        3,
        "거실 러그 위 부감 미디엄",
        "매달 빠져나가는 돈",
        "왜콩이 러그에 무릎을 꿇고 바구니 양쪽을 잡는다.",
        "안을 보려고 기울이자 자동결제 내역이 길게 풀린다.",
        "배달 화면과 월세 고지서 사이에 쌓인 종이를 보고 눈썹이 모인다.",
        "바구니 삐걱, 종이 사르륵",
    ),
    Cut(
        217,
        231,
        238,
        3,
        "벽 포스터를 옆에서 본 근접",
        "전월세 비중도 쑥",
        "왜콩이 고지서를 들고 벽에 붙인 그래프 쪽으로 돌아선다.",
        "손바닥을 세워 전월세 막대를 위로 민다.",
        "회색 막대들 위로 붉은 막대와 화살표가 쑥 솟는다.",
        "종이 막대 슥",
    ),
    Cut(
        250,
        268,
        298,
        3,
        "청록 바탕 숫자판 정면 인서트",
        "같은 11월인데?",
        "왜콩이 크림색 판 양옆을 잡고 눈만 내민다.",
        "모서리의 달력이 넘어가며 11월 물가가 보인다.",
        "파란 2.7% 옆 빈칸의 물음표로 시선이 내려간다.",
        "달력 팔락",
    ),
    Cut(
        300,
        315,
        332,
        3,
        "복숭아색 집중선 정면 반응 근접",
        "한 칸 올랐네!",
        "왜콩이 바구니를 곁에 두고 판을 받친다.",
        "파란 2.7% 옆에 빨간 2.8%가 한 칸 올라선다.",
        "화살표를 따라 왜콩의 두 눈에 별이 뜨고 입이 크게 열린다.",
        "막대 딸깍, 짧은 땡",
    ),
    Cut(
        344,
        362,
        377,
        4,
        "펜던트 등 아래 식탁 측면 와이드",
        "바뀐 건 뭘까?",
        "왜콩이 거의 빈 마라탕 그릇 옆으로 몸을 숙인다.",
        "딱지에게 빌린 돋보기로 명세서의 붉은 원을 짚는다.",
        "건너편 의자 뒤로 딱지가 눈웃음을 지으며 내다본다.",
        "종이 바스락, 렌즈 톡",
    ),
    Cut(
        393,
        407,
        422,
        4,
        "종이 높이에서 올려다본 팻말 근접",
        "이번 달 구독료는?",
        "왜콩이 구독료에 원을 친 명세서 귀퉁이를 누른다.",
        "재생 팻말 곁에 헤드폰 팻말을 세우고 받침을 톡 누른다.",
        "구독료가 나란히 늘어서자 왜콩이 입을 삐죽인다.",
        "접힌 받침 톡",
    ),
    Cut(
        431,
        448,
        454,
        4,
        "세 친구를 마주 보는 식탁 정면 와이드",
        "이번 달 제일 아까운 구독료는?",
        "마라탕 그릇과 돋보기 사이로 명세서와 두 팻말을 모은다.",
        "딱지는 고개를 끄덕이고 덥석은 눈을 감고 웃는다.",
        "가운데 왜콩이 윙크하고 세 친구 위로 구독료 질문이 남는다.",
        "종이 사락, 식탁 토독",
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
