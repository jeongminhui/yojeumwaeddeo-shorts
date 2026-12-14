"""이 채널의 낭독문을 비공개 Leda 워크플로로 보내고 결과를 받는다."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile
import wave

REPO = "jeongminhui/leda-voice-automation"
CHANNEL = "요즘왜떠"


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


def direction_for(fmt, extra):
    if fmt == "long":
        return extra
    path = Path(__file__).resolve().parents[1] / "기획" / "새쇼츠" / "leda.json"
    preset = json.loads(path.read_text(encoding="utf-8"))
    return "\n".join(filter(None, ["쇼츠에서는 다음 속도와 종결 지시를 우선합니다.",
                                     preset["style"], preset["channel_style"], extra.strip()]))


def run(script, direction, preview, output):
    inputs = dict(channel=CHANNEL, script=script, direction=direction, preview=preview)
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
        data = audio.read_bytes()
        with output.open("xb") as target:
            target.write(data)
        print(f"{output} ({duration:.2f}초)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path)
    parser.add_argument("output", type=Path, nargs="?")
    parser.add_argument("--format", choices=("shorts", "long"), default="shorts",
                        help="쇼츠 전용 리듬(기본) 또는 기존 롱폼 연출")
    parser.add_argument("--direction", default="", help="이번 편 추가 연출")
    parser.add_argument("--preview", action="store_true", help="GitHub에서 설정만 확인 (합성 생략)")
    args = parser.parse_args()
    try:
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
        run(text, direction_for(args.format, args.direction), args.preview, args.output)
    except (ValueError, OSError, wave.Error, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
