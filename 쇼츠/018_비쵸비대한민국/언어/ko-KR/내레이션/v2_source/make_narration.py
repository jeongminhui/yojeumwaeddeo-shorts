"""한국어 낭독 대본을 채널에 맞는 Leda 음성으로 합성해 WAV로 저장한다."""
import argparse
import base64
import binascii
import io
import json
import os
from pathlib import Path
import re
import urllib.error
import urllib.request
import wave


ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions"
PRESET_PATH = Path(__file__).with_name("leda.json")
CHANNELS_PATH = Path(__file__).with_name("channels.json")
SHORTS_PATH = Path(__file__).with_name("shorts.json")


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


def settings(text, channel=None, direction="", *, video_format="shorts"):
    text = narration_text(text)
    if video_format not in ("shorts", "long"):
        raise ValueError("영상 형식은 shorts 또는 long을 사용하세요.")
    preset = json.loads(PRESET_PATH.read_text(encoding="utf-8"))
    reference = preset["reference"]
    style = preset["style"]
    if channel is not None:
        channels = json.loads(CHANNELS_PATH.read_text(encoding="utf-8"))
        if channel not in channels:
            raise ValueError(f"지원하지 않는 채널입니다: {channel}")
        style += "\n" + channels[channel]
        if video_format == "shorts":
            # 전용 연출 전체를 사용해 롱폼의 말끝·속도 지시가 섞이지 않게 한다.
            shorts = json.loads(SHORTS_PATH.read_text(encoding="utf-8"))
            style = shorts.get(channel, style)
    elif text == reference["script"]:
        style = reference["style"]
    if direction.strip():
        style += "\n이번 편 연출: " + direction.strip()
    return dict(channel=channel, video_format=video_format, model=preset["model"], voice=preset["voice"],
                style=style, script=text)


def synthesize(text, channel=None, direction="", *, video_format="shorts"):
    return synthesize_settings(settings(text, channel, direction, video_format=video_format))


def pace_note(config, duration):
    if config["channel"] != "요즘왜떠" or config["video_format"] != "shorts":
        return ""
    text = config["script"]
    count = len(re.findall("[가-힣]", text))
    if not count or count != sum(c.isalnum() for c in text):
        return "숫자와 영문을 한글 발음으로 풀어 쓰면 속도를 계산할 수 있습니다."
    return f"쉼 포함 약 {count / duration:.2f}음절/초 (쇼츠 목표 약 6음절/초)"


def synthesize_settings(preset):
    key = (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "").strip()
    if not key:
        raise ValueError("실행 환경에 GEMINI_API_KEY를 설정하세요.")

    payload = {
        "model": preset["model"],
        "store": False,
        "input": [{"type": "user_input", "content": [{
            "type": "text",
            "text": preset["script"],
            "annotations": [{"type": "speech_metadata", "style": preset["style"]}],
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
    parser.add_argument("output", type=Path, nargs="?", help="저장할 새 WAV 파일")
    parser.add_argument("--channel", help="요즘왜떠 또는 사기전에봐")
    parser.add_argument("--format", choices=("shorts", "long"), default="shorts",
                        help="요즘왜떠 쇼츠(기본) 또는 롱폼")
    parser.add_argument("--direction", default="", help="이번 편에만 적용할 연출")
    parser.add_argument("--preview", action="store_true", help="합성 없이 설정과 낭독문만 출력")
    args = parser.parse_args()
    try:
        config = settings(args.script.read_text(encoding="utf-8-sig"), args.channel,
                          args.direction, video_format=args.format)
        if args.preview:
            if args.output:
                raise ValueError("미리보기에서는 WAV 경로를 생략하세요.")
            print(json.dumps(config, ensure_ascii=False, indent=2))
            return
        if not args.output:
            raise ValueError("저장할 WAV 경로를 지정하세요.")
        if args.output.suffix.lower() != ".wav":
            raise ValueError("출력 파일 이름의 확장자는 .wav여야 합니다.")
        if args.output.exists():
            raise FileExistsError(f"출력 파일이 이미 있습니다: {args.output}")
        audio, duration = synthesize_settings(config)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("xb") as target:
            target.write(audio)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"{args.output} ({duration:.2f}초)")
    note = pace_note(config, duration)
    if note:
        print(note)


if __name__ == "__main__":
    main()
