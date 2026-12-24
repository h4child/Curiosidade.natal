# Canal curiosidade.natal

Reels/Shorts de curiosidades de Natal. Responder em português.

## Padrão permanente (obrigatório)
- Todo vídeo segue o `ROTEIRO-MESTRE.md`: ler antes de começar e conferir o checklist (seção 12) antes de entregar.
- O perfil do Instagram é `curiosidade.natal` (onde o roteiro-mestre diz "Curiosidade.min", vale este). Não publicar sem pedido.
- Manter `VIDEOS.md` (lista e informações dos vídeos já feitos): atualizar a cada vídeo aprovado, substituído ou publicado, e consultar antes de escolher tema.
- Não pedir aprovação dos vídeos (pedido de 23/12/2026): criar, analisar, melhorar se precisar e enviar na `main`. Sem aprovação, a coluna "Aprovado" do `VIDEOS.md` recebe "Revisado (sem aprovação)", sem data. Desde 24/12/2026 (escolha "Publicar todos") esses vídeos também entram na fila do Instagram.
- Todo vídeo novo pede também para seguir e curtir (pedido de 23/12/2026): na chamada final (narração e tela) e na legenda para postar, junto da pergunta ligada ao tema.
- Vence `CHANNEL.md`, a skill e as regras v2.1 em caso de conflito (ex.: exige chamada para participação no final e proíbe inventar diálogos).

## Começo de toda sessão de vídeo
1. Rodar `scripts/setup.sh` (threads de projeto não executam o hook do repositório).
2. Ler `CHANNEL.md`, `LESSONS.md` e o `STATUS.md` do episódio.
3. Episódios não vão para o git: copiar de `/mnt/project-files/stickviral/episodes/` para `episodes/` antes, e de volta ao terminar.

## Skill StickViral
- Skills em `~/.claude/skills/sz-*`. Começar por `sz-start`. Se não aparecerem na lista, ler o `SKILL.md` direto.
- Seguir também `STICKVIRAL_UPDATE_v2.1_RULES.md` (vence a skill em caso de conflito; onde diz `sv-*`, ler `sz-*`).
- A raiz do repositório é o workspace do canal.
- Licença: nunca commitar nem publicar arquivos da skill (o repositório é público).

## Adaptações deste ambiente (vencem a skill)
- Voz: `.venv/bin/python3 scripts/voz.py roteiro.txt pasta` (Kokoro `pf_dora`). Não usar ElevenLabs nem etiquetas de emoção.
- Sem GPU: fazer prévias em baixa resolução. Renders longos em segundo plano com timeout 7200000, divididos em partes.
- Sempre informar a previsão de término.

## Git
- Commitar e enviar direto na `main`. Todo trabalho tem que estar na `main`.
- Autor e committer: `Rodgger <5325562+h4child@users.noreply.github.com>`. Nenhuma linha `Co-Authored-By` ou `Claude-Session`, nenhuma assinatura de IA em commits ou PRs.
