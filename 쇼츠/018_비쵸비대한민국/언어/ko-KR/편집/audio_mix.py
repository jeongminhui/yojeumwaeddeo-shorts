"""비쵸비 v1의 직접 만든 저음량 리듬·효과음과 Leda를 믹싱한다.

외부 음악/효과음 샘플은 사용하지 않는다. 고정 시드와 수식으로 재현한다.
사용 예: python audio_mix.py --voice ../내레이션/Bichobi_Leda_v1.wav
"""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path
import re
import subprocess
import wave
import numpy as np

HERE = Path(__file__).resolve().parent
RATE = 48000

def run(args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)

def write_wav(path, samples):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(2 if samples.ndim == 2 else 1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(samples, -1, 1) * 32767).astype('<i2').tobytes())

def place(dst, sample, at, gain=1.0):
    i = max(0, round(at * RATE))
    end = min(len(dst), i + len(sample))
    if end > i:
        dst[i:end] += sample[:end-i] * gain

def pluck(freq, length=.18):
    t = np.arange(round(length*RATE)) / RATE
    env = (1-np.exp(-t*1500)) * np.exp(-t*28)
    return env * (np.sin(2*np.pi*freq*t) + .19*np.sin(2*np.pi*freq*2*t))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--voice', type=Path, required=True)
    p.add_argument('--timeline', type=Path, default=HERE/'v1/timeline.json')
    p.add_argument('--video', type=Path)
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    timeline = json.loads(a.timeline.read_text())
    duration = float(timeline['duration'])
    n = math.ceil(duration * RATE)
    raw = run(['ffmpeg','-v','error','-i',str(a.voice),'-ac','1','-ar',str(RATE),
               '-f','f32le','pipe:1'], stdout=subprocess.PIPE).stdout
    voice = np.frombuffer(raw, dtype='<f4').copy()
    if len(voice) > n:
        raise ValueError('타임라인이 내레이션보다 짧습니다. 말끝을 보존하도록 먼저 수정하세요.')
    voice = np.pad(voice, (0, n-len(voice)))
    bed = np.zeros(n, dtype=np.float64)
    rng = np.random.default_rng(180014)

    # 쉼을 채우는 작은 펄스. 특정 기존 곡이나 녹음을 참고하지 않은 단순한 원음이다.
    notes = [293.6648, 369.9944, 440.0, 369.9944, 293.6648, 440.0, 493.8833, 369.9944]
    for k, at in enumerate(np.arange(.18, max(.18, duration-.65), .66)):
        place(bed, pluck(notes[k % len(notes)], .22), float(at), .010)

    # 화면이 의미를 바꿀 때만 부드러운 클릭·짧은 스윕을 넣는다.
    for scene in timeline['scenes'][1:]:
        at = float(scene['start'])
        length = .11
        t = np.arange(round(length*RATE))/RATE
        noise = rng.normal(0, 1, len(t))
        smooth = np.convolve(noise, np.ones(11)/11, mode='same')
        swish = smooth*np.sin(np.pi*t/length)**2
        place(bed, swish, max(0, at-.04), .025)
        f = 880 if scene['id'] in ('reveal','exports') else 659.255
        place(bed, pluck(f, .15), at+.025, .021)

    # 마지막 결론에서는 리듬을 낮춰 말끝이 선명하게 남도록 한다.
    ending = next(s['start'] for s in timeline['scenes'] if s['id']=='ending')
    bed[round(ending*RATE):] *= .45
    fade = min(round(.24*RATE), n)
    bed[-fade:] *= np.linspace(1,0,fade)
    stems = a.voice.parent
    bed_path = stems/'Bichobi_original_sound_v1.wav'
    write_wav(bed_path, bed)
    # 내레이션은 중앙, 낮은 음량의 사운드만 미세하게 넓힌다.
    delay = round(.007*RATE)
    right = np.concatenate([np.zeros(delay), bed[:-delay]])
    mix = np.column_stack([voice+bed, voice+right])
    work = HERE/'v1/work'; work.mkdir(exist_ok=True,parents=True)
    premix = work/'audio_premix.wav'
    write_wav(premix, mix)
    final = stems/'Bichobi_final_mix_v1.wav'
    stats = run(['ffmpeg','-hide_banner','-nostats','-i',str(premix),'-af',
                 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json','-f','null','-'],
                stdout=subprocess.PIPE,stderr=subprocess.PIPE).stderr.decode()
    data = json.loads(re.findall(r'\{[^{}]*\}',stats,re.S)[-1])
    filt = ('loudnorm=I=-14:TP=-1.5:LRA=9:linear=false:'
            f"measured_I={data['input_i']}:measured_TP={data['input_tp']}:"
            f"measured_LRA={data['input_lra']}:measured_thresh={data['input_thresh']}:"
            f"offset={data['target_offset']}")
    run(['ffmpeg','-v','error','-y','-i',str(premix),'-af',filt,'-ar',str(RATE),
         '-c:a','pcm_s16le',str(final)])
    (stems/'audio_mix_v1.json').write_text(json.dumps({
        'voice_file':a.voice.name, 'timeline':'../편집/v1/timeline.json',
        'sound_file':bed_path.name,'mix_file':final.name,
        'duration':duration,'sample_rate':RATE,'target_lufs':-14,'target_true_peak_db':-1.5,
        'music_and_sfx':'Original deterministic synthesis; seed=180014; no third-party samples',
        'premix_measurement':data
    },ensure_ascii=False,indent=2)+'\n')
    if a.video:
        if not a.output:
            p.error('--video에는 --output을 함께 지정하세요.')
        a.output.parent.mkdir(parents=True,exist_ok=True)
        run(['ffmpeg','-v','error','-y','-i',str(a.video),'-i',str(final),
             '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k',
             '-ar',str(RATE),'-movflags','+faststart','-t',str(duration),str(a.output)])
    print(json.dumps({'mix':str(final),'duration':duration,'video':str(a.output) if a.output else None}))

if __name__ == '__main__':
    main()
