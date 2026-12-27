#!/usr/bin/env python3
"""Narrador (edge-tts pt-BR-AntonioNeural, -6Hz, +8%) com tempos reais por palavra.
Uso: python voz_edge.py roteiro.txt pasta   (uma frase por linha; "legenda || fala" troca a grafia só na voz)
Saída: pasta/audio/vo.wav (48 kHz mono) e pasta/timeline.json (formato do engine)."""
import asyncio, json, os, sys, pathlib, subprocess, tempfile
import numpy as np, soundfile as sf, edge_tts
src, out = sys.argv[1], pathlib.Path(sys.argv[2])
(out / "audio").mkdir(parents=True, exist_ok=True)
rows = []
for l in open(src, encoding="utf-8"):
    l = l.strip()
    if not l: continue
    cap, _, tts = l.partition("||")
    rows.append((cap.strip(), (tts or cap).strip().replace("“", "").replace("”", "")))
SR = 48000
async def one(tts, path):
    c = edge_tts.Communicate(tts, "pt-BR-AntonioNeural", rate=os.environ.get("VRATE","+16%"), pitch=os.environ.get("VPITCH","-4Hz"), boundary="WordBoundary", proxy=os.environ.get("HTTPS_PROXY"))
    wb = []
    with open(path, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary": wb.append((ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7))
    return wb
audio = [np.zeros(int(SR * .05))]; t = .05; words = []; lines = []
tmp = pathlib.Path(tempfile.mkdtemp())
for n, (cap, tts) in enumerate(rows, 1):
    mp3 = tmp / f"{n}.mp3"; wav = tmp / f"{n}.wav"
    for tr in range(4):
        try: wb = asyncio.run(one(tts, mp3)); break
        except Exception as e:
            if tr == 3: raise
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp3), "-ar", str(SR), "-ac", "1", str(wav)], check=True)
    a, _ = sf.read(wav); a = a.astype(np.float64)
    som = np.flatnonzero(np.abs(a) > .01); s0 = max(0, som[0] - 600) if len(som) else 0   # corta o silêncio inicial, as marcas das palavras andam junto
    a = a[s0:som[-1] + 1500]; shift = s0 / SR
    cw = cap.split(); nb = len(wb)
    for k, w in enumerate(cw):
        if nb == len(cw): b0, b1 = wb[k]
        else:
            i0 = k * nb / len(cw); i1 = (k + 1) * nb / len(cw)
            b0 = wb[min(nb - 1, int(i0))][0]; b1 = wb[min(nb - 1, max(int(i0), int(i1 - 1e-6)))][1]
        words.append({"i": len(words), "w": w, "t0": round(t + max(0, b0 - shift), 3), "t1": round(t + max(0, b1 - shift), 3), "line": f"l{n}"})
    lines.append({"id": f"l{n}", "text": cap, "t0": round(t, 3)})
    dur = len(a) / SR; audio += [a, np.zeros(int(SR * .24))]; t += dur + .24
v = np.concatenate(audio); v = v / max(1e-6, np.abs(v).max()) * .9
sf.write(out / "audio" / "vo.wav", v, SR)
json.dump({"dur": round(t, 3), "lines": lines, "words": words}, open(out / "timeline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(rows), "frases", round(t, 1), "s")
