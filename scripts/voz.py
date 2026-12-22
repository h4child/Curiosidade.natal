#!/usr/bin/env python3
"""Gera a narração com a voz Kokoro.

Uso: .venv/bin/python3 scripts/voz.py roteiro.txt pasta_de_saida [--voz pf_dora] [--vel 1.08]
roteiro.txt tem uma frase por linha. Saída: vo.wav (48 kHz) e timeline.json no formato do engine.
Os tempos por palavra são estimados pelo tamanho de cada palavra dentro da frase.
"""
import argparse, json, pathlib
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from scipy.signal import resample_poly

ap = argparse.ArgumentParser()
ap.add_argument("roteiro")
ap.add_argument("saida")
ap.add_argument("--voz", default="pf_dora")
ap.add_argument("--vel", type=float, default=1.08)
args = ap.parse_args()

cache = pathlib.Path.home() / ".cache" / "kokoro"
kokoro = Kokoro(str(cache / "kokoro.onnx"), str(cache / "voices.npz"))
frases = [l.strip() for l in open(args.roteiro, encoding="utf-8") if l.strip()]

SR, PAUSA = 24000, 0.12
audio, words, lines, t = [np.zeros(int(SR * 0.05))], [], [], 0.05
for n, frase in enumerate(frases, 1):
    # o Kokoro lê "Gemini" errado em português; a legenda mantém a grafia original
    a, sr = kokoro.create(frase.replace("Gemini 6", "Gêmini seis"), voice=args.voz, speed=args.vel, lang="pt-br")
    assert sr == SR
    som = np.flatnonzero(np.abs(a) > 0.01)
    a = a[max(0, som[0] - 400):som[-1] + 1200]
    dur, lid = len(a) / SR, f"l{n}"
    partes = frase.split()
    pesos = [len(p) + 2 + (5 if p[-1] in ".,:!?" else 0) for p in partes]
    c = t
    for p, q in zip(partes, pesos):
        fim = c + dur * q / sum(pesos)
        words.append({"i": len(words), "w": p, "t0": round(c, 3), "t1": round(fim, 3), "line": lid})
        c = fim
    lines.append({"id": lid, "text": frase})
    audio += [a, np.zeros(int(SR * PAUSA))]
    t += dur + PAUSA

out = pathlib.Path(args.saida)
out.mkdir(parents=True, exist_ok=True)
sf.write(out / "vo.wav", resample_poly(np.concatenate(audio), 2, 1), SR * 2)
json.dump({"dur": round(t, 3), "lines": lines, "words": words},
          open(out / "timeline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(lines)} frases, {t:.1f} s")
