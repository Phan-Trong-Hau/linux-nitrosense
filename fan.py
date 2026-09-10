#!/usr/bin/env python3
"""
Acer Nitro 5 (AN515-56) Linux Fan & Keyboard Controller
Controls CPU/GPU fan modes and keyboard backlight via direct EC registers.
"""
import os
import sys
import time

if os.geteuid() != 0:
    print("Vui long chay voi quyen root: sudo fan")
    sys.exit(1)

def init_ec():
    ec_path = "/sys/kernel/debug/ec/ec0/io"
    if not os.path.exists(ec_path):
        os.system("modprobe -r ec_sys 2>/dev/null")
        os.system("modprobe ec_sys write_support=1 2>/dev/null")
        time.sleep(0.4)
    if not os.path.exists(ec_path):
        print("Loi: Khong the truy cap giao dien EC tai", ec_path)
        sys.exit(1)
    return open(ec_path, "r+b", buffering=0)

def read_status(f):
    f.seek(0)
    buf = f.read(256)
    cpu_rpm = (buf[0x14] << 8) | buf[0x13]
    gpu_rpm = (buf[0x16] << 8) | buf[0x15]
    cpu_temp = buf[0xB0]
    gpu_temp = buf[0xB6]
    gpu_mode = buf[0x21]
    cpu_mode = buf[0x22]
    kbd_bright = buf[0x19]
    is_max = (cpu_mode == 0x08 or gpu_mode == 0x20)
    return {
        "cpu_rpm": cpu_rpm,
        "gpu_rpm": gpu_rpm,
        "cpu_temp": cpu_temp,
        "gpu_temp": gpu_temp,
        "mode": "🔥 MAX (TURBO 100%)" if is_max else "🍃 AUTO (Tự động êm ái)",
        "kbd": "🔴 Đang BẬT" if kbd_bright > 0 else "⚫ Đang TẮT (0%)",
        "kbd_bright": kbd_bright
    }

def set_fan_max(f):
    f.seek(0x21); f.write(bytes([0x20])) # GPU Turbo
    f.seek(0x22); f.write(bytes([0x08])) # CPU Turbo
    f.seek(0x2C); f.write(bytes([0x04])) # Extreme performance mode
    f.flush()

def set_fan_auto(f):
    f.seek(0x21); f.write(bytes([0x10])) # GPU Auto
    f.seek(0x22); f.write(bytes([0x04])) # CPU Auto
    f.seek(0x2C); f.write(bytes([0x01])) # Default mode
    f.flush()

def set_kbd_off(f):
    f.seek(0x19); f.write(bytes([0x00])) # 0% brightness
    f.flush()

def set_kbd_on(f):
    f.seek(0x19); f.write(bytes([0x64])) # 100% brightness (0x64 = 100)
    f.flush()

def print_banner(info):
    print("\n" + "="*48)
    print("      ĐIỀU KHIỂN QUẠT & BÀN PHÍM ACER NITRO 5     ")
    print("="*48)
    print(f"  • Nhiệt độ:       CPU: {info['cpu_temp']}°C  |  GPU: {info['gpu_temp']}°C")
    print(f"  • Tốc độ quạt:    CPU: {info['cpu_rpm']} RPM  |  GPU: {info['gpu_rpm']} RPM")
    print(f"  • Chế độ quạt:    {info['mode']}")
    print(f"  • Đèn bàn phím:   {info['kbd']}")
    print("="*48)

def interactive_menu(f):
    while True:
        info = read_status(f)
        print_banner(info)
        print("  [1] BẬT quạt TỐI ĐA (Ép chạy 100% khi chơi game)")
        print("  [2] TẮT ép quạt -> Trở về TỰ ĐỘNG (Êm ái)")
        print("  [3] TẮT ĐÈN bàn phím ngay lập tức (0%)")
        print("  [4] BẬT LẠI ĐÈN bàn phím (100%)")
        print("  [5] Làm mới")
        print("  [0] Thoát")
        print("-" * 48)
        try:
            choice = input("👉 Nhập lựa chọn [0-5]: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nĐã thoát.")
            break

        if choice == "1":
            set_fan_max(f)
            print("\n>> ĐÃ BẬT QUẠT MAX!")
            time.sleep(1)
        elif choice == "2":
            set_fan_auto(f)
            print("\n>> ĐÃ CHUYỂN VỀ TỰ ĐỘNG!")
            time.sleep(1)
        elif choice == "3":
            set_kbd_off(f)
            print("\n>> ĐÃ TẮT ĐÈN BÀN PHÍM!")
            time.sleep(0.8)
        elif choice == "4":
            set_kbd_on(f)
            print("\n>> ĐÃ BẬT ĐÈN BÀN PHÍM!")
            time.sleep(0.8)
        elif choice == "5":
            time.sleep(0.3)
        elif choice in ("0", "q", "exit"):
            print("\nĐã thoát. Chúc bạn làm việc vui vẻ!")
            break

def main():
    f = init_ec()
    try:
        if len(sys.argv) > 1:
            arg = sys.argv[1].lower()
            if arg in ("1", "max", "on", "turbo"):
                set_fan_max(f)
                print("✓ Đã BẬT QUẠT MAX (100%)!")
            elif arg in ("2", "auto", "off", "default"):
                set_fan_auto(f)
                print("✓ Đã chuyển quạt về TỰ ĐỘNG (Êm ái)!")
            elif arg in ("3", "kbd-off", "light-off", "kbdoff"):
                set_kbd_off(f)
                print("✓ Đã TẮT ĐÈN BÀN PHÍM (0%)!")
            elif arg in ("4", "kbd-on", "light-on", "kbdon"):
                set_kbd_on(f)
                print("✓ Đã BẬT ĐÈN BÀN PHÍM (100%)!")
            elif arg in ("5", "status", "info"):
                info = read_status(f)
                print_banner(info)
            else:
                print("Lệnh: fan [max | auto | kbd-off | kbd-on | status]")
        else:
            interactive_menu(f)
    finally:
        f.close()

if __name__ == "__main__":
    main()
