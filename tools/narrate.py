"""이 채널의 낭독문을 비공개 Leda 워크플로로 보내고 결과를 받는다."""
import argparse
import json
import sys
from pathlib import Path
import re
import subprocess
import tempfile
import wave

REPO = "jeongminhui/leda-voice-automation"
CHANNEL = "요즘왜떠"
PRESET_PATH = Path(__file__).resolve().parents[1] / "기획" / "새쇼츠" / "leda.json"
# leda-voice-automation 워크플로의 voice 선택지와 같은 순서·표기다.
VOICES = ("Leda", "Zephyr", "Aoede", "Autonoe", "Kore", "Puck", "Fenrir", "Orus", "Charon")


# 숫자 전체 또는 지정한 단어만 바꾼다. 원고·자막에는 적용하지 않는다.
PRONUNCIATION = (
    (re.compile(r"(?<![\w.,])9[ \t]*센트(?!럴)"), "구 센트"),
    (re.compile(r"(?<![가-힣])중화권과[ \t]+나란히"), "중화권과, 나란히"),
    (re.compile(r"(?<![가-힣])한국갤럽(?=이|은|의|에서|\W|$)"), "한국 갤럽"),
)


def spoken_script(text):
    for pattern, replacement in PRONUNCIATION:
        text = pattern.sub(replacement, text)
    return text


def read_script(path):
    text = path.read_text(encoding="utf-8-sig").strip()
    if path.suffix.lower() == ".md":
        sections = re.split(r"(?m)^#{1,6}[ \t]+", text)[1:]
        parts = [section.partition("\n")[2] for section in sections
                 if re.search(r"AI 내레이션 입력 문장|TTS 복사용", section.partition("\n")[0])]
        if len(parts) != 1:
            raise ValueError("낭독 대본 영역을 하나만 지정하거나 낭독문을 .txt로 저장하세요.")
        body = parts[0].strip()
        blocks = re.findall(r"(?ms)^```(?:text|txt)?[ \t]*\n(.*?)^```[ \t]*$", body)
        if "```" in body:
            if len(blocks) != 1 or body.count("```") != 2:
                raise ValueError("낭독 대본 코드 블록을 확인하세요.")
            text = blocks[0].strip()
        else:
            paragraphs = re.split(r"\n[ \t]*\n", body)
            text = paragraphs[0].strip()
            if any(p.strip() and not p.strip().startswith((">", "---")) for p in paragraphs[1:]):
                raise ValueError("여러 문단은 낭독문만 .txt에 넣어 주세요.")
            if re.search(r"(?m)^\s*(?:[>|*#`-]|\d+[.)] )", text):
                raise ValueError("낭독문만 .txt에 넣어 주세요.")
    elif path.suffix.lower() != ".txt":
        raise ValueError("UTF-8 .txt 또는 .md 파일을 지정하세요.")
    if not text:
        raise ValueError("낭독문이 비어 있습니다.")
    return text


def report_pace(script, duration):
    count = len(re.findall("[가-힣]", script))
    if not count or count != sum(c.isalnum() for c in script):
        print("숫자와 영문을 한글 발음으로 풀어 쓰면 속도를 계산할 수 있습니다.")
        return
    print(f"쉼 포함 약 {count / duration:.2f}음절/초 (측정값; 속도는 참고 영상·정보량·미리듣기로 결정)")


