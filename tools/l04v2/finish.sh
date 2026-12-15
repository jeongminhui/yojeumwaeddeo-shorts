set -eu
python - <<'PY'
from plan import *
open('concat.txt','w').writelines("file 'parts/%s.mp4'\n"%j['name'] for j in shots)
PY
ffmpeg -loglevel error -f concat -safe 0 -i concat.txt -c copy -y silent.mp4
ffmpeg -loglevel error -i silent.mp4 -i mix.wav -map 0:v -map 1:a -af "volume=${GAIN:-0}dB,alimiter=limit=0.832:attack=5:release=60:level=false:latency=true" -c:v copy -c:a aac -b:a 192k -movflags +faststart -y L04_ko-KR_v2.mp4
ffmpeg -hide_banner -i L04_ko-KR_v2.mp4 -af 'ebur128=peak=true' -vn -f null - 2>ebur.log
tail -13 ebur.log
