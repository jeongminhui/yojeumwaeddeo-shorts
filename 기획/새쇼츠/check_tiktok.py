"""틱톡 해설형 완성 MP4의 실제 영상 길이, 화면 규격과 소리를 검사한다."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import subprocess

from make_timeline import FPS, check_tiktok_duration


def check_streams(streams, timeline=None):
    videos = [s for s in streams if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")]
    audio = [s for s in streams if s["codec_type"] == "audio"]
    if len(videos) != 1 or len(audio) != 1:
        raise ValueError("영상과 오디오 트랙이 각각 하나씩 필요합니다.")
    v, a = videos[0], audio[0]
    if (v["width"], v["height"]) != (1080, 1920) or any(
            int(d.get("rotation", 0)) % 360 for d in v.get("side_data_list", [])):
        raise ValueError("회전 없이 1080×1920으로 출력하세요.")
    if v["codec_name"] != "h264" or a["codec_name"] != "aac":
        raise ValueError("채널 출력 형식은 H.264 영상과 AAC 오디오입니다.")
    if Fraction(v["avg_frame_rate"]) != FPS:
        raise ValueError(f"채널 출력 속도는 {FPS}fps입니다.")
    # 긴 오디오나 컨테이너 길이가 짧은 영상을 가리지 않게 디코딩한 프레임 수도 대조한다.
    frames = int(v["nb_read_frames"])
    duration = min(frames / FPS, float(v["duration"]))
    check_tiktok_duration(duration)
    if abs(float(a["duration"]) - duration) > 0.25 or abs(
            float(a["start_time"]) - float(v["start_time"])) > 0.1:
        raise ValueError("음성과 영상의 시작 시각 또는 길이가 다릅니다. 말머리와 말끝을 확인하세요.")
    if timeline is not None:
        if timeline.get("format") != "tiktok" or not timeline.get("voice", {}).get("file"):
            raise ValueError("내레이션이 지정된 틱톡 해설형 타임라인을 선택하세요.")
        if timeline["fps"] != FPS or round(timeline["duration"] * FPS) != frames:
            raise ValueError("편집 원고와 완성본의 프레임 수 또는 속도가 다릅니다.")
    return duration


def check_audio(path):
    result = subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-xerror", "-i", str(path),
         "-map", "0:a:0", "-af", "volumedetect", "-f", "null", "-"],
        stderr=subprocess.PIPE, check=True)
    match = re.search(rb"max_volume:\s*(-?[0-9.]+) dB", result.stderr)
    if not match or float(match[1]) < -50:
        raise ValueError("음성이 비어 있거나 음량이 너무 작습니다. 원음과 최종 믹스를 확인하세요.")


def check_file(path, timeline=None):
    path = path.resolve(strict=True)
    if path.suffix.lower() != ".mp4":
        raise ValueError("완성 MP4 파일을 선택하세요.")
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-of", "json", str(path)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    if result.stderr.strip():
        raise ValueError("영상 또는 오디오 디코딩 오류가 있습니다.")
    duration = check_streams(json.loads(result.stdout)["streams"], timeline)
    check_audio(path)
    return duration


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--timeline", type=Path, help="같은 버전의 timeline.json과 프레임 수 대조")
    args = parser.parse_args()
    try:
        data = json.loads(args.timeline.read_text(encoding="utf-8-sig")) if args.timeline else None
        duration = check_file(args.video, data)
    except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
    print(f"기술 검사 통과 · {duration:.3f}초 · 1080×1920 · {FPS}fps · H.264/AAC")
    print("원음과 대조해 발음·말끝과 자막을 확인하세요. 독창성·리워드 심사는 별개입니다.")


if __name__ == "__main__":
    main()
