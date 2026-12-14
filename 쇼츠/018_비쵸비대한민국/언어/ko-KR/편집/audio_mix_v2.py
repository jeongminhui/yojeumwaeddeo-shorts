"""Mix a new 1.1x Leda narration with a licensed instrumental music bed.

The original music and isolated bed stay in the ignored working directory.
The dry narration, recipe and final video are versioned artifacts.
The intermediate full mix stays in the render cache with the licensed music.
This mixer never changes the narration playback speed.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
RATE = 48000

def run(args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)

def measure(path):
    r = run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(path), '-af',
             'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return json.loads(re.findall(r'\{[^{}]*\}', r.stderr.decode(), re.S)[-1])

def normalize(src, dst, target):
    r = run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(src), '-af',
             f'loudnorm=I={target}:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    m = json.loads(re.findall(r'\{[^{}]*\}', r.stderr.decode(), re.S)[-1])
    filt = (f'loudnorm=I={target}:TP=-1.5:LRA=9:linear=true:'
            f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
            f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
            f"offset={m['target_offset']}")
    run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-af', filt,
         '-ar', str(RATE), '-c:a', 'pcm_s16le', str(dst)])
    return measure(dst)

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--voice', required=True, type=Path)
    p.add_argument('--music', required=True, type=Path)
    p.add_argument('--music-source', required=True, type=Path)
    p.add_argument('--timeline', type=Path, default=HERE/'v2/timeline.json')
    p.add_argument('--music-start', type=float, default=0.0)
    p.add_argument('--bed-lufs', type=float, default=-23.3)
    p.add_argument('--video', type=Path)
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    timeline = json.loads(a.timeline.read_text())
    duration = float(timeline['duration'])
    music_info = json.loads(a.music_source.read_text())
    work = HERE/'v2/work/audio'; work.mkdir(parents=True, exist_ok=True)
    voice = work/'voice_normalized.wav'
    voice_stats = normalize(a.voice, voice, -13)
    music_clip = work/'music_clip.wav'
    fade_start = max(0, duration-.32)
    run(['ffmpeg', '-v', 'error', '-y', '-stream_loop', '-1', '-ss', str(a.music_start),
         '-i', str(a.music), '-t', str(duration), '-af',
         f'afade=t=in:st=0:d=0.07,afade=t=out:st={fade_start}:d=0.32',
         '-ar', str(RATE), '-ac', '2', '-c:a', 'pcm_s16le', str(music_clip)])
    music_norm = work/'music_normalized.wav'
    normalize(music_clip, music_norm, -21.6)
    music_ducked = work/'music_ducked.wav'
    filters = ('[0:a]volume=-3dB[bed];[1:a]apad[sc];'
               '[bed][sc]sidechaincompress=threshold=0.1:ratio=2:attack=20:release=220:makeup=1[ducked]')
    run(['ffmpeg', '-v', 'error', '-y', '-i', str(music_norm), '-i', str(voice),
         '-filter_complex', filters, '-map', '[ducked]', '-t', str(duration),
         '-ar', str(RATE), '-c:a', 'pcm_s16le', str(music_ducked)])
    bed = work/'music_bed.wav'
    bed_stats = normalize(music_ducked, bed, a.bed_lufs)
    premix = work/'premix.wav'
    run(['ffmpeg', '-v', 'error', '-y', '-i', str(voice), '-i', str(bed),
         '-filter_complex', '[0:a]apad[voice];[voice][1:a]amix=inputs=2:duration=longest:normalize=0[mix]',
         '-map', '[mix]', '-t', str(duration), '-ar', str(RATE), '-ac', '2',
         '-c:a', 'pcm_s16le', str(premix)])
    final = work/'Bichobi_final_mix_v2.wav'
    mix_stats = normalize(premix, final, -14)
    premix_stats = measure(premix)
    applied_gain = float(mix_stats['input_i']) - float(premix_stats['input_i'])
    metadata = {
        'voice_file': a.voice.name, 'voice_sha256': sha256(a.voice),
        'narration_speed_in_mixer': 1.0,
        'narration_speed_note': 'The input voice already contains exactly one atempo=1.1 operation.',
        'music': music_info, 'music_sha256': sha256(a.music),
        'music_start_seconds': a.music_start, 'duration_seconds': duration,
        'music_ducking': {'pre_gain_db': -3, 'threshold': 0.1, 'ratio': 2,
                          'attack_ms': 20, 'release_ms': 220,
                          'post_duck_target_lufs': a.bed_lufs},
        'voice_measurement': voice_stats, 'music_bed_measurement': bed_stats,
        'premix_measurement': premix_stats, 'final_mix_measurement': mix_stats,
        'estimated_final_voice_lufs': round(float(voice_stats['input_i'])+applied_gain, 2),
        'estimated_final_music_lufs': round(float(bed_stats['input_i'])+applied_gain, 2),
        'mix_file': 'v2/work/audio/'+final.name, 'mix_sha256': sha256(final),
        'full_mix_is_render_cache': True,
        'distribution': 'Final video MP4 includes licensed BGM; cache-only music and music-containing intermediate audio are regenerated from the source record.',
        'source_music_and_isolated_bed_committed': False,
    }
    outmeta = a.voice.parent/'audio_mix_v2.json'
    outmeta.write_text(json.dumps(metadata, ensure_ascii=False, indent=2)+'\n')
    if a.video:
        if not a.output:
            p.error('--video requires --output')
        a.output.parent.mkdir(parents=True, exist_ok=True)
        run(['ffmpeg', '-v', 'error', '-y', '-i', str(a.video), '-i', str(final),
             '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac',
             '-b:a', '192k', '-ar', str(RATE), '-t', str(duration),
             '-movflags', '+faststart', str(a.output)])
    print(json.dumps({'mix': str(final), 'metadata': str(outmeta),
                      'duration': duration, 'mix_lufs': mix_stats['input_i'],
                      'music_lufs_estimate': metadata['estimated_final_music_lufs']}))

if __name__ == '__main__':
    main()
