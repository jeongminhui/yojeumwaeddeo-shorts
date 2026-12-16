"""검수용 원화 3장씩만 묶는다. 좌우의 실제 연기와 단계는 영상으로 다시 확인한다."""

from pathlib import Path
import subprocess

from PIL import Image, ImageDraw

# 026 v2에서 손·표정·재료·숫자·결말을 다시 볼 위치. 0부터 세는 원화 번호.
REFERENCE_POSES = (
    (0, 8, 13),
    (27, 34, 43),
    (99, 108, 118),
    (172, 181, 188),
    (288, 301, 308),
    (371, 386, 401),
)


def sheets(directory, reference, video, beats):
    directory.mkdir(exist_ok=False)
    for side, path, rows in (
        ("026", reference, REFERENCE_POSES),
        ("new", video, [row[:3] for row in beats]),
    ):
        indices = sorted({i for row in rows for i in row})
        # 30 fps 두 장이 원화 한 장이다. 한 번만 디코딩한다.
        expr = "+".join(f"eq(n\\,{i * 2})" for i in indices)
        frames = subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-xerror",
                "-i",
                str(Path(path).resolve()),
                "-an",
                "-vf",
                f"select={expr},scale=162:288:flags=lanczos",
                "-fps_mode",
                "passthrough",
                "-pix_fmt",
                "rgb24",
                "-f",
                "rawvideo",
                "-",
            ]
        )
        step = 162 * 288 * 3
        if len(frames) != len(indices) * step:
            raise ValueError("검수 그림 수 불일치")
        pics = {
            i: Image.frombytes("RGB", (162, 288), frames[j * step : (j + 1) * step])
            for j, i in enumerate(indices)
        }
        for start in range(0, len(rows), 3):
            page = rows[start : start + 3]
            sheet = Image.new("RGB", (3 * 166, len(page) * 312), "#271f1d")
            pen = ImageDraw.Draw(sheet)
            for y, row in enumerate(page):
                for x, i in enumerate(row):
                    sheet.paste(pics[i], (x * 166 + 2, y * 312))
                    pen.text(
                        (x * 166 + 8, y * 312 + 291), f"{side}  #{i:04}   {i / 15:.2f}s", fill="#fff7e4"
                    )
            sheet.save(directory / f"{side}_{start // 3 + 1:02}.jpg", quality=94, subsampling=0)
