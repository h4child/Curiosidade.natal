# Como os vídeos são criados

Guia de como cada reel do **curiosidade.natal** é gerado e quais tecnologias são usadas.

Os vídeos são feitos pelo Claude Code em um ambiente na nuvem (Linux, sem placa de vídeo). Nenhum vídeo é filmado nem gerado por IA de imagem ou vídeo: as cenas 3D são programadas em código, fotografadas quadro a quadro e juntadas com o áudio.

## Tecnologias

| Para quê | Tecnologia |
|----------|------------|
| Produção (pesquisa, roteiro, código das cenas, revisão) | Claude Code (Anthropic) |
| Motor e método dos vídeos | Skill StickViral (licenciada, **não está neste repositório**) |
| Cenas 3D | [Three.js](https://threejs.org/) 0.170 (JavaScript, WebGL) |
| Desenhar os quadros | Chromium controlado por [puppeteer-core](https://pptr.dev/), com WebGL por software (SwiftShader) |
| Narração | [Kokoro-82M](https://github.com/thewh1teagle/kokoro-onnx) (grátis, Apache-2.0), voz `pf_dora`, velocidade 1.08 |
| Música e efeitos | Gerados por código em Python (NumPy); melodias de domínio público |
| Tratamento de áudio | SciPy, SoundFile, pyloudnorm (volume em torno de -14 LUFS) |
| Montagem e exportação | FFmpeg (H.264 + AAC) |
| Publicação no Instagram | Conector Windsor.ai |

## Passo a passo

1. **Tema.** Conferir o [VIDEOS.md](VIDEOS.md) para não repetir assunto nem número.
2. **Pesquisa.** Levantar os fatos em fontes confiáveis e anotar os links. Separar fato, tradição e lenda.
3. **Roteiro.** Escrever título da capa, narração (uma frase por cena, em geral 35 a 60 segundos), cenas, fontes e legenda para postar. Fica em `roteiros/NNN-titulo.md`.
4. **Narração.** O Kokoro gera a voz (`vo.wav`) e os tempos de cada frase e palavra (`timeline.json`). Os tempos por palavra são estimados. Nomes estrangeiros e números são escritos do jeito que se falam só para a voz; a legenda mantém a grafia normal.
5. **Cenas.** Programar em Three.js uma cena para a capa e uma para cada frase: cenário, objetos, personagens, câmera, luz e textos na tela. As legendas são desenhadas junto, sincronizadas pelo `timeline.json`.
6. **Prévia.** Tirar fotos de alguns instantes para conferir enquadramento e texto antes do render completo.
7. **Áudio.** Criar música e efeitos por código, baixar a música quando a voz fala e conferir o volume e o pico.
8. **Render.** O Chromium desenha a 30 quadros por segundo e o FFmpeg monta o vídeo. O trabalho é dividido em blocos que rodam em paralelo.
9. **Montagem.** Juntar os blocos com o áudio e gerar a capa (um quadro com o título).
10. **Revisão.** Passar pelo checklist da seção 12 do [ROTEIRO-MESTRE.md](ROTEIRO-MESTRE.md) e corrigir o que precisar.
11. **Guardar.** Enviar para a `main` o vídeo, a capa e o roteiro, e atualizar o `VIDEOS.md`.
12. **Publicar.** Um agendamento pega o próximo reel da fila (coluna "Publicado no Instagram" do `VIDEOS.md`), em ordem de número.

## Qualidade dos vídeos

Padrão atual de entrega, desde 24/12/2026. Os vídeos mais antigos foram entregues com menos compressão (arquivos maiores).

| Item | Valor |
|------|-------|
| Resolução | 1080 × 1920 (9:16) |
| Quadros por segundo | 30 |
| Vídeo | H.264, `yuv420p`, `crf 27`, `maxrate 3M`, `bufsize 6M`, preset `medium` |
| Áudio | AAC 160 kbps, 48 kHz |
| Volume | alvo de -14 LUFS, pico -1,5 dB |
| Tamanho | em geral 9 a 15 MB para cerca de 45 segundos |
| Render 3D | `s=1` (sem suavização extra) e sem desfoque de movimento |

Visual: cenas 3D com câmera contínua, personagens e cenário com luz, legendas palavra por palavra, música e efeitos. O título da capa fica na tela nos primeiros 2,4 segundos (fonte DejaVu Sans Bold).

## Como renderizar rápido

Medido em máquina na nuvem com 4 núcleos, sem placa de vídeo:

1. **Usar sempre `--q "s=1"`.** Sem informar o `s`, o motor usa 1.5, que é cerca de 2 vezes mais lento.
2. **Não usar desfoque de movimento** (`mb` no `--q`), que deixa o render muito mais lento.
3. **Dividir em blocos de 8 segundos (240 quadros) e rodar 4 ao mesmo tempo.**
4. **Guardar os blocos prontos**, para não recomeçar do zero se algo parar.
5. **Conferir com fotos e com `tools/framecheck.mjs` e `--camcheck` antes** do render completo.

| O que | Tempo aproximado |
|-------|------------------|
| Render de 1 vídeo de 45 s com `s=1` | 20 minutos |
| Render de 3 vídeos com `s=1` | 55 a 65 minutos |
| Pesquisa, roteiro e cenas de 3 vídeos | 40 minutos ou mais |
| Rodada completa de 3 vídeos | cerca de 2 horas |

## Como gerar um vídeo

### Do jeito mais simples
Pedir ao Claude Code, dentro deste projeto: *"Crie um vídeo sobre (tema)"*. Ele segue o [CLAUDE.md](CLAUDE.md) e o [ROTEIRO-MESTRE.md](ROTEIRO-MESTRE.md).

### Os comandos por trás
É preciso ter Linux, Node.js, Python 3, Chromium, FFmpeg e o arquivo da skill StickViral.

```bash
# 1. Preparar o ambiente (skill, motor de vídeo, voz)
STICKVIRAL_ZIP=/caminho/STICKVIRAL-original.zip scripts/setup.sh

# 2. Narração (roteiro.txt com uma frase por linha)
.venv/bin/python3 scripts/voz.py roteiro.txt episodes/NNN-titulo

# 3. Depois de programar as cenas em episodes/NNN-titulo/: fotos de prévia
node tools/render.mjs episodes/NNN-titulo/index.html --q "s=1" --stills "0.5,3,8" --dir qc/NNN

# 4. Render de um trecho (--t0 e --t1 em segundos)
node tools/render.mjs episodes/NNN-titulo/index.html --q "s=1" --out bloco0.mp4 --t0 0 --t1 8

# 5. Juntar os blocos (listados em lista.txt) com o áudio mixado
ffmpeg -f concat -safe 0 -i lista.txt -i mix.wav -map 0:v -map 1:a \
  -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 \
  -c:v libx264 -preset medium -crf 27 -maxrate 3M -bufsize 6M -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 160k -shortest -movflags +faststart final.mp4

# 6. Capa (um quadro em que o título aparece)
ffmpeg -ss 1.6 -i final.mp4 -frames:v 1 -q:v 3 capa.jpg
```

## O que está e o que não está neste repositório

| Está aqui | Não está aqui |
|-----------|---------------|
| Vídeos e capas (`videos/`) | Skill StickViral e motor (a licença proíbe distribuir) |
| Roteiros e fontes (`roteiros/`) | Código de cada episódio (`episodes/`), guardado nos arquivos privados do projeto |
| Regras do canal (`ROTEIRO-MESTRE.md`, `CHANNEL.md`, `CLAUDE.md`) | Scripts da fila de publicação, também nos arquivos privados |
| Preparação e voz (`scripts/`) | Modelo de voz (baixado pelo `setup.sh`) |

Por isso, só com este repositório não dá para refazer um vídeo do zero: é preciso também a skill e os arquivos privados.
