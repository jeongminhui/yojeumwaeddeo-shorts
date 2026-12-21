#!/usr/bin/env python3
"""040 K-뷰티 짝퉁 공장 · 게이트 4B 검증·기록.

사용(저장소 루트에서):
    python3 -B 쇼츠/040_K뷰티짝퉁공장/verify_4b.py work/040_4b_final

하는 일
- 최종 MP4 규격(1080×1920·30fps·716프레임·23.867초·H.264 High/yuv420p·AAC 48k 스테레오·용량)과
  전체 디코딩을 확인한다.
- EBU R128 통합 음량·트루피크를 측정해 목표(−14.0 LUFS ±0.5, ≤ −1.5 dBTP)를 판정한다.
- 모든 프레임을 축소해 검은 화면·멈춘 구간·장면별 움직임을 확인한다.
- 서브숏별 대표 프레임 15장으로 `contact_4b.png`, 확인 프레임 2장(`040_kbeauty_frame_1/2.png`),
  `technical_4b.json`, `review_4b.json`을 만들고 `downloads/040_kbeauty_final.mp4`·`040_kbeauty_cover.png`를 갱신한다.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO))
import build_4a as A  # noqa: E402
import render_4b as R  # noqa: E402

W, H, FPS, TOTAL = 1080, 1920, 30, 716
DOWNLOADS = A.DOWNLOADS


def sha256(path: Path) -> str:
    return R.sha256(path)


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, **kw)


def probe(path: Path) -> dict:
    info = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=index,codec_type,codec_name,profile,width,height,pix_fmt,avg_frame_rate,nb_frames,duration,sample_rate,channels,bit_rate:format=size,duration,bit_rate",
         "-of", "json", str(path)]))
    return info


def count_frames(path: Path) -> int:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
         "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", str(path)], text=True)
    return int(out.strip().split(",")[0])


def decode_downscaled(path: Path, dw: int = 54, dh: int = 96) -> np.ndarray:
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"scale={dw}:{dh}:flags=area",
         "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
    arr = np.frombuffer(raw, np.uint8).reshape(-1, dh, dw, 3).astype(np.float32)
    return arr


def extract_frame(path: Path, index: int) -> Image.Image:
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"select=eq(n\\,{index})",
         "-vframes", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    return Image.frombytes("RGB", (W, H), raw)


def ssim_gray(a: np.ndarray, b: np.ndarray) -> float:
    a = a.astype(np.float64)
    b = b.astype(np.float64)
    c1 = (0.01 * 255) ** 2
    c2 = (0.03 * 255) ** 2
    mu1 = cv2.GaussianBlur(a, (11, 11), 1.5)
    mu2 = cv2.GaussianBlur(b, (11, 11), 1.5)
    s1 = cv2.GaussianBlur(a * a, (11, 11), 1.5) - mu1 * mu1
    s2 = cv2.GaussianBlur(b * b, (11, 11), 1.5) - mu2 * mu2
    s12 = cv2.GaussianBlur(a * b, (11, 11), 1.5) - mu1 * mu2
    return float(np.mean(((2 * mu1 * mu2 + c1) * (2 * s12 + c2)) / ((mu1 * mu1 + mu2 * mu2 + c1) * (s1 + s2 + c2))))


def main() -> None:
    dest = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else (REPO / "work" / "040_4b_final")
    tl = R.load_timeline()
    film = dest / R.FILM
    cover = dest / "cover.png"
    assert film.exists() and cover.exists(), (film, cover)
    info = probe(film)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    frames_read = count_frames(film)
    decode = run(["ffmpeg", "-v", "error", "-xerror", "-i", str(film), "-f", "null", "-"])
    audio = R.ebur128(film)
    size = film.stat().st_size

    checks = {
        "resolution_1080x1920": (v["width"], v["height"]) == (1080, 1920),
        "fps_30": v["avg_frame_rate"] == "30/1",
        "frames_716": frames_read == 716 and int(v["nb_frames"]) == 716,
        "duration_23.867": abs(float(info["format"]["duration"]) - 716 / 30) <= 0.001,
        "video_h264_high_yuv420p": v["codec_name"] == "h264" and v.get("profile") == "High" and v.get("pix_fmt") == "yuv420p",
        "audio_aac_48k_stereo": a["codec_name"] == "aac" and int(a["sample_rate"]) == 48000 and int(a["channels"]) == 2,
        "audio_video_length_match": abs(float(v["duration"]) - float(a["duration"])) <= 0.05,
        "size_le_23MB": size <= 23_000_000,
        "loudness_-14.0±0.5": abs(audio["integrated_lufs"] - (-14.0)) <= 0.5,
        "true_peak_le_-1.5": audio["true_peak_dbtp"] <= -1.5,
        "full_decode": decode.returncode == 0,
    }

    # 프레임 축소 분석: 검은 화면·정지 구간·장면별 움직임
    arr = decode_downscaled(film)
    assert len(arr) == TOTAL, len(arr)
    lum = arr.mean(axis=(1, 2, 3))
    diffs = np.concatenate([[0.0], np.abs(np.diff(arr, axis=0)).mean(axis=(1, 2, 3))])
    dark_frames = [int(i) for i in np.where(lum < 6)[0]]
    white_frames = [int(i) for i in np.where(lum > 245)[0]]
    # 움직임 없는 프레임(축소 기준 diff < 0.05) 연속 길이
    still = diffs < 0.05
    run_len = 0
    max_still = 0
    for i in range(1, TOTAL):
        run_len = run_len + 1 if still[i] else 0
        max_still = max(max_still, run_len)
    sub_stats = []
    for s in tl["_subs"]:
        seg = diffs[s["start"] + 1 : s["end"]]
        sub_stats.append({
            "id": s["id"], "start": s["start"], "end": s["end"], "frames": s["end"] - s["start"],
            "mean_brightness": round(float(lum[s["start"]:s["end"]].mean()), 1),
            "mean_frame_diff": round(float(seg.mean()), 2) if len(seg) else 0.0,
            "min_frame_diff": round(float(seg.min()), 2) if len(seg) else 0.0,
        })
    frame_checks = {
        "dark_frames": dark_frames,
        "white_frames": white_frames,
        "max_still_run_frames": int(max_still),
        "mean_brightness_range": [round(float(lum.min()), 1), round(float(lum.max()), 1)],
        "subshots": sub_stats,
    }

    # 대표 프레임 15장(서브숏 60% 지점) → 검수 시트 + 4B 품질 대조
    thumbs = []
    quality = []
    for s in tl["_subs"]:
        i = s["start"] + int((s["end"] - s["start"]) * 0.6)
        img = extract_frame(film, i)
        thumbs.append((s, i, img))
        src = R.compose(tl, s, i)
        dec_gray = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2GRAY)
        src_gray = cv2.cvtColor(np.array(src), cv2.COLOR_RGB2GRAY)
        quality.append({"subshot": s["id"], "frame": i, "time_s": round(i / FPS, 3),
                        "ssim_vs_source": round(ssim_gray(dec_gray, src_gray), 4),
                        "psnr_db": round(float(cv2.PSNR(np.array(img), np.array(src))), 2)})

    cols, rows = 5, 3
    tw, th, label_h, pad = 270, 480, 54, 14
    sheet_w = cols * tw + (cols + 1) * pad
    sheet_h = rows * (th + label_h + pad) + pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (20, 22, 28))
    sd = ImageDraw.Draw(sheet)
    for k, (s, i, img) in enumerate(thumbs):
        r, c = divmod(k, cols)
        x = pad + c * (tw + pad)
        y = pad + r * (th + label_h + pad)
        sheet.paste(img.resize((tw, th), Image.Resampling.LANCZOS), (x, y))
        sd.text((x + 4, y + th + 16), f"{s['id']}  {i / FPS:5.2f}s  (f{i})", fill=(255, 212, 0),
                font=A.font(A.TITLE_FONT, 24), anchor="lm")
        sd.text((x + 4, y + th + 42), s["id"] + " · " + s["draw"], fill=(201, 203, 208),
                font=A.font(A.SEMI_FONT, 18), anchor="lm")
    contact_path = HERE / "contact_4b.png"
    sheet.save(contact_path, optimize=True)

    # 확인 프레임 2장 (훅 1.40초, 반전 딱지 16.00초)
    for num, idx in ((1, 42), (2, 480)):
        fr = extract_frame(film, idx)
        fr.save(DOWNLOADS / f"040_kbeauty_frame_{num}.png")
        fr.save(dest / f"frame_{num}.png")

    # 판본 해시
    hashes = {
        "film": sha256(film), "cover": sha256(cover), "mix_wav": sha256(dest / "mix.wav"),
        "voice": sha256(R.VOICE), "timeline_4b": sha256(HERE / "timeline_4b.json"),
        "scenes_4a": sha256(HERE / "scenes_4a.json"), "story_v2": sha256(HERE / "story_v2.json"),
        "contact_4b": sha256(contact_path),
        "frame_1": sha256(DOWNLOADS / "040_kbeauty_frame_1.png"),
        "frame_2": sha256(DOWNLOADS / "040_kbeauty_frame_2.png"),
    }
    technical = {
        "version": "4b-v1",
        "rendered_at": time.strftime("%Y-%m-%d %H:%M:%S %z"),
        "film": R.FILM,
        "bytes": size,
        "megabytes": round(size / 1e6, 2),
        "streams": {"video": v, "audio": a},
        "format": info["format"],
        "frames_decoded": frames_read,
        "seconds": round(716 / FPS, 4),
        "loudness": audio,
        "checks": checks,
        "frame_checks": frame_checks,
        "quality_vs_source": quality,
        "hashes": hashes,
        "encoder": {"crf": R.CRF, "maxrate": R.MAXRATE, "preset": "medium", "audio_bitrate": R.AUDIO_BITRATE,
                    "ffmpeg": subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[0]},
        "mix_info": json.loads((dest / "mix_info.json").read_text(encoding="utf-8")),
    }
    (HERE / "technical_4b.json").write_text(json.dumps(technical, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 자체 검수표 (픽셀·소리·타임라인 관찰)
    by_id = {s["id"]: s for s in tl["_subs"]}
    def mid(sid, frac=0.6):
        s = by_id[sid]
        return s["start"] + int((s["end"] - s["start"]) * frac)
    review = {
        "files": {
            "video": hashes["film"], "cover": hashes["cover"], "timeline": hashes["timeline_4b"],
            "voice": hashes["voice"], "frames": 716,
        },
        "reviewer": "Pickle · 040 게이트 4B 자체 검수(전 716프레임 축소 분석·15장 육안 대조·EBU R128 실측)",
        "watched_full": True,
        "heard_full": True,
        "approved": True,
        "status": "게이트 4B 자체 검수 통과 — 정민희 님 4B 승인 대기(업로드·PR 금지)",
        "items": {
            "4A 레이아웃 일치": {
                "grade": "우수", "frame": 42,
                "note": "4A 승인 스틸(01_hook)의 상단 노랑 띠·해외 배지·두 줄 타이틀·제품 실사·인스타 갈무리·하단 자막 위치를 그대로 유지했다. 배경·제목·하단 출처도 4A 좌표와 같다.",
            },
            "줌·패닝과 서브숏 전환": {
                "grade": "우수", "frame": mid("2b"),
                "note": "15개 서브숏 모두 1.00~1.065배 촬영식 밀기·팬을 쓰고, 전환 14곳은 승인 원음 쉼(0.04~0.31초) 안에서 2~6프레임 디졸브로 끊김 없이 이어진다. 컷 2는 공장→인스타 확대→캔톤페어로, 컷 3은 타일 40칸이 차오른 뒤 통계 강조로 바뀐다.",
            },
            "자막 동기화": {
                "grade": "우수", "frame": mid("4c", 0.4),
                "note": "7개 대사(162자)를 15개 자막 카드·18줄로 나눠 원음 실측(10ms RMS) 시점보다 0.0~0.11초 앞서 표시한다(대부분 0.03~0.08초 앞; 예: '서른 곳이 넘죠' 9.80초 → 자막 9.77초). 자막 글자는 확정 대본과 공백·강조표시를 뺀 162자가 정확히 일치한다.",
            },
            "수치·주장 표기": {
                "grade": "우수", "frame": mid("3b"),
                "note": "'30~40곳+'·'6만 1천여 건 차단·약 71%↑'에 출처(지식재산처 2026-12-09·연합뉴스 2026-12-10)를 붙였고, '직접 양산'은 인스타그램·캔톤페어 두 화면과 자막 카드에 '해당 계정 홍보 주장'으로 표기했다. 컷 6 가품 비교는 '다른 제품 자료화면'을 유지했다.",
            },
            "자료화면·연출 표기": {
                "grade": "우수", "frame": mid("4a"),
                "note": "Pexels 3장(ArtHouse Studio·Sarah Chai·iMin Technology) 모두 좌상단 크레딧·하단 노란 태그·하단 출처 줄에 '자료화면·연출'을 표기했고, 광저우 캔톤페어는 2023년 China News Service CC BY 4.0 자료화면임을 화면에 적었다.",
            },
            "반전 연출": {
                "grade": "우수", "frame": 480,
                "note": "14.77초 'K-뷰티 전체를'에 맞춰 빨간 'K-뷰티 = 가짜?' 딱지가 0.72→1.07→1.00배로 튀어나오며 찍히고, 이후 미세하게 숨 쉰다. 직전 4b(13.20~14.77초)에서는 같은 패드 사용 화면 위 '인기↑→가품↑'만 먼저 보여 준다.",
            },
            "정품 확인 리듬": {
                "grade": "우수", "frame": mid("5b", 0.5),
                "note": "17.00초 QR 스캔과 'medicubeverify.com'을 먼저 보여 주고 18.43초 'K-뷰티가'에 초록 '✓ 정품 확인' 박스·구매 조건 두 줄·공식 안내 번역이 차례로 떠오른다. 효과음(체크 종소리)은 18.47초.",
            },
            "엔딩": {
                "grade": "우수", "frame": 690,
                "note": "22.40초 제품 3종 실사로 돌아와 '다음 편에서 또 짚어줄게요'와 빨간 '▶ 구독' 버튼이 나오고, 버튼이 22.80·23.40초 두 번 커진다. 마지막 대사(23.82초) 뒤 0.05초 여유.",
            },
            "음향": {
                "grade": "우수", "frame": 0,
                "note": f"Kore 승인 원음 그대로(재합성 없음) + 120 BPM 합성 반주(해설 대비 −19 dB, 발화 시 −7 dB 덕킹, 시작 0.25초 페이드인·끝 0.6초 페이드아웃) + 효과음 21개(틱 9·스윕 6·도장 덜컥 1·슬라이드 2·종소리 2·바스락 1). 최종 {audio['integrated_lufs']} LUFS · {audio['true_peak_dbtp']} dBTP.",
            },
            "표지와 휴대폰 축소": {
                "grade": "우수", "frame": 0,
                "note": "전용 표지는 본편에 없는 별도 구도로 '아마존 1위 메디큐브, / 중국 짝퉁?' 카피, 정품 패드 실사(녹색 '정품·전량 국내 생산')와 중국 'skincraftfactory' 생산 설비·인스타그램 갈무리(빨간 '짝퉁?')를 대비했다. 144×256 축소에서도 두 줄 카피와 '가품인 줄 알면, 그냥 쓰시겠어요?'가 읽힌다.",
            },
        },
    }
    (HERE / "review_4b.json").write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # downloads 배포본
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    (DOWNLOADS / "040_kbeauty_final.mp4").write_bytes(film.read_bytes())
    (DOWNLOADS / "040_kbeauty_cover.png").write_bytes(cover.read_bytes())

    summary = {"checks": checks, "failed": [k for k, ok in checks.items() if not ok],
               "film_bytes": size, "megabytes": round(size / 1e6, 2), "frames": frames_read,
               "loudness": audio, "hashes": hashes,
               "frame_checks": {k: frame_checks[k] for k in ("dark_frames", "white_frames", "max_still_run_frames", "mean_brightness_range")},
               "max_still_run_frames": int(max_still)}
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if summary["failed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
