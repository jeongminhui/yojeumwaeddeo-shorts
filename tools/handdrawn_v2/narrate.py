"""다음 손그림 편의 Leda 연출. 기본은 로컬에서 입력만 확인한다."""

import argparse
import importlib.util
import json
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]


def backend():
    spec = importlib.util.spec_from_file_location(
        "channel_narrate", TOOLS / "narrate.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def direction(fmt, notes, profile):
    if fmt not in ("shorts", "long"):
        raise ValueError(fmt)
    if not notes.strip():
        raise ValueError("강조할 단어나 행동 직후의 쉼을 한 가지 이상 적어 주세요.")
    if fmt == "shorts":
        base = profile["direction"]
    else:
        base = (
            "Leda. 옆자리 친구에게 흥미로운 이야기를 들려주듯 말한다. "
            "한 편 내내 같은 목소리와 거리감을 유지한다. 인물의 속마음은 작게, 첫 질문은 호기심 있게. "
            "장면이 바뀔 때에는 다음 행동이 들어올 짧은 틈을 둔다. "
            "숫자와 단위를 붙여 읽고 비교 기준에 힘을 준다. 해석은 한 박자 늦춰 부드럽게 말한다. "
            "마지막 한마디는 여운을 두고 짧게 내린다. 대본만 읽고 효과음은 흉내 내지 않는다."
        )
    return base + "\n" + notes.strip()


def plan(mod, script, fmt, notes, output=None):
    text = mod.read_script(script)
    profile = json.loads(
        (mod.PRESET_PATH.parent / "손그림" / "profile.json").read_text("utf-8")
    )
    note = direction(fmt, notes, profile)
    if output is None:
        return {"format": fmt, "direction": note, "script": text}
    if output.suffix.lower() != ".wav" or output.exists():
        raise ValueError("새 버전의 WAV 경로가 필요합니다.")
    output.parent.mkdir(parents=True, exist_ok=True)
    mod.run(text, note, False, output, video_format=fmt, style=None)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("script", type=Path)
    p.add_argument("--format", required=True, choices=["shorts", "long"])
    p.add_argument("--direction", required=True)
    p.add_argument(
        "--dispatch",
        type=Path,
        metavar="NEW.wav",
        help="비공개 합성 요청 및 새 녹음 저장",
    )
    a = p.parse_args()
    result = plan(backend(), a.script, a.format, a.direction, a.dispatch)
    if result:
        print(json.dumps(result, ensure_ascii=False, indent=2))
