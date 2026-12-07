#!/usr/bin/env bash
# WifiATK one-command installer for Termux.
# Usage: curl -sLo installer.sh https://raw.githubusercontent.com/flepo-hack/Wifiatk/main/installer.sh && bash installer.sh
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
  warn "Run this installer as the normal Termux user, not root. Use 'wifiatk root' later."
fi

REPO_URL="${WIFIATK_REPO_URL:-https://github.com/flepo-hack/Wifiatk.git}"
INSTALL_DIR="${WIFIATK_DIR:-$HOME/.local/share/wifiatk-src}"
TERMUX=0
if [ -n "${PREFIX:-}" ] && printf '%s' "$PREFIX" | grep -q 'com.termux'; then
  TERMUX=1
elif [ -d /data/data/com.termux/files/usr ]; then
  TERMUX=1
fi

printf "\n${GREEN}WifiATK installer${RESET}\n"
printf "A friendlier Termux front-end for the WiFuX WPS audit engine.\n\n"
printf "${YELLOW}Authorized use only.${RESET} Test only networks you own or have written permission to test.\n\n"

if [ "$TERMUX" -eq 1 ]; then
  if command -v pkg >/dev/null 2>&1; then
    info "Updating package lists..."
    pkg update -y >/dev/null 2>&1 || warn "pkg update reported an issue; continuing."
    info "Installing dependencies..."
    pkg install -y root-repo >/dev/null 2>&1 || true
    pkg install -y git python iw wireless-tools wpa-supplicant pixiewps >/dev/null 2>&1 || {
      warn "Some packages could not be installed. Run 'wifiatk doctor' afterwards."
    }
    pkg install -y sudo >/dev/null 2>&1 || true
    ok "Termux dependencies checked."

    if ! python3 -c 'import sys; raise SystemExit(0 if sys.version_info[:2] >= (3, 14) else 1)' >/dev/null 2>&1; then
      info "Installing Python 3.14 for the WiFuX engine..."
      if ! command -v uv >/dev/null 2>&1; then
        pkg install -y uv >/dev/null 2>&1 || true
      fi
      if ! command -v uv >/dev/null 2>&1; then
        pkg install -y python-pip >/dev/null 2>&1 || true
        python3 -m pip install --user uv >/dev/null 2>&1 || true
      fi
      if command -v uv >/dev/null 2>&1; then
        uv python install 3.14 >/dev/null 2>&1 || warn "Python 3.14 install failed. Run: wifiatk doctor --fix"
      else
        warn "uv not available. Run: pkg install uv && uv python install 3.14"
      fi
    fi
  else
    warn "pkg not found; skipping package installation."
  fi
else
  warn "Termux was not detected. The CLI still works; Wi-Fi scanning needs Termux and root."
fi

if ! command -v git >/dev/null 2>&1; then
  fail "git is required. Install it with: pkg install git"
  exit 1
fi

if [ -d "$INSTALL_DIR/.git" ]; then
  info "Updating existing checkout: $INSTALL_DIR"
  git -C "$INSTALL_DIR" pull --ff-only >/dev/null 2>&1 || warn "git pull failed; using the current checkout."
elif [ -d "$INSTALL_DIR" ] && [ -f "$INSTALL_DIR/install.sh" ]; then
  info "Using existing directory: $INSTALL_DIR"
else
  info "Cloning WifiATK into $INSTALL_DIR"
  mkdir -p "$(dirname "$INSTALL_DIR")"
  git clone --depth 1 "$REPO_URL" "$INSTALL_DIR" || {
    fail "Clone failed. Check your network and the repository URL."
    exit 1
  }
fi

if [ ! -f "$INSTALL_DIR/install.sh" ]; then
  fail "install.sh not found in $INSTALL_DIR"
  exit 1
fi

bash "$INSTALL_DIR/install.sh" || {
  fail "Local setup failed."
  exit 1
}

printf "\n${GREEN}All done.${RESET}\n"
printf "Next steps:\n"
printf "  1. wifiatk doctor\n"
printf "  2. wifiatk                  (menu; asks root only when needed)\n"
printf "  3. wifiatk root             (optional: whole session as root)\n"
printf "  4. wifiatk web --demo       (preview the dashboard without root)\n"
printf "\n"
printf "Read the guide: wifiatk help\n"
