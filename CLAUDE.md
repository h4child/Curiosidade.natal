# Canal curiosidade.natal

Reels/Shorts de curiosidades de Natal. Responder em português.

## Skill StickViral
- Preparar o ambiente: `scripts/setup.sh` (log do hook: `/tmp/stickviral-setup.log`).
- Skills em `~/.claude/skills/sz-*`. Começar por `sz-start`. Se não aparecerem na lista, ler o `SKILL.md` direto.
- Em todo episódio, seguir também `STICKVIRAL_UPDATE_v2.1_RULES.md` (vence a skill em caso de conflito; onde diz `sv-*`, ler `sz-*`).
- A raiz do repositório é o workspace do canal.
- Licença: nunca commitar nem publicar arquivos da skill (o repositório é público).
- `episodes/` não vai para o git: ao fim de cada trabalho, copiar para `/mnt/project-files/stickviral/episodes/`.
- Este ambiente não tem GPU: renderização é lenta. Fazer prévias em baixa resolução.

## Git
- Commitar e enviar direto na `main`, com o usuário `h4child <5325562+h4child@users.noreply.github.com>` como autor e committer, sem linhas de coautoria.
