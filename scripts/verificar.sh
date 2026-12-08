#!/bin/bash
# Edição 360: confere (e, com --instalar, instala) tudo o que a edição usa neste Mac.
#   bash verificar.sh             -> só confere; sai 0 se está tudo pronto, 1 se falta algo, 2 se falta o Homebrew
#   bash verificar.sh --instalar  -> instala o que falta (menos o Homebrew, que pede a senha do Mac e a pessoa roda no Terminal)
# Cada linha começa com OK, FALTA, INSTALANDO ou AVISO, para o agente repassar em palavras simples.
# Tudo o que não é do Homebrew fica em ~/.edicao-360 (Python com o reconhecimento de voz) e na pasta motor/ da skill.
# Nunca usa sudo.

SKILL="$(cd "$(dirname "$0")/.." && pwd)"
CASA="${EDICAO360_HOME:-$HOME/.edicao-360}"
VENV="$CASA/venv"
INSTALAR=0
[ "${1:-}" = "--instalar" ] && INSTALAR=1
FALTOU=0

ok()    { printf 'OK      %s\n' "$1"; }
falta() { printf 'FALTA   %s\n' "$1"; FALTOU=1; }
inst()  { printf 'INSTALANDO %s\n' "$1"; }
aviso() { printf 'AVISO   %s\n' "$1"; }

if [ "$(uname -s)" != "Darwin" ]; then
  echo "FALTA   Este instalador é só para Mac."; exit 1
fi

# ---- Homebrew (base para ffmpeg, Node e Python) ----
for p in /opt/homebrew/bin /usr/local/bin; do
  [ -x "$p/brew" ] && case ":$PATH:" in *":$p:"*) ;; *) PATH="$p:$PATH" ;; esac
done
export PATH
if command -v brew >/dev/null 2>&1; then
  ok "Homebrew $(brew --version 2>/dev/null | head -1 | awk '{print $2}')"
else
  falta "Homebrew (instalador de programas do Mac). Precisa da senha do Mac, então a pessoa roda no Terminal:"
  echo '        /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
  echo "        Depois, rode de novo: bash \"$SKILL/scripts/verificar.sh\""
  exit 2
fi

brew_instalar() { # brew_instalar <fórmula> <descrição>
  if [ $INSTALAR -eq 1 ]; then
    inst "$2 (brew install $1)"
    brew install "$1" >/dev/null 2>&1 || { falta "$2: o brew install $1 falhou; rode no Terminal para ver o erro."; return 1; }
    return 0
  fi
  falta "$2 -> brew install $1"
  return 1
}

# ---- ffmpeg / ffprobe ----
if ! command -v ffmpeg >/dev/null 2>&1 || ! command -v ffprobe >/dev/null 2>&1; then
  brew_instalar ffmpeg "ffmpeg (corta, junta e exporta o vídeo)"
fi
if command -v ffmpeg >/dev/null 2>&1; then
  faltam_filtros=""
  filtros=$(ffmpeg -hide_banner -filters 2>/dev/null)
  for f in zoompan loudnorm overlay concat; do
    echo "$filtros" | grep -q " $f " || faltam_filtros="$faltam_filtros $f"
  done
  ffmpeg -hide_banner -encoders 2>/dev/null | grep -q h264_videotoolbox || faltam_filtros="$faltam_filtros h264_videotoolbox"
  ff_maior=$(ffmpeg -version | head -1 | awk '{print $3}' | cut -d. -f1 | tr -cd '0-9')
  if [ "${ff_maior:-0}" -lt 7 ]; then
    if [ $INSTALAR -eq 1 ]; then
      inst "ffmpeg mais novo (brew upgrade ffmpeg)"
      brew upgrade ffmpeg >/dev/null 2>&1 || brew install ffmpeg >/dev/null 2>&1
    else
      falta "ffmpeg $(ffmpeg -version | head -1 | awk '{print $3}') é antigo; a edição usa o 7 ou mais novo -> brew upgrade ffmpeg"
    fi
  fi
  if [ -n "$faltam_filtros" ]; then
    falta "ffmpeg sem:$faltam_filtros (use o do Homebrew: brew reinstall ffmpeg)"
  else
    ok "ffmpeg $(ffmpeg -version | head -1 | awk '{print $3}')"
  fi
fi

# ---- Node (motor das animações) ----
node_ok() { command -v node >/dev/null 2>&1 && [ "$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null)" -ge 18 ] 2>/dev/null; }
node_ok || brew_instalar node "Node.js 18 ou mais novo (motor das animações)"
node_ok && ok "Node $(node -v)"

