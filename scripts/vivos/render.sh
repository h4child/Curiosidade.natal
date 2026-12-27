#!/bin/bash
# render.sh episode duration q parts parallel -> out/<ep>/p00.mp4...  (skips finished parts)
cd "$(dirname "$(readlink -f "$0")")/../.."; ep=$1; mkdir -p out/$ep; export ep q="$3"
F=$(python3 -c "import math;print(round($2*30))")
for i in $(seq 0 $(($4-1))); do echo "$i $((F*i/$4)) $((F*(i+1)/$4))"; done | xargs -P $5 -L1 bash -c 'i=$(printf %02d $0); o=out/$ep/p$i; [ -f $o.mp4 ] && exit 0; t0=$(python3 -c "print($1/30)"); t1=$(python3 -c "print($2/30)"); for k in 1 2; do node tools/render.mjs episodes/$ep/index.html --q "$q" --out $o.tmp.mp4 --t0 $t0 --t1 $t1 > $o.log 2>&1 && mv $o.tmp.mp4 $o.mp4 && break; done'
echo done; ls out/$ep
