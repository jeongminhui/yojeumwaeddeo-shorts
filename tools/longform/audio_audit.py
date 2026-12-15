"""Run on an encoded long-form file. Uses the designated mix profile only."""
import json,math,re,subprocess as sp,sys
from pathlib import Path

def check(media,profile):
 metrics=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,channels,sample_rate,duration','-of','json',str(media)]))
 a=next(s for s in metrics['streams'] if s['codec_type']=='audio')
 v=next(s for s in metrics['streams'] if s['codec_type']=='video')
 out=sp.run(['ffmpeg','-nostats','-hide_banner','-i',str(media),'-vn','-af','ebur128=peak=true','-f','null','-'],stderr=sp.PIPE,text=True,check=True).stderr.split('Summary:')[-1]
 integrated=float(re.search(r'I:\s+([-0-9.inf]+) LUFS',out)[1])
 peak=float(re.search(r'Peak:\s+([-0-9.inf]+)',out)[1])
 passed=(math.isfinite(integrated) and math.isfinite(peak) and
         abs(integrated-profile['target_lufs']) <= profile['tolerance_lu'] and
         peak<=profile['true_peak_ceiling_dbtp'] and
         int(a['sample_rate'])==profile['sample_rate_hz'] and
         int(a['channels'])==profile['channels'] and
         abs(float(v['duration'])-float(a['duration']))<=0.05)
 return dict(passed=passed,lufs=integrated,true_peak_dbtp=peak,channels=int(a['channels']),sample_rate_hz=int(a['sample_rate']))

if __name__=='__main__':
 m=json.loads(Path(__file__).with_name('longform_audio.json').read_text(encoding='utf-8'))
 assert m['format']=='long'
 r=check(sys.argv[1],m['mix']);print(r)
 sys.exit(0 if r['passed'] else 1)
