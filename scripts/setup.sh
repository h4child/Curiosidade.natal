#!/usr/bin/env bash
# Prepara o ambiente da skill StickViral. A skill é licenciada e NÃO fica no repositório:
# ela vem do zip guardado nos arquivos privados do projeto (ou de STICKVIRAL_ZIP).
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
ZIP="${STICKVIRAL_ZIP:-/mnt/project-files/stickviral/STICKVIRAL-original.zip}"
CACHE="$HOME/.cache/stickviral"
[ -f "$ZIP" ] || { echo "Zip da skill não encontrado: $ZIP" >&2; exit 1; }

rm -rf "$CACHE" && mkdir -p "$CACHE/outer" "$CACHE/inner"
unzip -q "$ZIP" -d "$CACHE/outer"
unzip -q "$CACHE/outer/STICKVIRAL/STICKVIRAL.zip" -d "$CACHE/inner"
mkdir -p "$HOME/.claude/skills"
cp -R "$CACHE/inner/STICKVIRAL/plugin/skills/." "$HOME/.claude/skills/"
cp "$CACHE/outer/STICKVIRAL/STICKVIRAL_UPDATE_v2.1_RULES.md" "$REPO/"

cd "$REPO"
# Commits sempre com o usuário do dono do canal, sem linhas de coautoria
git config user.name Rodgger
git config user.email 5325562+h4child@users.noreply.github.com
git config core.hooksPath .githooks
export PUPPETEER_SKIP_DOWNLOAD=1
npm install --no-fund --no-audit --silent
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q numpy scipy soundfile pyloudnorm kokoro-onnx

# Voz grátis Kokoro-82M (Apache-2.0). O huggingface.co é bloqueado, então os pesos vêm do npm,
# com versão fixa e conferência do sha256.
KOKORO="$HOME/.cache/kokoro"
SHA=fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478
if ! echo "$SHA  $KOKORO/kokoro.onnx" | sha256sum -c --status 2>/dev/null || [ ! -f "$KOKORO/voices.npz" ]; then
  mkdir -p "$KOKORO/pesos" "$KOKORO/vozes"
  (cd "$KOKORO" && npm pack -q kokoro-q8-shards@1.0.0 kokoro-js@1.2.1 >/dev/null)
  tar xzf "$KOKORO"/kokoro-q8-shards-1.0.0.tgz -C "$KOKORO/pesos"
  tar xzf "$KOKORO"/kokoro-js-1.2.1.tgz -C "$KOKORO/vozes"
  cat "$KOKORO"/pesos/package/kokoro-q8.part{0,1,2,3,4,5}.bin > "$KOKORO/kokoro.onnx"
  echo "$SHA  $KOKORO/kokoro.onnx" | sha256sum -c --status || { echo "Modelo Kokoro com sha256 errado" >&2; exit 1; }
  .venv/bin/python3 - "$KOKORO" <<'PY'
import sys, numpy as np
d = sys.argv[1]
np.savez(d + "/voices.npz", **{n: np.fromfile(f"{d}/vozes/package/voices/{n}.bin", np.float32).reshape(-1, 1, 256)
                                for n in ("pf_dora", "pm_alex", "pm_santa")})
PY
  rm -rf "$KOKORO"/pesos "$KOKORO"/vozes "$KOKORO"/*.tgz
fi
mkdir -p tools
cp -R "$HOME/.claude/skills/sz-setup/scripts/test-render" tools/
# --extras atualiza um engine já instalado sem apagar o que foi alterado
if [ -d engine ]; then MODE=--extras; else MODE=; fi
node "$HOME/.claude/skills/sz-setup/scripts/install-engine.mjs" $MODE --font
# Sem GPU no Linux, o Chrome só abre WebGL com o renderizador por software
if [ "$(uname)" = "Linux" ] && [ ! -e /dev/dri ]; then
  sed -i "s/: process.platform === 'win32' ? \['--use-angle=d3d11'\] : \[\];/: process.platform === 'win32' ? ['--use-angle=d3d11'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'];/" tools/render.mjs
fi
echo "StickViral pronto."
