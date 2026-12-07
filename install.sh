#!/usr/bin/env bash
# WifiATK local installer. Run from a cloned repository: bash install.sh
set -u

GREEN="\033[1;32m"
YELLOW="\033[1;33m"
RED="\033[1;31m"
CYAN="\033[1;36m"
RESET="\033[0m"

ok() { printf "${GREEN}[OK]${RESET} %s\n" "$1"; }
warn() { printf "${YELLOW}[!]${RESET} %s\n" "$1"; }
fail() { printf "${RED}[X]${RESET} %s\n" "$1"; }
info() { printf "${CYAN}[i]${RESET} %s\n" "$1"; }

if [ "$(id -u)" -eq 0 ]; then
  warn "Run install.sh as the normal Termux user, not root. Use 'wifiatk root' later."
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ ! -f "$SCRIPT_DIR/wifiatk/__main__.py" ]; then
  fail "Run this script from the WifiATK repository."
  exit 1
fi

if [ -n "${PREFIX:-}" ]; then
  BIN_DIR="$PREFIX/bin"
  SHARE_DIR="$PREFIX/share/wifiatk"
  COMPLETION_DIR="$PREFIX/share/bash-completion/completions"
else
  BIN_DIR="$HOME/.local/bin"
  SHARE_DIR="$HOME/.local/share/wifiatk"
  COMPLETION_DIR="$HOME/.local/share/bash-completion/completions"
fi

mkdir -p "$BIN_DIR" "$SHARE_DIR/vendor" "$COMPLETION_DIR" || {
  fail "Could not create $BIN_DIR"
  exit 1
}

PYTHON_BIN="${WIFIATK_PYTHON:-}"
if [ -z "$PYTHON_BIN" ]; then
  for candidate in python3.14 python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then
      PYTHON_BIN="$(command -v "$candidate")"
      break
    fi
  done
fi
if [ -z "$PYTHON_BIN" ]; then
  fail "Python not found. Install it with: pkg install python"
  exit 1
fi
ok "Python: $PYTHON_BIN"

# The engine directory is linked so the package finds it from any location.
if [ -d "$SCRIPT_DIR/vendor/wifux" ]; then
  rm -f "$SHARE_DIR/vendor/wifux"
  ln -s "$SCRIPT_DIR/vendor/wifux" "$SHARE_DIR/vendor/wifux" 2>/dev/null || true
fi

LAUNCHER="$BIN_DIR/wifiatk"
cat > "$LAUNCHER" <<EOF
#!/usr/bin/env bash
export PYTHONPATH="$SCRIPT_DIR\${PYTHONPATH:+:\$PYTHONPATH}"
export WIFIATK_REPO="$SCRIPT_DIR"
exec "$PYTHON_BIN" -m wifiatk "\$@"
EOF
chmod +x "$LAUNCHER"
ok "Installed command: $LAUNCHER"

cat > "$COMPLETION_DIR/wifiatk" <<'EOF'
_wifiatk_complete() {
  local cur prev
  cur="${COMP_WORDS[COMP_CWORD]}"
  prev="${COMP_WORDS[COMP_CWORD-1]}"
  local commands="guided menu scan attack auto sessions resume reports doctor help web config root engine terms update version about"
  local global="--lang --no-color --demo --yes --dry-run --verbose --non-interactive --help --version"
  if [ "$COMP_CWORD" -eq 1 ]; then
    COMPREPLY=( $(compgen -W "$commands $global" -- "$cur") )
    return 0
  fi
  case "$prev" in
    --lang) COMPREPLY=( $(compgen -W "fi en" -- "$cur") ); return 0 ;;
    --iface) COMPREPLY=( $(compgen -W "$(iw dev 2>/dev/null | awk '/Interface/ {print $2}')" -- "$cur") ); return 0 ;;
    --mode) COMPREPLY=( $(compgen -W "pixie brute pbc auto" -- "$cur") ); return 0 ;;
    --report-format) COMPREPLY=( $(compgen -W "html txt csv json" -- "$cur") ); return 0 ;;
  esac
  COMPREPLY=( $(compgen -W "$global" -- "$cur") )
}
complete -F _wifiatk_complete wifiatk
EOF
ok "Installed bash completion"

printf "\n"
printf "${GREEN}WifiATK is installed.${RESET}\n"
printf "  wifiatk doctor      check root, tools and the engine\n"
printf "  wifiatk             open the interactive menu (root only when needed)\n"
printf "  wifiatk root        run the whole session as root\n"
printf "  wifiatk web --demo  preview the dashboard without root\n"
printf "\n"
printf "${YELLOW}Safety:${RESET} only test networks you own or have written permission to test.\n"
if ! command -v python3.14 >/dev/null 2>&1 && ! python3 -c 'import sys; raise SystemExit(0 if sys.version_info[:2] >= (3, 14) else 1)' >/dev/null 2>&1; then
  warn "The WiFuX engine needs Python 3.14. Run: pkg upgrade -y && pkg install python"
fi
