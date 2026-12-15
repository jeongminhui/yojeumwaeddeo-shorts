"""Generate the four editable Korean takes for the revised ending."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from supertonic import TTS

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("model_dir", type=Path)
parser.add_argument("output_dir", type=Path)
parser.add_argument("--voice", default="F2")
args = parser.parse_args()

episode = Path(__file__).resolve().parent.parent
script = episode / "언어/ko-KR/대본/ending.json"
lines = json.loads(script.read_text(encoding="utf-8"))
engine = TTS(model="supertonic-3", model_dir=args.model_dir, auto_download=False,
             intra_op_num_threads=4)
style = engine.get_voice_style(args.voice)
args.output_dir.mkdir(parents=True, exist_ok=True)
for i, line in enumerate(lines, start=1):
    np.random.seed(85 + i)
    spoken = line["ko"].replace("‘", "").replace("’", "")
    audio, seconds = engine.synthesize(spoken, style, speed=1.02, total_steps=12, lang="ko")
    samples = audio.reshape(-1)[:round(float(seconds[0]) * engine.sample_rate)]
    wavfile.write(args.output_dir / f"line-{i}.wav", engine.sample_rate,
                  np.clip(samples * 32767, -32768, 32767).astype(np.int16))
