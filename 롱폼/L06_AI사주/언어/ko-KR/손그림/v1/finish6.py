"""Mux all five sections and the single stereo master. No resampling of the dialogue."""
from pathlib import Path
import subprocess, os, sys, json, hashlib, re
F=os.getenv('FFMPEG','ffmpeg')
def run(*args):
    c=subprocess.run([F,'-nostdin','-hide_banner','-y',*args],capture_output=True)
    log=c.stderr.decode('utf-8','replace')
    if c.returncode: raise RuntimeError(log[-1200:])
    return log
def sha(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()
movie="L06_saju_ink_v1.mp4"
D=json.loads(Path("timing.json").read_text("utf8"))
assert sum(1 for a,b,c in D['cue'] if 0<=a<b<=D['frames']/12)==153
assert all(b<=D['cue'][i+1][0] for i,(a,b,c) in enumerate(D['cue'][:-1]))
parts=[f'part{i}.mp4' for i in range(5)]
Path('parts.txt').write_text(''.join("file '"+f+"'\n" for f in parts),'ascii')
log=run('-f','concat','-safe','0','-i','parts.txt','-i','mix6.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','144k','-ar','48000','-movflags','+faststart',movie)
assert not re.search('non.monoton|invalid|corrupt',log,re.I),log[-600:]
print(Path(movie).stat().st_size,sha(movie),flush=True)
print('git hash',hashlib.sha1(b'blob '+str(Path(movie).stat().st_size).encode()+b'\0'+Path(movie).read_bytes()).hexdigest(),flush=True)
log=run('-nostats','-xerror','-i',movie,'-vf','freezedetect=n=-55dB:d=1.50','-af','ebur128=peak=true:framelog=verbose','-map','0:v:0','-map','0:a:0','-f','null','-')
for row in log.splitlines():
    if 'Stream #' in row or 'Duration:' in row or 'freeze_' in row: print(row)
print(log[-700:])
assert re.search(r'frame=\s*8480\b',log),'frame count mismatch'
run('-v','error','-i',movie,'-vf','fps=1/11,scale=240:135,tile=5x7','-frames:v','1','-q:v','3','qa6.jpg')
