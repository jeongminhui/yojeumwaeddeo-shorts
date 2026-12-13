set -e
function footage() {
ffmpeg -v error -y -ss "$2" -i "$1.mp4" -vf "fps=30,scale=1080:$3:force_original_aspect_ratio=increase,crop=1080:$3,setsar=1,pad=1080:1920:0:$4:black,format=yuv420p" -frames:v "$5" -c:v libx264 -crf 14 -preset veryfast -threads 5 build/"$6".mp4
}
footage 51124 0 960 560 80 a
ffmpeg -v error -y -loop 1 -framerate 30 -i product.jpg -vf 'scale=1080:712:in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,setsar=1,pad=1080:1920:0:526:black,format=yuv420p' -frames:v 112 -c:v libx264 -crf 14 -preset veryfast -threads 5 -color_range tv -colorspace bt709 -color_trc bt709 -color_primaries bt709 build/b.mp4
footage 18264 0 1170 350 225 c
footage 51124 2.75 1170 350 111 d
footage 4269 0 1170 350 147 f
footage 18264 1 1170 350 112 alt
for k in b alt;do
printf "file '%s.mp4'\n" a "$k" c d c2 f > build/list$k.txt
done
footage 51124 1 1170 350 153 c2
for k in b alt;do
ffmpeg -v error -y -f concat -safe 0 -i build/list$k.txt -c copy build/foot$k.mp4
ffprobe -v error -select_streams v -show_entries stream=nb_frames,duration -of csv=p=0 build/foot$k.mp4
done
