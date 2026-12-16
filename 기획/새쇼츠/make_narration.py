"""한국어 낭독 대본을 요즘왜떠의 Leda 음성으로 합성해 WAV로 저장한다."""
import argparse
import base64
import binascii
import io
import json
import os
from pathlib import Path
import urllib.error
import urllib.request
import wave


ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions"
PRESET_PATH = Path(__file__).with_name("leda.json")


def narration_text(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("내레이션에는 실제로 읽을 대본을 넣으세요.")
    return text.strip()


def wav_duration(audio):
    try:
        with wave.open(io.BytesIO(audio), "rb") as wav:
            frames = wav.getnframes()
            frame_size = wav.getnchannels() * wav.getsampwidth()
            if frames == 0 or len(wav.readframes(frames)) != frames * frame_size:
                raise ValueError("Gemini가 비어 있거나 불완전한 WAV를 반환했습니다.")
            return frames / wav.getframerate()
    except (wave.Error, EOFError) as error:
        raise ValueError("Gemini 응답을 WAV로 읽을 수 없습니다.") from error


def style_for(preset, video_format, direction="", *, style=None):
    if style is not None:
        if style != "handdrawn" or video_format != "shorts":
            raise ValueError("손그림 스타일은 shorts에서만 선택할 수 있습니다.")
        handdrawn = json.loads((PRESET_PATH.parent / "손그림" / "profile.json").read_text(encoding="utf-8"))
        direction = (handdrawn["direction"] + "\n" + direction.strip()).strip()
    if video_format not in ("shorts", "tiktok", "long"):
        raise ValueError("영상 형식은 shorts, tiktok 또는 long을 사용하세요.")
    profile = preset["long"] if video_format == "long" else preset
    if video_format == "tiktok":
        direction = preset["tiktok_direction"] + "\n" + direction.strip()
    style = profile["style"] + "\n" + profile["channel_style"]
    if direction.strip():
        style += "\n이번 편 연출: " + direction.strip()
    return style


def synthesize(text, *, video_format="shorts", direction="", style=None):
    text = narration_text(text)
    key = (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "").strip()
    if not key:
        raise ValueError("실행 환경에 GEMINI_API_KEY를 설정하세요.")

    preset = json.loads(PRESET_PATH.read_text(encoding="utf-8"))
    style = style_for(preset, video_format, direction, style=style)
    payload = {
        "model": preset["model"],
        "store": False,
        "input": [{"type": "user_input", "content": [{
            "type": "text",
            "text": text,
            "annotations": [{"type": "speech_metadata", "style": style}],
        }]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": preset["voice"]}]},
    }
    request = urllib.request.Request(
        ENDPOINT, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.load(response)
    except urllib.error.HTTPError as error:
        hints = {
            400: "대본과 API 요청 형식을 확인하세요.",
            401: "Gemini API 키를 확인하세요.",
            403: "Gemini API 키와 프로젝트의 모델 접근 권한을 확인하세요.",
            404: "Gemini API 프로젝트에서 모델을 사용할 수 있는지 확인하세요.",
            429: "Gemini API 사용량 한도를 확인하세요.",
        }
        hint = hints.get(error.code, "Gemini API 상태를 확인한 뒤 다시 실행하세요.")
        raise ValueError(f"내레이션 생성 실패 (HTTP {error.code}). {hint}") from error
    except (urllib.error.URLError, TimeoutError) as error:
        raise ValueError("Gemini API 응답을 받지 못했습니다. 네트워크 연결을 확인하세요.") from error

    if result.get("status") not in (None, "completed"):
        raise ValueError("Gemini가 내레이션 생성을 완료하지 못했습니다.")
    audio_parts = [
        part["data"]
        for step in result.get("steps", []) if step.get("type") == "model_output"
        for part in step.get("content", []) if part.get("type") == "audio" and part.get("data")
    ]
    if not audio_parts:
        raise ValueError("Gemini 응답에 생성된 음성이 없습니다.")
    try:
        audio = base64.b64decode(audio_parts[-1], validate=True)
    except (binascii.Error, ValueError) as error:
        raise ValueError("Gemini 응답의 오디오 데이터를 읽을 수 없습니다.") from error
    return audio, wav_duration(audio)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path, help="실제로 읽을 UTF-8 텍스트 대본")
    parser.add_argument("output", type=Path, help="저장할 새 WAV 파일")
    parser.add_argument("--format", choices=("shorts", "tiktok", "long"), default="shorts")
    parser.add_argument("--style", choices=("handdrawn",), help="쇼츠 선택 스타일 · 손그림")
    parser.add_argument("--direction", default="", help="이번 편 추가 연출")
    args = parser.parse_args()
    try:
        if args.output.suffix.lower() != ".wav":
            raise ValueError("출력 파일 이름의 확장자는 .wav여야 합니다.")
        if args.output.exists():
            raise FileExistsError(f"출력 파일이 이미 있습니다: {args.output}")
        audio, duration = synthesize(args.script.read_text(encoding="utf-8-sig"),
                                     video_format=args.format, direction=args.direction, style=args.style)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("xb") as target:
            target.write(audio)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"{args.output} ({duration:.2f}초)")


if __name__ == "__main__":
    main()
