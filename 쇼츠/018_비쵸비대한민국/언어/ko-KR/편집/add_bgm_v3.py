"""Keep the approved v1 video and original audio timing; add licensed BGM only.

The final MP4 copies the original video packets without rendering.
Original audio is decoded intact; only music and final mix gain are applied.
Music, isolated beds and the mixed WAV remain in ignored render cache.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from audio_mix_v2 import measure, normalize, run

HERE = Path(__file__).resolve().parent
RATE = 48000

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def video_packet_hash(path):
    result = run(['ffmpeg', '-v', 'error', '-i', str(path), '-map', '0:v:0',
                  '-c:v', 'copy', '-f', 'hash', '-hash', 'sha256', '-'],
                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return result.stdout.decode().strip().split('=')[-1]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--music', type=Path, required=True)
    p.add_argument('--music-source', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    if a.output.exists():
        p.error('Choose a new output path; existing videos are preserved.')
    probe = json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format',
                           '-of', 'json', str(a.source)], stdout=subprocess.PIPE).stdout)
    duration = float(probe['format']['duration'])
    work = HERE/'v3/work'; work.mkdir(parents=True, exist_ok=True)
    original = work/'original_audio.wav'
    run(['ffmpeg','-v','error','-y','-i',str(a.source),'-map','0:a:0',
         '-ar',str(RATE),'-ac','2','-c:a','pcm_f32le',str(original)])
    original_stats = measure(original)
    music_clip = work/'music_clip.wav'
    run(['ffmpeg','-v','error','-y','-i',str(a.music),'-t',str(duration),'-af',
         f'afade=t=in:st=0:d=0.08,afade=t=out:st={duration-.4}:d=0.4',
         '-ar',str(RATE),'-ac','2','-c:a','pcm_s16le',str(music_clip)])
    music_norm = work/'music_normalized.wav'
    normalize(music_clip, music_norm, -23.3)
    music_ducked = work/'music_ducked.wav'
    run(['ffmpeg','-v','error','-y','-i',str(music_norm),'-i',str(original),
         '-filter_complex','[0:a][1:a]sidechaincompress=threshold=0.1:ratio=2:attack=20:release=220:makeup=1[bed]',
         '-map','[bed]','-t',str(duration),'-ar',str(RATE),'-c:a','pcm_s16le',str(music_ducked)])
    bed = work/'music_bed.wav'
    bed_stats = normalize(music_ducked, bed, -23.3)
    premix = work/'premix.wav'
    run(['ffmpeg','-v','error','-y','-i',str(original),'-i',str(bed),
         '-filter_complex','[0:a][1:a]amix=inputs=2:duration=first:normalize=0[mix]',
         '-map','[mix]','-t',str(duration),'-ar',str(RATE),'-ac','2','-c:a','pcm_s16le',str(premix)])
    final = work/'Bichobi_final_mix_v3.wav'
    mix_stats = normalize(premix, final, -14)
    premix_stats = measure(premix)
    gain = float(mix_stats['input_i'])-float(premix_stats['input_i'])
    a.output.parent.mkdir(parents=True, exist_ok=True)
    run(['ffmpeg','-v','error','-i',str(a.source),'-i',str(final),
         '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k',
         '-ar',str(RATE),'-t',str(duration),'-movflags','+faststart',str(a.output)])
    source_hash, final_hash = video_packet_hash(a.source), video_packet_hash(a.output)
    if source_hash != final_hash:
        raise RuntimeError('Video packet hashes changed.')
    run(['ffmpeg','-v','error','-i',str(a.output),'-f','null','-'],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    metadata = {
        'version':'v3', 'source_version':'v1', 'source_video_id':'XNAncuFNiKc',
        'source_file':a.source.name,'source_sha256':sha(a.source),
        'output_file':a.output.name,'output_sha256':sha(a.output),'output_size_bytes':a.output.stat().st_size,
        'duration_seconds':duration,'video_stream_copy':True,'video_packets_identical':True,
        'source_video_packet_sha256':source_hash,'output_video_packet_sha256':final_hash,
        'narration_source':'Original v1 MP4 audio, decoded intact',
        'tempo_operations':0,'new_narration_generated':False,'script_changed':False,
        'audio_time_shift_seconds':0,'original_audio_sha256':sha(original),
        'original_audio_measurement':original_stats,'music_bed_measurement':bed_stats,
        'final_mix_measurement':mix_stats,'final_aac_measurement':measure(a.output),
        'estimated_final_original_audio_lufs':round(float(original_stats['input_i'])+gain,2),
        'estimated_final_music_lufs':round(float(bed_stats['input_i'])+gain,2),
        'music_source_record':'../../../공통/music_source_v3.json','music_sha256':sha(a.music),
        'music_start_seconds':0,'music_end_seconds':duration,
        'ducking':{'threshold':0.1,'ratio':2,'attack_ms':20,'release_ms':220},
        'fade_in_seconds':0.08,'fade_out_seconds':0.4,
        'full_decode_pass':True,'direct_listening_supported':False,
        'music_and_intermediate_audio_cache_only':True,
    }
    outmeta = HERE.parent/'게시/qa_v3.json'
    outmeta.write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(metadata,ensure_ascii=False))

if __name__ == '__main__':
    main()
