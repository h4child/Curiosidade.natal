#!/usr/bin/env python3
# Appends to informacoes.txt a ready-to-paste comment with the sources.
import re, sys
for p in sys.argv[1:]:
    s = open(p, encoding='utf-8').read().split('\nCOMENTÁRIO COM AS FONTES')[0].rstrip('\n')
    src = re.search(r'^Fontes:\n((?:- .*\n?)+)', s, re.M).group(1).strip()
    c = '📚 Fontes deste vídeo:\n' + src
    assert len(c) <= 2200, (p, len(c))
    open(p, 'w', encoding='utf-8').write(s + '\n\nCOMENTÁRIO COM AS FONTES (copiar, colar no post e fixar):\n' + c + '\n')
    print(p, len(c))
