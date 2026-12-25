#!/bin/bash
# Removes the CPU/GPU tray indicators of the current user (do not run as root).
set -e

if [ "$EUID" -eq 0 ]; then
    echo "Error: run this as your normal user, without sudo."
    exit 1
fi

systemctl --user disable --now temperature-indicator.service temperature-gpu-indicator.service 2>/dev/null || true
rm -f "$HOME/.config/systemd/user/temperature-indicator.service"
rm -f "$HOME/.config/systemd/user/temperature-gpu-indicator.service"
rm -f "$HOME/.local/bin/temperature-indicator"
systemctl --user daemon-reload
echo "Temperature indicators removed."
