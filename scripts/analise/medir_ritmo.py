#!/usr/bin/env python3
"""Mede ritmo de imagem e som de um vídeo, para comparar com as metas do RELATORIO-VIDEOS-VIVOS.md.

Uso: .venv/bin/python3 scripts/analise/medir_ritmo.py video.mp4 [outro.mp4 ...]
Precisa de ffmpeg, numpy e scipy.
"""
import subprocess
import sys

import numpy as np
from scipy.signal import stft

FPS, W, H, SR = 30, 54, 96, 22050
PARADO = 0.6     # diferença média entre quadros (0-255) abaixo da qual a imagem parece parada
CHICOTE = 12     # acima disto: corte, chicote de câmera ou explosão


def ffmpeg(*args):
    return subprocess.run(["ffmpeg", "-v", "error", *args, "-"], capture_output=True, check=True).stdout


def medir(caminho):
    v = np.frombuffer(ffmpeg("-i", caminho, "-vf", f"fps={FPS},scale={W}:{H},format=gray", "-f", "rawvideo"), np.uint8)
    v = v.reshape(-1, H, W).astype(np.float32)
    d = np.abs(np.diff(v, axis=0)).mean((1, 2))
    seg = len(v) / FPS
    atual = maior = 0
    for parado in d < PARADO:
        atual = atual + 1 if parado else 0
        maior = max(maior, atual)
    forte = d > CHICOTE
    chicotes = sum(1 for i in range(1, len(forte)) if forte[i] and not forte[max(0, i - 9):i].any())

    a = np.frombuffer(ffmpeg("-i", caminho, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le"), np.float32)
    f, _, z = stft(a, SR, nperseg=1024, noverlap=512)
    m = np.abs(z)
    fluxo = np.maximum(0, np.diff(np.log1p(1000 * m), axis=1)).mean(0)
    lim = fluxo.mean() + 1.5 * fluxo.std()
    ataques = sum(1 for i in range(2, len(fluxo) - 2) if fluxo[i] > lim and fluxo[i] == fluxo[max(0, i - 5):i + 6].max())
    grave = 100 * (m[f < 120] ** 2).sum() / max((m ** 2).sum(), 1e-9)
    return dict(duracao=seg, movimento=float(np.median(d)), parado=100 * float((d < PARADO).mean()),
                maior_parada=maior / FPS, chicotes=chicotes, ataques_s=ataques / seg, grave=grave)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for caminho in sys.argv[1:]:
        r = medir(caminho)
        ok = r["movimento"] >= 5 and r["parado"] <= 2 and r["maior_parada"] <= 0.3 and r["grave"] <= 20
        print(f"{caminho}\n  duração {r['duracao']:.1f}s | movimento mediano {r['movimento']:.2f} (meta >= 5) | parado {r['parado']:.0f}% (meta <= 2)"
              f" | maior parada {r['maior_parada']:.2f}s (meta <= 0,3)\n  trocas fortes {r['chicotes']} | ataques de som/s {r['ataques_s']:.2f} (meta ~2)"
              f" | energia abaixo de 120 Hz {r['grave']:.0f}% (meta <= 20) -> {'DENTRO DA META' if ok else 'FORA DA META'}")
