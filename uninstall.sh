#!/bin/bash
set -e

if [ "$EUID" -ne 0 ]; then
    echo "Error: Please run with root privileges: sudo ./uninstall.sh"
    exit 1
fi

echo "=== UNINSTALLING ACER NITRO 5 CONTROLLER ==="

# 1. Stop and remove systemd service
echo "[1/3] Removing systemd service..."
systemctl stop turn-off-kbd.service 2>/dev/null || true
systemctl disable turn-off-kbd.service 2>/dev/null || true
rm -f /etc/systemd/system/turn-off-kbd.service
systemctl daemon-reload

# 2. Remove executables
echo "[2/3] Removing binaries from /usr/local/bin..."
rm -f /usr/local/bin/fan
rm -f /usr/local/bin/turn_off_kbd.py

# 3. Remove ec_sys configuration
echo "[3/3] Removing ec_sys configuration..."
rm -f /etc/modules-load.d/ec_sys.conf
rm -f /etc/modprobe.d/ec_sys.conf

echo "=== UNINSTALLATION COMPLETED! ==="