def run(script, direction, preview, output, *, video_format="shorts", style=None, voice=None):
    if style is not None:
        if style != "handdrawn" or video_format != "shorts":
            raise ValueError("손그림 스타일은 shorts에서만 선택할 수 있습니다.")
        profile = json.loads((PRESET_PATH.parent / "손그림" / "profile.json").read_text(encoding="utf-8"))
        direction = (profile["direction"] + "\n" + direction.strip()).strip()
    # 원격 워크플로의 형식은 shorts와 long이다. 틱톡은 쇼츠의 목소리에 틱톡 전용 연출을 더한다.
    remote_format = video_format
    if video_format == "tiktok":
        remote_format = "shorts"
        preset = json.loads(PRESET_PATH.read_text(encoding="utf-8"))
        direction = (preset["tiktok_direction"] + "\n" + direction.strip()).strip()
    inputs = dict(channel=CHANNEL, format=remote_format, script=spoken_script(script),
                  direction=direction, preview=preview)
    if voice is not None and str(voice).strip():
        name = str(voice).strip()
        matched = next((candidate for candidate in VOICES if candidate.lower() == name.lower()), None)
        if matched is None:
            raise ValueError(f"지원하지 않는 목소리입니다: {name} (사용 가능: {', '.join(VOICES)})")
        inputs["voice"] = matched
    result = subprocess.run(
        ["gh", "api", f"repos/{REPO}/actions/workflows/channel-narration.yml/dispatches",
         "-H", "X-GitHub-Api-Version: 2026-03-10", "--input", "-"],
        input=json.dumps(dict(ref="main", inputs=inputs)).encode(), stdout=subprocess.PIPE, check=True)
    job = json.loads(result.stdout)
    print(job["html_url"], flush=True)
    run_id = str(job["workflow_run_id"])
    subprocess.run(["gh", "run", "watch", run_id, "-R", REPO, "--exit-status", "--compact"], check=True)
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(["gh", "run", "download", run_id, "-R", REPO, "-n", "leda", "-D", folder], check=True)
        if preview:
            print((Path(folder) / "settings.json").read_text(encoding="utf-8"))
            return
        audio = Path(folder) / "narration.wav"
        with wave.open(str(audio), "rb") as wav:
            duration = wav.getnframes() / wav.getframerate()
        if duration <= 0:
            raise ValueError("내레이션 WAV가 비어 있습니다.")
        data = audio.read_bytes()
        with output.open("xb") as target:
            target.write(data)
        print(f"{output} ({duration:.2f}초)")
        if remote_format == "shorts":
            report_pace(script, duration)
        if video_format == "tiktok":
            print("틱톡 해설형 완성본 목표 65~90초. 녹음에 맞춰 컷을 정하고 최종 MP4를 검사하세요.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path)
    parser.add_argument("output", type=Path, nargs="?")
    parser.add_argument("--format", choices=("shorts", "tiktok", "long"), default=None,
                        help="쇼츠(기본), 틱톡 1분 이상 해설형 또는 롱폼")
    parser.add_argument("--style", choices=("handdrawn",), help="기존 쇼츠 선택 스타일 · 손그림")
    parser.add_argument("--style-lock", type=Path, help="새 편의 고정 스타일 JSON")
    parser.add_argument("--act", type=int, help="롱폼 연출표에서 녹음할 막 번호")
    parser.add_argument("--direction", default="", help="이번 편 추가 연출")
    parser.add_argument("--voice", choices=VOICES, help="Gemini TTS 목소리 (미지정 시 기본 Leda)")
    parser.add_argument("--preview", action="store_true", help="GitHub에서 설정만 확인 (합성 생략)")
    args = parser.parse_args()
    try:
        if args.script.suffix.lower() == ".json":
            if __package__:
                from . import story_v1 as story
                from .style_profile import for_story
            else:
                import story_v1 as story
                from style_profile import for_story
            plan = story.read(args.script)
            if args.format and args.format != plan["format"]:
                parser.error("형식이 연출표와 다릅니다.")
            args.format = plan["format"]
            if args.act is not None and args.format != "long":
                parser.error("막 단위 낭독은 롱폼에만 씁니다.")
            profile = for_story(plan, args.script, args.style_lock)
            if profile is not None:
                if args.style is not None:
                    parser.error("스타일 잠금과 기존 --style 옵션을 함께 쓸 수 없습니다.")
                if profile["id"] == "character-ink@1" and args.format == "shorts":
                    args.style = "handdrawn"
            elif args.format == "shorts" and plan["style"] == "손그림":
                args.style = "handdrawn"
            elif args.style:
                parser.error("손그림 쇼츠 연출표를 지정하세요.")
            if args.format == "shorts":
                checker = Path(__file__).resolve().parents[1] / "기획" / "대본검사.py"
                subprocess.run([sys.executable, "-B", str(checker), str(args.script)])
            text, direction = story.voice(plan, args.act)
            if profile is not None and "production" in profile:
                preset = profile["production"]["voice"][args.format]
                # Only character profiles keep the optional cast-specific delivery notes.
                direction = (preset + " " + direction).strip() if profile["id"].startswith("character-ink@") else preset
            elif profile is not None and "voice_direction" in profile:
                direction = profile["voice_direction"]
            args.direction = (direction + " " + args.direction).strip()
        else:
            if __package__:
                from .style_profile import requires_lock
            else:
                from style_profile import requires_lock
            if (args.style_lock is not None or args.script.with_name("style-lock.json").exists()
                    or requires_lock(args.script)):
                parser.error("편별 스타일 잠금은 연출표 JSON과 함께 사용하세요.")
            if args.act is not None:
                parser.error("--act에는 롱폼 연출표가 필요합니다.")
            args.format = args.format or "shorts"
            text = read_script(args.script)
        if args.preview:
            if args.output:
                parser.error("미리보기에서는 WAV 경로를 생략하세요.")
        else:
            if not args.output or args.output.suffix.lower() != ".wav":
                parser.error("새 WAV 파일 경로를 지정하세요.")
            if args.output.exists():
                parser.error(f"파일이 이미 있습니다: {args.output}")
            args.output.parent.mkdir(parents=True, exist_ok=True)
        run(text, args.direction, args.preview, args.output, video_format=args.format, style=args.style,
            voice=args.voice)
    except (ValueError, OSError, wave.Error, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

