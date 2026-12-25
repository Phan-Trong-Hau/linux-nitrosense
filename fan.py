#!/usr/bin/env python3
"""
Acer Nitro 5 (AN515-56) Linux Fan & Keyboard Controller
Controls CPU/GPU fan modes and keyboard backlight via direct EC registers.
"""
import os
import sys
import time

if os.geteuid() != 0:
    print("Error: Root privileges required. Run with: sudo fan")
    sys.exit(1)

def init_ec():
    ec_path = "/sys/kernel/debug/ec/ec0/io"
    if not os.path.exists(ec_path):
        os.system("modprobe -r ec_sys 2>/dev/null")
        os.system("modprobe ec_sys write_support=1 2>/dev/null")
        time.sleep(0.4)
    if not os.path.exists(ec_path):
        print(f"Error: Unable to access EC interface at {ec_path}")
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
    if cpu_mode == 0x0C and gpu_mode == 0x30:
        mode = ("🌤 MID (50%)" if buf[0x37] == buf[0x3A] == 50 else
                f"MANUAL (CPU {buf[0x37]}% / GPU {buf[0x3A]}%)")
    elif is_max:
        mode = "🔥 MAX (TURBO 100%)"
    else:
        mode = "🍃 AUTO (Dynamic)"
    return {
        "cpu_rpm": cpu_rpm,
        "gpu_rpm": gpu_rpm,
        "cpu_temp": cpu_temp,
        "gpu_temp": gpu_temp,
        "mode": mode,
        "kbd": "🔴 ON (100%)" if kbd_bright > 0 else "⚫ OFF (0%)",
        "kbd_bright": kbd_bright
    }

def set_fan_max(f):
    f.seek(0x21); f.write(bytes([0x20])) # GPU Turbo
    f.seek(0x22); f.write(bytes([0x08])) # CPU Turbo
    f.seek(0x2C); f.write(bytes([0x04])) # Nitro Extreme Mode
    f.flush()

def set_fan_mid(f):
    # Manual mode/speed registers shared by the AN515-56 family.
    try:
        f.seek(0x2C); f.write(bytes([0x01])) # Default performance profile
        f.seek(0x37); f.write(bytes([50]))   # CPU target duty (%)
        f.seek(0x3A); f.write(bytes([50]))   # GPU target duty (%)
        f.seek(0x22); f.write(bytes([0x0C])) # CPU Manual
        f.seek(0x21); f.write(bytes([0x30])) # GPU Manual
        f.flush()
        info = read_status(f)
        if info["mode"] != "🌤 MID (50%)":
            raise OSError("EC did not retain MID settings")
    except (OSError, ValueError):
        set_fan_auto(f)
        raise
    print("✓ Fan set to MID (50%)!")
    return True


def set_fan_auto(f):
    f.seek(0x21); f.write(bytes([0x10])) # GPU Auto
    f.seek(0x22); f.write(bytes([0x04])) # CPU Auto
    f.seek(0x2C); f.write(bytes([0x01])) # Nitro Default Mode
    f.flush()

def set_kbd_off(f):
    f.seek(0x19); f.write(bytes([0x00])) # 0% brightness
    f.flush()

def set_kbd_on(f):
    f.seek(0x19); f.write(bytes([0x64])) # 100% brightness (0x64 = 100)
    f.flush()

def print_banner(info):
    print("\n" + "="*50)
    print("     ACER NITRO 5 FAN & KEYBOARD CONTROLLER      ")
    print("="*50)
    print(f"  • Temperature:   CPU: {info['cpu_temp']}°C  |  GPU: {info['gpu_temp']}°C")
    print(f"  • Fan Speed:     CPU: {info['cpu_rpm']} RPM  |  GPU: {info['gpu_rpm']} RPM")
    print(f"  • Fan Profile:   {info['mode']}")
    print(f"  • Keyboard LED:  {info['kbd']}")
    print("="*50)

def interactive_menu(f):
    while True:
        info = read_status(f)
        print_banner(info)
        print("  [1] Force Fan MAX (100% Turbo for gaming/render)")
        print("  [2] Revert Fan to AUTO (Quiet / Temperature-based)")
        print("  [3] Turn OFF Keyboard Backlight (0%)")
        print("  [4] Turn ON Keyboard Backlight (100%)")
        print("  [5] Refresh Status")
        print("  [6] Fan MID (50%)")
        print("  [0] Exit")
        print("-" * 50)
        try:
            choice = input("👉 Enter choice [0-6]: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting.")
            break

        if choice == "1":
            set_fan_max(f)
            print("\n>> Fans set to MAX (Turbo)! Spinning up...")
            time.sleep(1)
        elif choice == "2":
            set_fan_auto(f)
            print("\n>> Fans set to AUTO! Slowing down to quiet mode...")
            time.sleep(1)
        elif choice == "3":
            set_kbd_off(f)
            print("\n>> Keyboard backlight turned OFF (0%)!")
            time.sleep(0.8)
        elif choice == "4":
            set_kbd_on(f)
            print("\n>> Keyboard backlight turned ON (100%)!")
            time.sleep(0.8)
        elif choice == "6":
            set_fan_mid(f)
            time.sleep(1)
        elif choice == "5":
            time.sleep(0.3)
        elif choice in ("0", "q", "exit"):
            print("\nExited.")
            break

def main():
    f = init_ec()
    try:
        if len(sys.argv) > 1:
            arg = sys.argv[1].lower()
            if arg in ("1", "max", "on", "turbo"):
                set_fan_max(f)
                print("✓ Fan set to MAX (Turbo 100%)!")
            elif arg in ("6", "mid", "medium"):
                if not set_fan_mid(f):
                    sys.exit(1)
            elif arg in ("2", "auto", "off", "default"):
                set_fan_auto(f)
                print("✓ Fan reverted to AUTO mode!")
            elif arg in ("3", "kbd-off", "light-off", "kbdoff"):
                set_kbd_off(f)
                print("✓ Keyboard backlight turned OFF (0%)!")
            elif arg in ("4", "kbd-on", "light-on", "kbdon"):
                set_kbd_on(f)
                print("✓ Keyboard backlight turned ON (100%)!")
            elif arg in ("5", "status", "info"):
                info = read_status(f)
                print_banner(info)
            else:
                print("Usage: fan [max | mid | auto | kbd-off | kbd-on | status]")
        else:
            interactive_menu(f)
    finally:
        f.close()

if __name__ == "__main__":
    main()
