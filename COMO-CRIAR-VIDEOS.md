# Como os vídeos são criados

> **Leia antes: [RELATORIO-VIDEOS-VIVOS.md](RELATORIO-VIDEOS-VIVOS.md)** (27/12/2026). É o padrão de direção, ritmo, câmera e som dos próximos vídeos, e vale onde contradiz este guia.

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

Visual: cenas 3D com câmera contínua, personagens e cenário com luz, legendas palavra por palavra, música e efeitos. Capa alegre: título no centro (fonte DejaVu Sans Bold), sumindo em fade out entre 1,6 e 2,5 segundos.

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

## Vídeos de história com bonecos atuando (método do loop de 27/12/2026)

Padrão aprovado pelo Rodgger para os vídeos de fatos históricos (números 258 em diante em `5-virais/`): cada vídeo é um pequeno filme, com cenário e bonecos 3D atuando, 60 a 85 segundos, com assunto bem diferente do anterior (época, lugar e tipo de tema). Exemplos: Petrov, Apollo 11, Lei Áurea, Trégua de Natal, Muro de Berlim, Jenner, Polo Sul.

### Pipeline por episódio
1. **Tema e fatos.** Conferir o `VIDEOS.md` e o `INDICE.md` do repositório de vídeos (próximo número livre). Pesquisar em fontes de peso (museus, arquivos, Britannica, OMS, governos, universidades) e separar fato, lenda e o que as fontes contam de formas diferentes. Quando as datas ou versões variam, dizer isso na legenda e na narração (ex.: "naquela noite", "as versões da frase variam"). Nunca inventar diálogo, número ou fonte.
2. **Roteiro** (`episodes/<nome>/roteiro.txt`, uma frase por linha, 8 a 11 frases): gancho forte na linha 1 (pergunta, contraste ou número surpreendente, sem cumprimento); contexto; virada; consequência; conclusão que entrega o que o gancho prometeu; última linha com pergunta ligada ao tema e "Comenta uma palavra, curte e segue o canal". Números e nomes estrangeiros escritos como se falam.
3. **Voz** (`scripts/historia/voz_intensa.py`): narrador edge-tts `pt-BR-AntonioNeural`, mais rápido (+16%) e grave (-4 Hz) para soar tenso. Gera `audio/vo.wav` e `timeline.json` (início de cada linha e de cada palavra). Os tempos de cada linha (`TL(i)`) dirigem câmera, cartões e efeitos.
4. **Cena** (`episodes/<nome>/film.js`, a partir de `node tools/new-episode.mjs <nome>`): lugares 3D separados por posição (exterior na origem, interiores em x=6000 e x=6060), personagens do elenco do motor (`CAST`, `CAST_CIVIL`), câmera em splines que nunca fica parada, cartões de texto com data/número/frase importante, e a ação da narração acontecendo de verdade (correr, apontar, levantar a bandeira, canhões girando). Não há figurino de época: dizer na legenda que cenas e bonecos são ilustrativos.
5. **Prévia** em baixa resolução: `node tools/render.mjs episodes/<nome>/index.html --q "s=.25" --stills "t1,t2,..." --dir qc/<nome>` e uma folha de contato com `ffmpeg hstack`. Conferir: personagens visíveis e dentro do quadro, câmera longe do rosto (2,5 m ou mais), cartões inteiros, sala interior iluminada.
6. **Áudio** (`scripts/historia/mix_base.py` + eventos do episódio): efeitos 10 dB abaixo da voz (`out*.55*.316`), música que cresce com a tensão, batida de coração acelerando, riser antes dos momentos-chave, stinger no clímax e cerca de 1 s de quase silêncio antes dele, sinos e golpes graves nas viradas, voz sempre à frente (ducking). Alvo -14 LUFS.
7. **Render** (`scripts/historia/render_partes.sh <nome> <duração>`): `s=.45`, 4 partes, 2 por vez; nunca lançar o mesmo render duas vezes (corrompe as partes). Cerca de 15 minutos para 65 s de vídeo.
8. **Final** (`scripts/historia/finish.py <nome> "LINHA 1" "LINHA 2"`, rodar na raiz): junta as partes, mixa o áudio e tira a `capa.jpg`. **Capa alegre (pedido de 27/12/2026):** cores mais vivas e um véu amarelo suave nos primeiros segundos, com o título grande **centralizado** em branco e amarelo com contorno azul; o título (e o véu) **somem em fade out** entre 1,6 s e 2,5 s, em vez de cortar de uma vez. A `capa.jpg` é tirada em 1,0 s, com o título inteiro. Arquivo leve (crf 28, 6 a 9 MB).
9. **Conferência** com folha de contato do vídeo final e o checklist da seção 12 do `ROTEIRO-MESTRE.md`.
10. **Subir:** pasta `5-virais/NNN-titulo/` com `video.mp4`, `capa.jpg`, `legenda.txt`, `hashtags.txt` e `informacoes.txt` (fontes e avisos), commit só desses arquivos e no `INDICE.md`.

