#!/usr/bin/env bash
# Remove the WifiATK command and local data.
set -u

GREEN="\033[1;32m"
YELLOW="\033[1;33m"
RESET="\033[0m"
ok() { printf "${GREEN}[OK]${RESET} %s\n" "$1"; }
warn() { printf "${YELLOW}[!]${RESET} %s\n" "$1"; }

if [ -n "${PREFIX:-}" ]; then
  BIN_DIR="$PREFIX/bin"
  SHARE_DIR="$PREFIX/share/wifiatk"
  COMPLETION="$PREFIX/share/bash-completion/completions/wifiatk"
else
  BIN_DIR="$HOME/.local/bin"
  SHARE_DIR="$HOME/.local/share/wifiatk"
  COMPLETION="$HOME/.local/share/bash-completion/completions/wifiatk"
fi

rm -f "$BIN_DIR/wifiatk" && ok "Removed $BIN_DIR/wifiatk"
rm -f "$COMPLETION" && ok "Removed shell completion"
rm -rf "$SHARE_DIR" && ok "Removed $SHARE_DIR"

if [ "${1:-}" = "--purge" ]; then
  rm -rf "$HOME/.config/wifiatk" "$HOME/.local/share/wifiatk" "$HOME/.cache/wifiatk"
  ok "Removed local config, logs and cache."
  warn "Reports in $HOME/.local/share/wifiatk were kept. Remove them manually if you want."
else
  warn "Config and logs were kept. Use --purge to remove them."
  warn "Reports in $HOME/.local/share/wifiatk were not touched."
fi

printf "\nThe source directory was not removed. Delete it manually if needed.\n"
