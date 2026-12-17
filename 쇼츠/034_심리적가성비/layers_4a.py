"""4A 전용. 정지 레이어, 검수판, 미승인 기록만 출력한다."""

import hashlib
import json
import sys
import wave
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import skia as sk
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/handdrawn_v3"))
import ink
import sound
import still_review
import story_v1
from art_4a import draw

STORY = HERE / "story_v3.json"
WAV = HERE / "034_psychological_value_leda_v3.wav"
FONTS = ROOT / "롱폼/L06_AI사주/언어/ko-KR/손그림/v1"
KEYS = {2: "hook", 8: "evidence", 13: "reaction", 16: "ending"}
SIZE = (1080, 1920)
# 시작, 그림 속 문구, 대표 자막, 무대 지시. 시간은 원음 기준, 끝 미포함.
CUTS = [
    (0, "왜 이럴까?", "이상하죠", "딱지가 동전 쪽으로 돋보기를 당긴다"),
    (1.03, "점심 500원엔", "손이 *떨리는데*", "쥔 손만 떨리고 이마에 땀이 맺힌다"),
    (3.23, "그런데 왜?", "내가 좋아하는 *딱 하나엔*", "렌즈를 내리고 카드로 손을 바꾼다"),
    (4.53, "10만 원도", "*1초* 만에 긁어요", "카드를 긋고 멈칫한다. 6.40초 놀람"),
    (6.95, "점심은 도시락", "도시락 싸 와서 *아끼고*", "덥석이 밥을 한입 넣고 눈을 감는다"),
    (8.99, "저녁은 예약 전쟁", "*파인다이닝* 가고", "도시락 자리에 접시. 별눈이 늦게 뜬다"),
    (11.93, "내 커피는?", "*천 원짜리* 마시면서", "컵으로 가던 발이 강아지를 보고 멈춘다"),
    (13.70, "강아지한텐?", "*만 원짜리* 수제 간식", "간식을 끌어안고 17.80초에 웃는다"),
    (18.34, "충동구매?", "그냥 *충동구매가* 아니에요", "왜콩이 턱을 괴고 동전을 다시 본다"),
    (20.82, "열에 여덟", "*가성비*를 따지는데", "영수증 위 동전 여덟 개를 채워 멈춘다"),
    (23.55, "절반 가까이", "*경제력*으로 보거든요", "두 번째 문항으로 넘겨 가방을 보여 준다"),
    (27.35, "왜 아낄까?", "돈이 없어서 *아끼는 게 아니라*", "영수증을 펴고 가위를 벌린다"),
    (29.35, "내 기분을 지키는", "*딱 하나*에 몰아 쓰려고", "싹둑. 남은 돈이 상자 위로 떨어진다"),
    (34.22, "요즘 지갑은", "*심리적 가성비*로 움직이거든요", "왜콩이 상자를 양손으로 끌어안는다"),
    (37.63, "익숙한 이 모습", "짠하면서도 *웃기죠*", "같은 식탁. 내려놓은 동전을 바라본다"),
    (40.23, "오늘 점심 아껴서", "*딱 하나*, 뭐 있으세요?", "간식을 건네고 웃는다. 말끝에 도장"),
]


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def voice_pcm():
    with wave.open(str(WAV)) as f:
        assert (f.getframerate(), f.getnframes(), f.getnchannels(), f.getsampwidth()) == (
            24000,
            1058400,
            1,
            2,
        )
    return sound.narration(WAV, round(44.10 * 15), [])


def snapshot(surface):
    return Image.fromarray(
        surface.makeImageSnapshot().toarray(
            colorType=sk.ColorType.kRGBA_8888_ColorType, alphaType=sk.AlphaType.kUnpremul_AlphaType
        )
    )


def canvas(width, height, scale=1):
    surface = sk.Surface(width, height)
    ink.c = surface.getCanvas()
    ink.c.clear(sk.ColorTRANSPARENT)
    ink.c.scale(scale, scale)
    return surface


def grain():
    # 고정 종이결. 움직이는 소품에 노이즈를 굽지 않는다.
    rng = np.random.default_rng(340)
    a = rng.normal(0, 5, (960, 540))
    a = np.repeat(np.repeat(a, 2, 0), 2, 1) + rng.normal(0, 4, (1920, 1080))
    data = np.empty((1920, 1080, 4), np.uint8)
    data[:, :, :3] = np.where(a[:, :, None] > 0, [255, 250, 224], [71, 39, 24])
    data[:, :, 3] = np.minimum(30, abs(a))
    return Image.fromarray(data)