### Mais detalhe, objetos mais reais e mais expressões (pedido de 27/12/2026)
**O que o motor dá:**
- *Objetos:* formas de Three.js (caixas, cilindros, esferas, `LatheGeometry` para vasos e ânforas, cones, extrusões), **texturas desenhadas em canvas** (tijolo, reboco com rachaduras, telhas, rocha, madeira, letreiros), luz com sombras, materiais com brilho (metal, água) e partículas (cinza, neve, fumaça, fogo). Para a cena parecer real, vestir cada construção com textura e detalhes: porta com verga, janelas com moldura, beiral e telhado, toldo, colunas com capitel e base, ânforas, fonte, carroça, tecidos coloridos. Variar a cor e a altura de cada prédio.
- *Expressões:* mais de 20 rostos prontos (`calm, smile, grin, proud, smug, laugh, surprise, worry, scared, angry, yell, effort, strain, puff, tired, think, gulp`), olhar para um ponto (`lookAt`), piscar, suor, boca falando (`talkE`) e **troca de expressão ao longo do tempo** com `R6.exprTrack`. Em cada cena, cada personagem deve ter uma lista de expressões ligada aos momentos da narração (ex.: calmo, surpreso, preocupado, assustado, gritando, aliviado, rindo), não uma expressão fixa.
- *Corpo:* andar, correr, apontar, braços para cima, gritar, acenar, inclinar o corpo, agachar.

**O que o motor não dá (avisar quando for o caso):**
- Modelos 3D importados e fotorrealismo: tudo é feito por código, em estilo de desenho/cartum; sem GPU e com render baixo (`s=.45`), o aspecto nunca é de foto.
- Rostos realistas: o rosto é sempre um desenho frontal grande (olhos, sobrancelhas, boca), com variações de formato e expressão, mas não muda de estilo.
- Figurino de época (só o elenco do motor); dizer na legenda que as cenas são ilustrativas.
- Objetos com muitos detalhes finos (letras pequenas, mapas, rostos de moedas): usar cartões de texto.

### Técnicas de retenção usadas
- Gancho nos 3 primeiros segundos e título grande na capa, que é o primeiro quadro.
- Cartão de texto com um dado forte a cada 8 a 15 segundos (data, número, frase), para quem assiste sem som.
- Câmera sempre em movimento e troca de plano a cada 3 a 6 segundos.
- Suspense: efeitos e música que sobem até o clímax, silêncio curto e só então a revelação.
- Cada vídeo termina com uma pergunta ligada ao tema, e pede comentário, curtida e seguir.

### Erros comuns e como evitar
- Personagem invisível dentro de um interior: somar o deslocamento do cenário (`HX`) à posição do personagem.
- Interior escuro ou preto: conferir o teste de qual lugar a câmera está (limites de x) e a intensidade das luzes pontuais (dezenas a centenas).
- Cartão cortado: canvas 1536x768 desenhado com escala 0,66 e plano 10x5 a 13 m da câmera.
- Corredor que sai do quadro: a câmera tem que seguir o grupo.
- Cavalete, banco ou balcão alto escondendo o tronco: mantê-los baixos.

### Direitos do motor
O zip do StickViral e os arquivos de `engine/`, `tools/` e `episodes/` não vão para o GitHub (estão no `.gitignore`). Só os scripts de `scripts/historia/` (voz, mixagem base, render em partes e montagem final) e o resultado dos vídeos são versionados.

## O que está e o que não está neste repositório

| Está aqui | Não está aqui |
|-----------|---------------|
| Vídeos e capas (`videos/`) | Skill StickViral e motor (a licença proíbe distribuir) |
| Roteiros e fontes (`roteiros/`) | Código de cada episódio (`episodes/`), guardado nos arquivos privados do projeto |
| Regras do canal (`ROTEIRO-MESTRE.md`, `CHANNEL.md`, `CLAUDE.md`) | Scripts da fila de publicação, também nos arquivos privados |
| Preparação e voz (`scripts/`, `scripts/historia/`) | Modelo de voz (baixado pelo `setup.sh`) |

Por isso, só com este repositório não dá para refazer um vídeo do zero: é preciso também a skill e os arquivos privados.
