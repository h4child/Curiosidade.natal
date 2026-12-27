#!/usr/bin/env python3
"""ph.py outdir [hdri:id[:res]] [tex:id[:res]] [model:id[:res]] ... : downloads CC0 assets from Poly Haven."""
import json, os, subprocess, sys
out = sys.argv[1]
def get(u, p):
    if os.path.exists(p) and os.path.getsize(p): return
    os.makedirs(os.path.dirname(p), exist_ok=True); subprocess.run(['curl', '-sfL', '--retry', '3', '-m', '180', '-o', p, u], check=True)
def files(i): return json.loads(subprocess.run(['curl', '-sf', '--retry', '3', f'https://api.polyhaven.com/files/{i}'], check=True, capture_output=True).stdout)
for a in sys.argv[2:]:
    k, i, *r = a.split(':'); r = r[0] if r else '1k'; f = files(i)
    if k == 'hdri': get(f['hdri'][r]['hdr']['url'], f'{out}/{i}.hdr')
    elif k == 'tex':
        for m, n in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('arm', 'arm'), ('Rough', 'rough')):
            if m in f and r in f[m] and 'jpg' in f[m][r]: get(f[m][r]['jpg']['url'], f'{out}/{i}/{n}.jpg')
    else:
        g = f['gltf'][r]['gltf']; get(g['url'], f'{out}/{i}/{i}.gltf')
        for p, v in g['include'].items(): get(v['url'], f'{out}/{i}/{p}')
    print('ok', a)
