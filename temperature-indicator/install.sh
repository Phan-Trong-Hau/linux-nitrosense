#!/bin/bash
# Installs the CPU/GPU tray indicators for the current user (do not run as root).
set -e

if [ "$EUID" -eq 0 ]; then
    echo "Error: run this as your normal user, without sudo."
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
UNIT_DIR="$HOME/.config/systemd/user"

if ! /usr/bin/python3 -c 'import cairo, dasbus; from gi.repository import GLib' 2>/dev/null; then
    echo "Error: missing Python packages. On Pop!_OS / Ubuntu run:"
    echo "  sudo apt install python3-dasbus python3-cairo python3-gi"
    exit 1
fi

install -Dm755 "$SCRIPT_DIR/temperature-indicator" "$HOME/.local/bin/temperature-indicator"
install -Dm644 "$SCRIPT_DIR/temperature-indicator.service" "$UNIT_DIR/temperature-indicator.service"
install -Dm644 "$SCRIPT_DIR/temperature-gpu-indicator.service" "$UNIT_DIR/temperature-gpu-indicator.service"

systemctl --user daemon-reload
systemctl --user enable temperature-indicator.service temperature-gpu-indicator.service
systemctl --user restart temperature-indicator.service temperature-gpu-indicator.service
echo "Temperature indicators installed."
