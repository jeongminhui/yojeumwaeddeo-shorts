"""Two same-pose comparisons; no film, narration, approval or upload."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from PIL import Image, ImageDraw
import ink as k
from theme_v1 import load_brand


def hook(t):
    # Background, actors and foreground props are independent draw operations.
    k.bg(k.PAPER)
    k.shape([0, 625, 540, 619, 540, 960, 0, 960], k.token("bg_60", 1), 0, k=0)
    k.ln(5, 625, 185, 621, 390, 623, 535, 619, w=3)
    # Whykong hesitates; Deopseok has already spotted the goods.
    k.buddy(145, 365, .62, -10, t, "hmm")
    k.buddy(342, 399, .58, 8, t, "wow", True)
    k.hand(188, 580, -18, .52)
    k.box(295, 612, 144, 80, 9, k.token("main_30", 1))
    k.hand(337, 590, 18, .5)
    k.box(141, 615, 72, 38, 5, k.token("main_30", 2))
    k.shine(402, 281, .8, 5, k.token("accent_10", 0))


def reaction(t):
    k.bg(k.PAPER)
    k.shape([0, 649, 540, 645, 540, 960, 0, 960], k.token("bg_60", 1), 0, k=0)
    k.ln(5, 649, 240, 646, 535, 645, w=3)
    k.torso(226, 415, .72, -8)
    with k.at(226, 415, .88, -8):
        k.closeup(t, smile=.65, eyes="stars", look=(4, 0))
    k.box(322, 603, 134, 90, 10, k.token("main_30", 2))
    k.hand(278, 608, 24, .52)
    k.star(366, 290, .84, 7, k.token("main_30", 1))
    k.shine(406, 333, .57, -9, k.token("accent_10", 1))
    k.lines(86, 319, -100, .75, k.token("accent_10", 0))


SCENES = (("hook", hook), ("reaction", reaction))


def generate(dest, root=None):
    theme = load_brand() if root is None else load_brand(root)
    original = theme.reference_bytes()
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=False)
    (dest / "reference.png").write_bytes(original)
    items = {}
    board = Image.new("RGB", (2 * 270 + 48, 2 * 480 + 100), "#eeeeee")
    draw = ImageDraw.Draw(board)
    for row, (name, scene) in enumerate(SCENES):
        for col, (kind, selected) in enumerate((("legacy", None), ("brand_v1", theme))):
            img = k.frame(0, scene, theme=selected)
            file = f"{name}_{kind}.png"
            img.save(dest / file)
            items[file] = sha256((dest / file).read_bytes()).hexdigest()
            x, y = 16 + col * 286, 16 + row * 520
            draw.text((x, y), f"{name} / {kind}", fill="#231f20")
            board.paste(img.resize((270, 480), Image.Resampling.LANCZOS), (x, y + 18))
    board.save(dest / "comparison.png")
    items["comparison.png"] = sha256((dest / "comparison.png").read_bytes()).hexdigest()
    report = {"sample_only": True, "approved": False, "frame_index": 0,
              "theme": theme.manifest(), "files": items,
              "reference_sha256": theme.sheet_sha256}
    (dest / "comparison.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    generate(args.dest)