def compose(directory, items):
    result = Image.new("RGBA", SIZE)
    for item in items:
        with Image.open(directory / item["file"]) as im:
            result.alpha_composite(im, tuple(item["xy"]))
    assert result.getextrema()[3] == (255, 255)
    return result.convert("RGB")


def board(cards, out):
    sheet = canvas(1600, 3180)
    ink.bg("#f7ecd5")
    ink.txt("034   심리적 가성비", 298, 60, 51, font=1)
    ink.txt("Leda v3    /    1.0x    /    44.10초    /    4A 검수용", 1182, 63, 33, mw=726)
    points = []
    for j, (row, img) in enumerate(cards):
        x, y = 32 + 388 * (j % 4), 120 + 761 * (j // 4)
        points.append((x, y))
        hot = row["cut"] in KEYS
        ink.box(x + 180, y + 320, 366, 646, 4, None, 5 if hot else 2, "#d4572c" if hot else "#d6bc94")
        ink.txt(
            f'{j+1:02d}    {row["start"]:.2f} - {row["end"]:.2f}초',
            x + 180,
            y + 676,
            25,
            "#ad411b" if hot else ink.INK,
            font=1,
        )
        ink.txt(row["action"], x + 180, y + 711, 23, mw=362)
    page = snapshot(sheet).convert("RGB")
    for (_, img), xy in zip(cards, points):
        page.paste(img.resize((360, 640), Image.Resampling.LANCZOS), xy)
    page.save(out / "034_storyboard_4x4.png")


def build(out):
    ink.load_fonts(FONTS)
    plan = story_v1.read(STORY)
    voice = voice_pcm()
    assert plan["seconds"] == 44.10 and len(CUTS) == 16
    ends = [row[0] for row in CUTS[1:]] + [plan["seconds"]]
    assert all(a[0] < b for a, b in zip(CUTS, ends))
    beats = [(round(c[0] * 15), round((c[0] + e) * 7.5), round(e * 15) - 1) for c, e in zip(CUTS, ends)]
    reactions = story_v1.track(plan)
    story_v1.bind(plan, len(voice) // 3200, beats, reactions)
    for i, *_ in reactions:
        assert (voice[i * 3200 : (i + 3) * 3200] ** 2).mean() < 0.004**2
    stills = out / "stills_4a"
    layers = out / "layers"
    review = stills / "still_review_v1.json"
    if review.exists() and json.loads(review.read_text())["approved"] is not False:
        raise ValueError("승인 기록 보존을 위해 새 출력 경로를 지정하세요")
    for folder in (layers, stills):
        folder.mkdir(parents=True, exist_ok=True)
    manifest = dict(
        mode="B",
        reviewer="",
        approved=False,
        story_sha256=still_review.digest(STORY),
        voice_pcm_sha256=hashlib.sha256(voice.tobytes()).hexdigest(),
        stills={},
    )
    cards = []
    assets = {}
    texture = grain()

    @contextmanager
    def layer(name):
        surface = canvas(*SIZE, 2)
        yield
        img = snapshot(surface)
        bounds = img.getbbox()
        assert bounds, name
        if name in ("caption", "heading"):
            assert bounds[0] > 36 and bounds[2] < 940 and bounds[1] > 120 and bounds[3] < 1590, (name, bounds)
        save(name, img.crop(bounds), bounds[:2])

    def save(name, img, xy):
        key = (name, img.size, hashlib.sha256(img.tobytes()).digest())
        if key not in assets:
            filename = f"{cut:02d}_{name}.png"
            img.save(layers / filename)
            assets[key] = filename
        items.append(dict(id=name, file=assets[key], xy=xy))

    for cut, ((start, title, caption, action), end) in enumerate(zip(CUTS, ends), 1):
        items = []
        draw(layer, cut, title, caption)
        save("grain", texture, (0, 0))
        assert len(items) == len({i["id"] for i in items})
        frame = compose(layers, items)
        row = dict(cut=cut, start=start, end=end, title=title, caption=caption, action=action, layers=items)
        if cut in KEYS:
            role = KEYS[cut]
            name = f"{list(KEYS).index(cut)+1:02d}_{role}.png"
            frame.save(stills / name)
            manifest["stills"][role] = dict(file=name, sha256=still_review.digest(stills / name))
            row["still"] = name
        cards.append((row, frame))
    board(cards, out)
    assert not ink.fonts.report()["fallback"], ink.fonts.report()
    write(
        out / "scenes_4a.json",
        dict(
            story=STORY.name,
            voice=WAV.name,
            voice_sha256=still_review.digest(WAV),
            speed=1.0,
            seconds=plan["seconds"],
            size=SIZE,
            cuts=[row for row, _ in cards],
        ),
    )
    write(review, manifest)
    print(len(assets), "PNG layers", ink.fonts.report())


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