# ---- Python 3.9+ (reconhecimento de voz) ----
PY=""
for c in python3.12 python3.11 python3.10 python3; do
  if command -v $c >/dev/null 2>&1 && $c -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then PY=$(command -v $c); break; fi
done
if [ -z "$PY" ]; then
  brew_instalar python@3.12 "Python 3.9 ou mais novo (reconhecimento de voz)" && PY="$(brew --prefix)/bin/python3.12"
fi
[ -n "$PY" ] && ok "Python $($PY -V 2>&1 | awk '{print $2}')"

# ---- faster-whisper num ambiente só da Edição 360 ----
if [ -x "$VENV/bin/python" ] && "$VENV/bin/python" -c "import faster_whisper" 2>/dev/null; then
  ok "Reconhecimento de voz (faster-whisper $("$VENV/bin/python" -c 'import faster_whisper; print(faster_whisper.__version__)'))"
elif [ -n "$PY" ]; then
  if [ $INSTALAR -eq 1 ]; then
    inst "Reconhecimento de voz (faster-whisper em $VENV)"
    mkdir -p "$CASA"
    { [ -x "$VENV/bin/python" ] || "$PY" -m venv "$VENV"; } && "$VENV/bin/python" -m pip install -q --upgrade pip >/dev/null 2>&1
    "$VENV/bin/python" -m pip install -q faster-whisper >/dev/null 2>&1 \
      && ok "Reconhecimento de voz instalado" \
      || falta "Reconhecimento de voz: o pip install faster-whisper falhou."
  else
    falta "Reconhecimento de voz (faster-whisper) -> será instalado em $VENV"
  fi
fi

# ---- modelo de voz "small" (~470 MB, baixado uma vez) ----
if [ -x "$VENV/bin/python" ] && "$VENV/bin/python" -c "import faster_whisper" 2>/dev/null; then
  if ls "$HOME/.cache/huggingface/hub" 2>/dev/null | grep -q "faster-whisper-small"; then
    ok "Modelo de voz \"small\" baixado"
  elif [ $INSTALAR -eq 1 ]; then
    inst "Modelo de voz \"small\" (~470 MB)"
    "$VENV/bin/python" -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8')" >/dev/null 2>&1 \
      && ok "Modelo de voz baixado" || falta "Modelo de voz: o download falhou (internet?)."
  else
    falta "Modelo de voz \"small\" (~470 MB) -> será baixado"
  fi
fi

# ---- bibliotecas do motor de animação + navegador do render ----
if node_ok; then
  desatualizado=0
  [ -d "$SKILL/motor/node_modules/remotion" ] && [ "$SKILL/motor/package-lock.json" -nt "$SKILL/motor/node_modules/.package-lock.json" ] && desatualizado=1
  if [ -d "$SKILL/motor/node_modules/remotion" ] && [ $desatualizado -eq 0 ]; then
    ok "Bibliotecas do motor de animação"
  elif [ $desatualizado -eq 1 ] && [ $INSTALAR -eq 0 ]; then
    falta "Bibliotecas do motor mudaram na atualização -> npm ci em $SKILL/motor"
  elif [ $INSTALAR -eq 1 ]; then
    inst "Bibliotecas do motor de animação (npm, ~320 MB)"
    (cd "$SKILL/motor" && npm ci --no-audit --no-fund >/dev/null 2>&1 || npm install --no-audit --no-fund >/dev/null 2>&1) \
      && ok "Bibliotecas instaladas" || falta "Bibliotecas do motor: o npm install falhou; rode em $SKILL/motor para ver o erro."
  else
    falta "Bibliotecas do motor de animação -> npm install em $SKILL/motor (~320 MB)"
  fi
  if [ -d "$SKILL/motor/node_modules/remotion" ]; then
    if [ $INSTALAR -eq 1 ] || ls "$SKILL/motor/node_modules/.remotion" >/dev/null 2>&1; then
      (cd "$SKILL/motor" && npx remotion browser ensure >/dev/null 2>&1) \
        && ok "Navegador do render" || falta "Navegador do render: npx remotion browser ensure falhou."
    else
      falta "Navegador do render (~100 MB) -> será baixado"
    fi
  fi
fi

# ---- espaço em disco ----
livre=$(df -m "$HOME" | awk 'NR==2{print $4}')
if [ "${livre:-0}" -lt 8000 ]; then
  aviso "Só $((livre / 1024)) GB livres. Uma aula de 25 min gera um arquivo de uns 3 GB; libere espaço antes de editar."
else
  ok "Espaço em disco: $((livre / 1024)) GB livres"
fi

if [ $FALTOU -eq 0 ]; then
  echo "PRONTO  Tudo instalado. Pode editar."
  exit 0
fi
exit 1
