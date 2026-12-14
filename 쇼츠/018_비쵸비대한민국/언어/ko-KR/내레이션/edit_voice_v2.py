"""새 Leda 원음에 음높이를 유지한 정확한 1.1배속을 한 번 적용한다."""
import hashlib,json,subprocess,wave
from pathlib import Path

ROOT=Path(__file__).resolve().parent
SRC=ROOT/'Bichobi_Leda_raw_v2.wav'
OUT=ROOT/'Bichobi_Leda_1p1_v2.wav'
SPEED=1.1

with wave.open(str(SRC),'rb') as audio:
    source_duration=audio.getnframes()/audio.getframerate()
    source_rate=audio.getframerate()
    source_channels=audio.getnchannels()

# 앞뒤에 제거할 긴 무음이 없어 모든 원본 샘플과 내부 호흡을 보존한다.
# 첫 실행은 음량 측정만 한다. 최종 출력도 원본에서 직접 시작하므로 배속이 겹치지 않는다.
tempo='atempo=1.1'
measure=subprocess.run([
    'ffmpeg','-hide_banner','-i',str(SRC),'-af',
    tempo+',loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json',
    '-f','null','-'],capture_output=True,text=True,check=True)
stats=json.loads(measure.stderr[measure.stderr.rfind('{'):measure.stderr.rfind('}')+1])
normalization='loudnorm=I=-16:TP=-1.5:LRA=9:measured_I='+stats['input_i']+':measured_TP='+stats['input_tp']+':measured_LRA='+stats['input_lra']+':measured_thresh='+stats['input_thresh']+':offset='+stats['target_offset']+':linear=true'
audio_filter=tempo+','+normalization
subprocess.run([
    'ffmpeg','-v','error','-y','-i',str(SRC),'-af',audio_filter,
    '-ar','24000','-ac','1','-c:a','pcm_s16le',str(OUT)],check=True)
with wave.open(str(OUT),'rb') as audio:
    duration=audio.getnframes()/audio.getframerate()
report={
    'source_file':SRC.name,'output_file':OUT.name,
    'source_duration_seconds':source_duration,
    'output_duration_seconds':duration,
    'tempo_factor':SPEED,'tempo_applications':1,'pitch_preserved':True,
    'trim_start_seconds':0,'trim_end_seconds':0,
    'interior_silence_removed_seconds':0,
    'source_sample_rate':source_rate,'source_channels':source_channels,
    'output_sample_rate':24000,'output_channels':1,
    'loudness_target_lufs':-16,'true_peak_target_dbtp':-1.5,
    'audio_filter':audio_filter,
    'source_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),
    'output_sha256':hashlib.sha256(OUT.read_bytes()).hexdigest(),
    'loudnorm_first_pass':stats
}
(ROOT/'audio_edit_v2.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
