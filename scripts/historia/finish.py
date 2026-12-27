#!/usr/bin/env python3
"""Junta as partes, põe o título nos 2,4 s iniciais, mixa o áudio e gera capa. Uso: finish.py <ep> "LINHA 1" "LINHA 2" """
import sys, subprocess, pathlib, json
ep, l1, l2 = sys.argv[1], sys.argv[2], sys.argv[3]
root = pathlib.Path(".").resolve(); out = root / "out" / ep; epd = root / "episodes" / ep
parts = sorted(out.glob("p[0-9].mp4"))
(out / "list.txt").write_text("".join(f"file '{p}'\n" for p in parts))
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def esc(s): return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\u2019").replace("%", "\\%")
FADE = "if(lt(t,1.6),1,max(0,1-(t-1.6)/0.9))"   # título centralizado, some em fade out entre 1,6 e 2,5 s
def dt(s, y, col):
    size = int(min(124, 860 / (.72 * max(1, len(s)))))
    return f"drawtext=fontfile={F}:text='{esc(s)}':fontsize={size}:fontcolor={col}:borderw=8:bordercolor=0x1b2a6b:shadowcolor=black@0.5:shadowx=4:shadowy=4:x=(w-text_w)/2:y={y}:alpha='{FADE}'"
# capa alegre: cores mais vivas e véu amarelo suave que some junto com o título
fc = ("[0:v]eq=saturation=1.45:brightness=0.05:enable='lt(t,2.6)'[a];"
      "color=c=0xFFC21A@0.38:s=1080x1920:d=2.6,format=yuva420p,fade=t=out:st=1.6:d=0.9:alpha=1[ov];"
      "[a][ov]overlay=eof_action=pass,format=yuv420p," + dt(l1, "h*0.5-190", "white") + "," + dt(l2, "h*0.5-10", "#fff04a") + "[v]")
final = out / "video.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(out / "list.txt"), "-i", str(epd / "mix.wav"), "-filter_complex", fc, "-map", "[v]", "-map", "1:a",
    "-c:v", "libx264", "-crf", "28", "-maxrate", "2.6M", "-bufsize", "6M", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-shortest", "-movflags", "+faststart", str(final)], check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "1.0", "-i", str(final), "-frames:v", "1", "-q:v", "2", str(out / "capa.jpg")], check=True)
d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(final)]))
print("video", round(d, 1), "s", round(final.stat().st_size / 1e6, 1), "MB")
