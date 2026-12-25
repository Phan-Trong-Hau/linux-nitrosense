#!/bin/bash
set -e

if [ "$EUID" -ne 0 ]; then
    echo "Error: Please run with root privileges: sudo ./install.sh"
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=== ACER NITRO 5 FAN & KEYBOARD CONTROLLER INSTALLER ==="

# 1. Install fan command
echo "[1/5] Installing 'fan' command to /usr/local/bin..."
cat << 'BIN' > /usr/local/bin/fan
#!/usr/bin/env python3
import sys
import os

if os.geteuid() != 0:
    args = ['sudo', '/usr/local/bin/fan'] + sys.argv[1:]
    os.execvp('sudo', args)

exec(open('/usr/local/share/linux-nitrosense/fan.py').read())
BIN
chmod 755 /usr/local/bin/fan

mkdir -p /usr/local/share/linux-nitrosense
cp "$SCRIPT_DIR/fan.py" /usr/local/share/linux-nitrosense/fan.py
chmod 755 /usr/local/share/linux-nitrosense/fan.py

# 2. Configure passwordless execution (NOPASSWD) for fan command
echo "[2/5] Configuring passwordless sudo for 'fan'..."
echo "%sudo ALL=(ALL) NOPASSWD: /usr/local/bin/fan" > /etc/sudoers.d/fan
echo "%wheel ALL=(ALL) NOPASSWD: /usr/local/bin/fan" >> /etc/sudoers.d/fan 2>/dev/null || true
if [ -n "$SUDO_USER" ]; then
    echo "$SUDO_USER ALL=(ALL) NOPASSWD: /usr/local/bin/fan" >> /etc/sudoers.d/fan
fi
chmod 0440 /etc/sudoers.d/fan

# 3. Install keyboard backlight script
echo "[3/5] Installing keyboard backlight script to /usr/local/bin..."
cp "$SCRIPT_DIR/turn_off_kbd.py" /usr/local/bin/turn_off_kbd.py
chmod 755 /usr/local/bin/turn_off_kbd.py

# 4. Configure ec_sys kernel module autoloading
echo "[4/5] Configuring ec_sys kernel module..."
echo "ec_sys" > /etc/modules-load.d/ec_sys.conf
echo "options ec_sys write_support=1" > /etc/modprobe.d/ec_sys.conf

# 5. Install systemd service for boot turn-off
echo "[5/5] Installing turn-off-kbd systemd service..."
cp "$SCRIPT_DIR/turn-off-kbd.service" /etc/systemd/system/turn-off-kbd.service
systemctl daemon-reload
systemctl enable turn-off-kbd.service
systemctl start turn-off-kbd.service

# Optional: CPU/GPU temperature tray indicators, installed for the calling user
if [ -n "$SUDO_USER" ] && [ "$SUDO_USER" != "root" ]; then
    echo "[extra] Installing temperature tray indicators for $SUDO_USER..."
    if command -v apt-get >/dev/null; then
        apt-get install -y python3-dasbus python3-cairo python3-gi || true
    fi
    if ! sudo -u "$SUDO_USER" -H XDG_RUNTIME_DIR="/run/user/$(id -u "$SUDO_USER")" \
        "$SCRIPT_DIR/temperature-indicator/install.sh"; then
        echo "Warning: tray indicators were not installed; the fan tool is unaffected."
    fi
fi

echo ""
echo "=== INSTALLATION COMPLETED SUCCESSFULLY! ==="
echo "You can now run 'fan' directly without sudo or passwords:"
echo "  fan         -> Open interactive control menu"
echo "  fan max     -> Force fans to 100% (Turbo)"
echo "  fan mid     -> Set fans to 50%"
echo "  fan auto    -> Revert fans to dynamic auto mode"
echo "  fan kbd-off -> Turn off keyboard backlight"
echo "  fan kbd-on  -> Turn on keyboard backlight"
echo "  fan status  -> Display temperature and fan RPM"
