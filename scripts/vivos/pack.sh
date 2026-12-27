#!/bin/bash
# pack.sh num slug ep "Titulo" "0:56" "legenda curta p/ indice"  (textos em $TEXTS/pack<num>; TEXTS e VIDEOS_REPO podem ser trocados)
set -e; S="$(dirname "$(readlink -f "$0")")"; ROOT="$S/../.."; TEXTS="${TEXTS:-/tmp}"; cd "${VIDEOS_REPO:-$ROOT/../curiosidade-min-videos}"; git fetch -q origin main; git merge -q --ff-only origin/main || git rebase -q origin/main
grep -q "livre: $1" INDICE.md || { echo "numero $1 ocupado"; exit 1; }
d=5-virais/$1-$2; mkdir -p $d; cp $ROOT/out/$3/{video.mp4,capa.jpg} $d/; cp $TEXTS/pack$1/*.txt $d/; python3 $S/comentario.py $d/informacoes.txt
sed -i "s/livre: $1/livre: $(($1+1))/" INDICE.md; [ -n "$(tail -c1 INDICE.md)" ] && echo >> INDICE.md
echo "| $1 | $4 | Virais | $5 | \`$d\` | $6 |" >> INDICE.md
git add $d INDICE.md; git -c user.name=Rodgger -c user.email=5325562+h4child@users.noreply.github.com commit -q -m "Vídeo $1: $4"; git push -q origin HEAD:main; git log -1 --format='%h %an <%ae> | %cn%n%B'; git status -sb | head -2
