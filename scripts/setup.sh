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
export PUPPETEER_SKIP_DOWNLOAD=1
npm install --no-fund --no-audit --silent
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q numpy scipy soundfile pyloudnorm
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
