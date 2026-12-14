set -e
function encode_video() {
ffmpeg -v error -y -threads 3 -i "build/foot$1.mp4" -threads 3 -framerate 30 -i "build/$2ov/%05d.png" -i build/mix.wav -filter_complex_threads 3 -filter_complex '[0:v][1:v]overlay=shortest=1:format=yuv420,format=yuv420p[out]' -map '[out]' -map 2:a -c:v libx264 -r 30 -fps_mode cfr -crf 16 -preset veryfast -threads 5 -profile:v high -movflags +faststart -c:a aac -b:a 192k -ar 48000 "$3.mp4"
}
encode_video b "" CU_Woni_Leda_v2
encode_video alt alt CU_Woni_Leda_NoPhoto
