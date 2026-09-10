#!/bin/bash
set -e

if [ "$EUID" -ne 0 ]; then
    echo "Error: Please run with root privileges: sudo ./install.sh"
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=== ACER NITRO 5 FAN & KEYBOARD CONTROLLER INSTALLER ==="

# 1. Install fan command
echo "[1/4] Installing 'fan' command to /usr/local/bin..."
cp "$SCRIPT_DIR/fan.py" /usr/local/bin/fan
chmod 755 /usr/local/bin/fan

# 2. Install keyboard backlight script
echo "[2/4] Installing keyboard backlight script to /usr/local/bin..."
cp "$SCRIPT_DIR/turn_off_kbd.py" /usr/local/bin/turn_off_kbd.py
chmod 755 /usr/local/bin/turn_off_kbd.py

# 3. Configure ec_sys kernel module autoloading
echo "[3/4] Configuring ec_sys kernel module..."
echo "ec_sys" > /etc/modules-load.d/ec_sys.conf
echo "options ec_sys write_support=1" > /etc/modprobe.d/ec_sys.conf

# 4. Install systemd service for boot turn-off
echo "[4/4] Installing turn-off-kbd systemd service..."
cp "$SCRIPT_DIR/turn-off-kbd.service" /etc/systemd/system/turn-off-kbd.service
systemctl daemon-reload
systemctl enable turn-off-kbd.service
systemctl start turn-off-kbd.service

echo ""
echo "=== INSTALLATION COMPLETED SUCCESSFULLY! ==="
echo "Usage:"
echo "  sudo fan         -> Open interactive control menu"
echo "  sudo fan max     -> Force fans to 100% (Turbo)"
echo "  sudo fan auto    -> Revert fans to dynamic auto mode"
echo "  sudo fan kbd-off -> Turn off keyboard backlight"
echo "  sudo fan kbd-on  -> Turn on keyboard backlight"
echo "  sudo fan status  -> Display temperature and fan RPM"
