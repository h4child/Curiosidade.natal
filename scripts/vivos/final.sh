#!/bin/bash
# final.sh ep coverTime -> out/<ep>/video.mp4 capa.jpg
cd "$(dirname "$(readlink -f "$0")")/../.."; o=out/$1; ls $o/p??.mp4 | sed "s#.*/#file '#;s#\$#'#" > $o/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $o/list.txt -i episodes/$1/mix.wav -map 0:v -map 1:a -vf "scale=1080:1920:flags=lanczos,format=yuv420p" -c:v libx264 -preset medium -crf 27 -maxrate 2300k -bufsize 5M -r 30 -c:a aac -b:a 160k -ar 48000 -shortest -movflags +faststart $o/video.mp4
ffmpeg -v error -y -ss $2 -i $o/video.mp4 -frames:v 1 -q:v 2 $o/capa.jpg; ls -la $o/video.mp4 $o/capa.jpg; ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration,nb_frames -of csv=p=0 $o/video.mp4
