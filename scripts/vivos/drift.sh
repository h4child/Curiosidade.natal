#!/bin/bash
# drift.sh ep : camera handheld drift on out/<ep>/video.mp4
cd "$(dirname "$(readlink -f "$0")")/../.."/out/$1
ffmpeg -v error -y -i video.mp4 -vf "scale=1120:1991,crop=1080:1920:x='20+11*sin(t*2.6)+8*sin(t*6.8)':y='35+17*sin(t*2+1)+9*sin(t*5.6)'" -c:v libx264 -preset medium -crf ${CRF:-28} -maxrate ${MR:-2600k} -bufsize 5M -c:a copy -movflags +faststart d.mp4 && mv d.mp4 video.mp4
