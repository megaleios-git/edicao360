#!/bin/bash
# Edição 360: confere se existe versão nova no repositório (sem baixar nada além do histórico).
#   bash atualizacao.sh            -> diz em uma linha se está em dia
#   bash atualizacao.sh --aplicar  -> baixa a versão nova (git pull)
# Primeira palavra da saída: EM_DIA, NOVA, SEM_ACESSO ou ALTERADA, para o agente decidir o que dizer.

SKILL="${EDICAO360_SKILL:-$(cd "$(dirname "$0")/.." && pwd)}"
VERSAO="$(cat "$SKILL/VERSAO" 2>/dev/null || echo '?')"

if [ ! -d "$SKILL/.git" ]; then
  echo "SEM_ACESSO versão $VERSAO (instalada sem git: para atualizar, instale de novo pelo GitHub)"; exit 0
fi

if ! GIT_TERMINAL_PROMPT=0 GIT_SSH_COMMAND="ssh -o BatchMode=yes -o ConnectTimeout=10" \
     git -C "$SKILL" -c http.lowSpeedLimit=1000 -c http.lowSpeedTime=15 fetch -q origin 2>/dev/null; then
  echo "SEM_ACESSO versão $VERSAO (sem internet ou sem permissão no repositório)"; exit 0
fi

novas=$(git -C "$SKILL" rev-list --count HEAD..@{u} 2>/dev/null || echo 0)
if [ "$novas" = "0" ]; then
  echo "EM_DIA versão $VERSAO"; exit 0
fi

nova_versao=$(git -C "$SKILL" show @{u}:VERSAO 2>/dev/null || echo '?')

if [ "${1:-}" = "--aplicar" ]; then
  if [ -n "$(git -C "$SKILL" status --porcelain --untracked-files=no)" ]; then
    echo "ALTERADA arquivos da skill foram mudados neste computador; a atualização não foi feita para não apagar nada"; exit 1
  fi
  git -C "$SKILL" pull -q --ff-only && echo "ATUALIZADA de $VERSAO para $nova_versao" && exit 0
  echo "ALTERADA o git pull falhou; rode git -C \"$SKILL\" pull para ver o motivo"; exit 1
fi

echo "NOVA versão $nova_versao disponível (instalada: $VERSAO). O que mudou:"
git -C "$SKILL" log --format='  - %s' HEAD..@{u}
