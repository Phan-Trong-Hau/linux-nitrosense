#!/bin/bash
set -e

if [ "$EUID" -ne 0 ]; then
    echo "Vui long chay voi quyen root: sudo ./uninstall.sh"
    exit 1
fi

echo "=== GO BO BO DIEU KHIEN QUAT & BAN PHIM ACER NITRO 5 ==="

# 1. Dung va go bo systemd service
echo "[1/3] Go bo systemd service..."
systemctl stop turn-off-kbd.service 2>/dev/null || true
systemctl disable turn-off-kbd.service 2>/dev/null || true
rm -f /etc/systemd/system/turn-off-kbd.service
systemctl daemon-reload

# 2. Xoa cac file thuc thi
echo "[2/3] Xoa cac file chuong trinh trong /usr/local/bin..."
rm -f /usr/local/bin/fan
rm -f /usr/local/bin/turn_off_kbd.py

# 3. Xoa cau hinh ec_sys
echo "[3/3] Xoa cau hinh ec_sys..."
rm -f /etc/modules-load.d/ec_sys.conf
rm -f /etc/modprobe.d/ec_sys.conf

echo "=== DA GO BO HOAN TAT! ==="
