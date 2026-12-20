"""4A 전용 읽기 검사. --layers로 내보낸 폴더도 동일한 기준으로 대조한다."""

import argparse
import hashlib
import json
from io import BytesIO
from pathlib import Path

from audio_038 import voice_pcm
from drawing import SIZE, images, parts
from layers_4a import (
    SHEET,
    SHEET_SIZE,
    THUMB,
    document,
    frame,
    label,
    layer_files,
    position,
    row_for,
)
from PIL import Image, ImageChops
from timeline import CUTS, HERE, KEYS, STORY, WAV, N, check_timing, ink, still_review

# 등장인물별 L, R 장갑이 각각 짚는 소품. 의자와 식탁을 짚은 친구들도 모두 검사한다.
GRIPS = {
    "inspect_bill": {"roll": ("card_statement", "magnifier")},
    "second_circle": {"roll": ("card_statement", "red_pen")},
    "cart_surprise": {"roll": ("card_statement", "desk_edge")},
    "pull_cart": {"cat": ("basket_handle", "basket_handle")},
    "fan_cards": {"cat": ("meal_kit", "ev_charge")},
    "sort_items": {"cat": ("chat_subscription", "bracken")},
    "lift_cart": {"bean": ("basket_front", "basket_front")},
    "raise_rent": {"bean": ("rent_weight", "rent_notice")},
    "first_rate": {"bean": ("november_board", "november_board")},
    "new_rate": {"bean": ("november_board", "basket_front")},
    "borrow_lens": {"bean": ("card_statement", "magnifier"), "roll": ("chair", "chair")},
    "pick_tags": {"bean": ("music_tag", "card_statement")},
    "friends": {
        "bean": ("play_tag", "music_tag"),
        "roll": ("counter", "counter"),
        "cat": ("counter", "counter"),
    },
}

