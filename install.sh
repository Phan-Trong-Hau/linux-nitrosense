#!/bin/bash
set -e

if [ "$EUID" -ne 0 ]; then
    echo "Vui long chay voi quyen root: sudo ./install.sh"
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=== CAI DAT BO DIEU KHIEN QUAT & BAN PHIM ACER NITRO 5 ==="

# 1. Cai dat fan command
echo "[1/4] Cai dat lenh 'fan' vao /usr/local/bin..."
cp "$SCRIPT_DIR/fan.py" /usr/local/bin/fan
chmod 755 /usr/local/bin/fan

# 2. Cai dat script tat den ban phim
echo "[2/4] Cai dat script tat den ban phim vao /usr/local/bin..."
cp "$SCRIPT_DIR/turn_off_kbd.py" /usr/local/bin/turn_off_kbd.py
chmod 755 /usr/local/bin/turn_off_kbd.py

# 3. Cau hinh tu dong nap kernel module ec_sys
echo "[3/4] Cau hinh kernel module ec_sys..."
echo "ec_sys" > /etc/modules-load.d/ec_sys.conf
echo "options ec_sys write_support=1" > /etc/modprobe.d/ec_sys.conf

# 4. Cai dat systemd service tat den khi khoi dong
echo "[4/4] Cai dat systemd service turn-off-kbd..."
cp "$SCRIPT_DIR/turn-off-kbd.service" /etc/systemd/system/turn-off-kbd.service
systemctl daemon-reload
systemctl enable turn-off-kbd.service
systemctl start turn-off-kbd.service

echo ""
echo "=== HOAN TAT CAI DAT! ==="
echo "Su dung:"
echo "  sudo fan         -> Menu dieu khien truc quan"
echo "  sudo fan max     -> Bat quat 100% (Turbo)"
echo "  sudo fan auto    -> Dua quat ve tu dong em ai"
echo "  sudo fan kbd-off -> Tat den ban phim"
echo "  sudo fan kbd-on  -> Bat den ban phim"
echo "  sudo fan status  -> Xem nhiet do va toc do quat"
