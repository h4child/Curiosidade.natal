#!/bin/bash
# sheet.sh dir out cols : contact sheet of stills
cd $1; i=0; rm -f /tmp/s*.jpg; for f in $(ls t*.jpg | sort -tt -k2 -n); do cp $f /tmp/s$(printf %02d $i).jpg; i=$((i+1)); done; ffmpeg -v error -y -start_number 0 -i /tmp/s%02d.jpg -vf "scale=300:-1,tile=${3}x$(( (i+$3-1)/$3 ))" -frames:v 1 $2
