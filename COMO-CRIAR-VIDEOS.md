# Como os vídeos são criados

Guia atualizado em 27/12/2026. Descreve como são feitos os reels **"vivos e focados"**, o padrão atual do canal.

> Direção, ritmo, câmera e som estão detalhados no [RELATORIO-VIDEOS-VIVOS.md](RELATORIO-VIDEOS-VIVOS.md). Regras do canal: [ROTEIRO-MESTRE.md](ROTEIRO-MESTRE.md) e [CLAUDE.md](CLAUDE.md).

Os vídeos são feitos pelo Claude Code em um computador na nuvem (Linux, 4 núcleos, sem placa de vídeo). Nada é filmado nem gerado por IA de imagem ou vídeo: cada cena 3D é programada em código, fotografada quadro a quadro e juntada com o áudio.

## Tecnologias

| Para quê | Tecnologia |
|----------|------------|
| Pesquisa, roteiro, código das cenas e revisão | Claude Code (Anthropic) |
| Motor dos vídeos | Skill StickViral (licenciada, **não está neste repositório**) |
| Cenas 3D | [Three.js](https://threejs.org/) 0.170 em JavaScript |
| Desenhar os quadros | Chromium controlado por puppeteer, com WebGL por software |
| Fotos 360° e texturas | [Poly Haven](https://polyhaven.com/), domínio público (CC0) |
| Narração | edge-tts `pt-BR-AntonioNeural` (`voz.py` de cada episódio), com tempo real de cada palavra |
| Música e efeitos | Sintetizados em Python (NumPy, SciPy), sem amostras de terceiros |
| Montagem | FFmpeg (H.264 + AAC) |

## A fórmula de cada vídeo

- **Gancho com "você"** nos primeiros segundos: algo que parece errado ou impossível ("Aposto que você erra isto").
- **Um rival** grita o que todo mundo pensaria, e a resposta vem com dado.
- **Dupla fixa:** "você" (boné verde) e o rival (bigode), com expressões exageradas e reação ao perigo.
- **Câmera que nunca para**, troca de plano a cada 2 a 4 segundos e rosto grande.
- **Dado grande na tela** (contador, número, etiqueta) no momento em que é falado.
- **Suspense:** música em tom menor que cresce, quase silêncio curto antes da virada.
- **Final que emenda no começo** (o vídeo recomeça sem perceber), com pedido de curtir, seguir e uma pergunta.
- **Assunto diferente a cada vídeo:** ciência, segurança, história, matemática, animais, corpo, cérebro.

## Passo a passo

### 1. Tema e fatos
Escolher um assunto que não repete o anterior (conferir o `INDICE.md` do repositório de vídeos, que também diz o próximo número livre). Pesquisar em fontes confiáveis, guardar os links e separar fato, estimativa e hipótese. Sem diálogo, número ou fonte inventados.

### 2. Roteiro e voz
`episodes/<nome>/roteiro.txt`, uma frase por linha, 18 a 20 frases (45 a 55 segundos). Linha do rival começa com `@R` (voz mais aguda). `legenda || fala` muda só a pronúncia. A última frase fica incompleta e emenda na primeira.

```bash
cd episodes/<nome> && ../../.venv/bin/python3 voz.py roteiro.txt .
```

Gera `audio/vo.wav` e `timeline.json`. Os tempos de cada palavra comandam câmera, gestos, textos e efeitos.

### 3. Cenário (`set_<tema>.js`)
Um lugar 3D próprio do assunto, feito em código: foto 360° para a luz e o fundo, texturas reais no chão e nos objetos, materiais com reflexo e muita coisa em movimento (chuva, confete, peixes, folhas, luzes).

### 4. Filme (`film.js`)
- Lista de planos ligada ao número das palavras (`starts`), um caminho de câmera por plano.
- Personagens do elenco, com expressões e gestos trocando conforme a fala.
- Textos grandes desenhados por cima, na parte de cima da tela. Legendas palavra por palavra.
- Título no centro que some por volta de 2,5 s. Ele não deve cobrir a legenda nem sair das bordas.

### 5. Fotos de conferência
Antes do render completo, fotografar vários instantes em baixa resolução e olhar um por um: enquadramento, texto cortado, personagem escondido, cena escura.

```bash
node tools/render.mjs episodes/<nome>/index.html --q "s=.25" --stills "0.3,3,8,12" --dir qc/<nome>
scripts/vivos/sheet.sh qc/<nome> /tmp/folha.jpg 4
```

### 6. Som (`mix.py`)
Música de suspense, ambiente do lugar e um efeito em cada acontecimento visível, com a voz sempre na frente. Saída em -14 LUFS e pouca energia abaixo de 120 Hz (o celular não toca e a voz perde volume). O som é medido por programa, não ouvido.

```bash
cd episodes/<nome> && ../../.venv/bin/python3 mix.py
```

### 7. Render
12 partes, 4 ao mesmo tempo. Partes prontas são puladas, então para refazer um trecho basta apagar só a parte dele. Leva de 12 a 30 minutos por vídeo.

```bash
scripts/vivos/render.sh <nome> <duração> "s=.75&sm=1024&mb=1&mbmax=8&mbpx=55" 12 4
```

### 8. Arquivo final e medição

```bash
scripts/vivos/final.sh <nome> 0.3     # junta partes e áudio, tira a capa
scripts/vivos/drift.sh <nome>         # leve tremor de câmera na mão
.venv/bin/python3 scripts/analise/medir_ritmo.py out/<nome>/video.mp4
```

Metas: movimento mediano 5 ou mais, imagem parada 2% ou menos, cerca de 2 ataques de som por segundo, 1080×1920 a 30 quadros, 12 a 18 MB. Se o arquivo passar de 18 MB: `CRF=29 MR=2300k scripts/vivos/drift.sh <nome>`. Nem todo vídeo chega a 5 de movimento (os recentes ficaram entre 3 e 8); quando fica abaixo, isso é dito na entrega.

### 9. Revisão
Folha de quadros do vídeo pronto, conferência da capa e checklist da seção 12 do `ROTEIRO-MESTRE.md`.

### 10. Guardar e entregar
Escrever `legenda.txt`, `hashtags.txt` e `informacoes.txt` (com a lista `Fontes:` e as observações). O `pack.sh` cria a pasta `5-virais/NNN-titulo/` no repositório [curiosidade-min-videos](https://github.com/h4child/curiosidade-min-videos), acrescenta o comentário pronto com as fontes, atualiza o `INDICE.md` e envia para a `main`.

```bash
TEXTS=/tmp scripts/vivos/pack.sh NNN titulo-curto <nome> "Título" "0:52" "resumo para o índice"
# textos em /tmp/packNNN/
```

**Publicação no Instagram:** pausada a pedido do Rodgger (27/12/2026). Só publicar quando ele pedir.

## Como pedir um vídeo
Dentro do projeto: *"Crie um vídeo sobre (tema)"* ou *"Entra no loop de fazer vídeos"* (faz um atrás do outro, cada um corrigindo o anterior, até mandar parar).

## Preparar o ambiente
Precisa de Linux, Node.js, Python 3, Chromium, FFmpeg e o zip da skill StickViral:

```bash
STICKVIRAL_ZIP=/caminho/STICKVIRAL-original.zip scripts/setup.sh
```

## Formato anterior: vídeos de história (25 a 27/12/2026)

Usado nos fatos históricos (números 251 a 286). O loop atual usa o passo a passo acima.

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
| Regras e guias do canal | Skill StickViral e motor (a licença proíbe distribuir) |
| Scripts próprios (`scripts/`, `scripts/vivos/`, `scripts/historia/`) | Código de cada episódio (`episodes/`), guardado nos arquivos privados do projeto |
| Roteiros e vídeos antigos (`roteiros/`, `videos/`) | Elenco realista e `voz.py` dos episódios (arquivos privados) |
| | Vídeos novos, que ficam em `curiosidade-min-videos` |

Por isso, só com este repositório não dá para refazer um vídeo do zero: é preciso também a skill e os arquivos privados.
