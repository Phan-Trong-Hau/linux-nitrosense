#!/bin/bash
set -e

if [ "$EUID" -ne 0 ]; then
    echo "Error: Please run with root privileges: sudo ./uninstall.sh"
    exit 1
fi

echo "=== UNINSTALLING ACER NITRO 5 CONTROLLER ==="

# 1. Stop and remove systemd service
echo "[1/4] Removing systemd service..."
systemctl stop turn-off-kbd.service 2>/dev/null || true
systemctl disable turn-off-kbd.service 2>/dev/null || true
rm -f /etc/systemd/system/turn-off-kbd.service
systemctl daemon-reload

# 2. Remove executables and shared directory
echo "[2/4] Removing binaries from /usr/local/bin..."
rm -f /usr/local/bin/fan
rm -f /usr/local/bin/turn_off_kbd.py
rm -rf /usr/local/share/linux-nitrosense

# 3. Remove sudoers rule
echo "[3/4] Removing sudoers rule..."
rm -f /etc/sudoers.d/fan

# 4. Remove ec_sys configuration
echo "[4/4] Removing ec_sys configuration..."
rm -f /etc/modules-load.d/ec_sys.conf
rm -f /etc/modprobe.d/ec_sys.conf

echo "=== UNINSTALLATION COMPLETED! ==="
