#!/usr/bin/env bash
# Uso: scripts/historia/render_partes.sh <episodio> <duracao_em_segundos>
# Renderiza em 4 partes, 2 de cada vez (4 núcleos, sem GPU), com s=.45 (qualidade baixa, muito detalhe).
set -e
ep=$1; d=$2; n=4
cd "$(dirname "$0")/../.."; mkdir -p out/$ep
r(){ i=$1; t0=$(python3 -c "print(round($d*$i/$n,4))"); t1=$(python3 -c "print(round($d*($i+1)/$n,4))")
  node tools/render.mjs episodes/$ep/index.html --q "s=.45" --out out/$ep/p$i.tmp.mp4 --t0 $t0 --t1 $t1 > out/$ep/log$i.txt 2>&1 && mv out/$ep/p$i.tmp.mp4 out/$ep/p$i.mp4; }
r 0 & r 1 & wait
r 2 & r 3 & wait
