#!/usr/bin/env python3
"""
Turn off keyboard backlight on Acer Nitro 5 (AN515-56)
Sets EC register 0x19 to 0x00 (0% brightness).
"""
import os
import sys
import time

if os.geteuid() != 0:
    print("Error: Root privileges required")
    sys.exit(1)

if not os.path.exists("/sys/kernel/debug/ec/ec0/io"):
    os.system("modprobe -r ec_sys 2>/dev/null")
    os.system("modprobe ec_sys write_support=1 2>/dev/null")
    time.sleep(0.3)

ec_path = "/sys/kernel/debug/ec/ec0/io"
if os.path.exists(ec_path):
    try:
        with open(ec_path, "r+b", buffering=0) as f:
            f.seek(0x19)
            f.write(bytes([0x00]))
            f.flush()
            print("✓ Keyboard backlight turned off successfully (Brightness = 0%)!")
    except Exception as e:
        print(f"Error writing to EC: {e}")
else:
    print(f"Error: EC interface not found at {ec_path}")