# 종이 자체가 프레임을 가득 채우는 컷은 인쇄면의 강조 원과 품목 줄을 검사한다.
SAFE_LAYERS = {
    "heading",
    "caption",
    "source",
    "item_legend",
    "board_title",
    "question",
    "calendar",
    "turned_page",
    "november_board",
    "rate_before",
    "rate_after",
    "rate_arrow",
    "mala_top",
    "malatang",
    "mala_ring",
    "subscription_line",
    "subscription_ring",
    "red_pen",
    "magnifier",
    "resting_lens",
    "basket_sign",
    "store_sign",
    "meal_kit",
    "ev_charge",
    "chat_subscription",
    "bracken",
    "butane",
    "paper_loop",
    "rent_notice",
    "delivery_app",
    "subscription_slip",
    "play_tag",
    "music_tag",
    "rent_weight",
    "rent_arrow",
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def same(actual, reference, name):
    assert actual.mode == reference.mode == "RGB" and actual.size == reference.size, name
    assert ImageChops.difference(actual, reference).getbbox() is None, name


def check_pose(row):
    # 종이결 아래에서 각 부품의 실루엣이 적어도 일부 드러나는지 본다.
    covered = Image.new("L", SIZE)
    for name in reversed(parts[:-1]):
        mask = images[name].getchannel("A").point([0] * 128 + [255] * 128)
        assert ImageChops.subtract(mask, covered).getbbox(), (row["cut"], name, "전체 가림")
        covered = ImageChops.lighter(mask, covered)
    targets = GRIPS[row["draw"]]
    actors = {name.split("_")[0] for name in parts if "_hand_" in name}
    assert actors == set(targets), (row["cut"], actors)
    for who, props in targets.items():
        for side, target in zip("LR", props, strict=True):
            hand = f"{who}_hand_{side}"
            mask = images[hand].getchannel("A")
            for other in (hand.replace("_hand_", "_sleeve_"), target):
                assert ImageChops.multiply(mask, images[other].getchannel("A")).getbbox(), (
                    row["cut"],
                    hand,
                    other,
                )
    for name, item in images.items():
        if name.endswith(("_head", "_eyes", "_mouth", "_hand_L", "_hand_R")) or name in SAFE_LAYERS:
            x, y, u, v = item.getbbox()
            assert x >= 24 and u <= 900 and y >= 62 and v <= 1640, (row["cut"], name, item.getbbox())


def check_pages(row, directory, reference):
    """저장소에는 코드 레이어만 둔다. 내보낸 폴더가 없으면 각 PNG를 메모리에서 왕복한다."""
    groups = row["layer_groups"]
    assert 12 <= len(groups) <= 16
    assert [name for members in groups.values() for name in members] == row["layers"]
    assert row["layers"] == parts == list(images) and len(set(parts)) == len(parts)
    assert parts[0] == "background" and parts[-1] == "paper_grain"
    result = Image.new("RGBA", SIZE)
    for name, path in layer_files(row):
        if directory.exists():
            src = directory / path
        else:
            src = BytesIO()
            images[name].save(src, format="PNG", compress_level=1)
            src.seek(0)
        with Image.open(src) as page:
            assert page.format == "PNG" and page.mode == "RGBA" and page.size == SIZE, path
            lo, hi = page.getchannel("A").getextrema()
            assert hi > 0 and (lo == 255 if name == "background" else lo == 0), path
            assert ImageChops.difference(page, images[name]).getbbox(alpha_only=False) is None, path
            result.alpha_composite(page)
    same(result.convert("RGB"), reference, row["draw"])
    check_pose(row)


def verify(folder=HERE):
    check_timing()
    scenes = read(folder / "scenes_4a.json")
    assert scenes["story_sha256"] == still_review.digest(STORY)
    assert scenes["voice_sha256"] == still_review.digest(WAV)
    rows = scenes["cuts"]
    assert len(rows) == len(CUTS) and scenes == document(rows)
    review_path = folder / "stills_4a/still_review_v1.json"
    review = read(review_path)
    pcm = voice_pcm().tobytes()
    assert review["story_sha256"] == scenes["story_sha256"]
    assert review["voice_pcm_sha256"] == hashlib.sha256(pcm).hexdigest()
    assert review["mode"] == "B" and set(review["stills"]) == set(still_review.ROLES)
    if review["approved"] is True:
        approval = still_review.verify(review_path, STORY, pcm)
        status = "승인 확인"
    else:
        assert review["approved"] is False and review["reviewer"] == ""
        status = "승인 대기"

    hashes = set()
    directory = folder / "layers"
    with Image.open(folder / SHEET) as sheet:
        assert sheet.format == "PNG" and sheet.mode == "RGB" and sheet.size == SHEET_SIZE
        for j, row in enumerate(rows):
            assert row["key"] == CUTS[j].key
            original = frame(row["key"])
            assert row == row_for(j, parts), j + 1
            check_pages(row, directory, original)
            x, y = position(j)
            thumb = sheet.crop((x, y, x + 360, y + 640))
            same(thumb, original.resize(THUMB, Image.Resampling.LANCZOS), j + 1)
            same(sheet.crop((x, y + 642, x + 360, y + 672)), label(j), j + 1)
            if j + 1 in KEYS:
                rec = review["stills"][KEYS[j + 1]]
                path = review_path.parent / row["still"]
                assert rec["file"] == path.name and rec["frame"] == row["key"]
                assert rec["sha256"] == still_review.digest(path) and rec["sha256"] not in hashes
                hashes.add(rec["sha256"])
                with Image.open(path) as pic:
                    assert pic.format == "PNG" and pic.size == SIZE
                    same(pic, original, path)
    assert len(hashes) == 4 and len(list(review_path.parent.glob("*.png"))) == 4
    if directory.exists():
        assert set(directory.rglob("*.png")) == {
            directory / path for row in rows for _, path in layer_files(row)
        }
    assert set(ink.fonts.report()["fallback"].get("InkMarks.otf", "")) == {"·", "–"}
    count = sum(len(row["layers"]) for row in rows)
    groups = sum(len(row["layer_groups"]) for row in rows)
    assert count >= 100
    print(f"{N}프레임 · {len(rows)}컷 · {groups}그룹 · 독립 RGBA {count}개")
    print("장면표·스틸 4장 RGB 일치 · 대본·WAV·PCM 해시 일치 · 손 접촉·안전 여백 확인 · " + status)
    return approval if review["approved"] else None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=HERE)
    verify(parser.parse_args().folder)
