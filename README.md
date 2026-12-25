# Acer Nitro 5 (AN515-56) Linux Fan & Backlight Controller

A lightweight, zero-bloat, direct hardware controller for **Acer Nitro 5 (AN515-56)** on Linux. Replaces proprietary Acer NitroSense without running heavy background daemons or requiring unstable out-of-tree kernel drivers.

---

## ✨ Features

- 🍃 **Fan Auto Mode**: Restores dynamic fan speed control managed by BIOS/EC.
- 🌤 **Fan Mid Mode**: Manual 50% CPU/GPU fan duty. Applies immediately when requested, regardless of temperature.
- 🔥 **Fan Max (Turbo) Mode**: Forces CPU & GPU fans to 100% speed for heavy workloads/gaming.
- ⚫ **Keyboard Backlight Turn-Off on Boot**: Systemd service that automatically turns off the red keyboard backlight upon booting/logging into Linux (0% brightness).
- 🔴 **Keyboard Backlight Control**: Toggle keyboard backlight on (100%) or off (0%) via CLI or interactive menu.
- ⚡ **No Sudo / No Password Needed**: Easily configured with passwordless privileges for seamless terminal and keybinding usage.
- 📊 **Telemetry**: Real-time readout of CPU/GPU temperature sensors and actual fan RPM.
- 🌿 **Zero Background Overhead**: Uses Linux in-tree `ec_sys` driver. Consumes 0% CPU and 0 MB RAM when idle.

---

## 🛠️ Hardware Register Map (AN515-56)

This project interacts directly with the Acer Embedded Controller (EC) via `/sys/kernel/debug/ec/ec0/io`:

| Address | Function | Values |
|---|---|---|
| `0x19` | Keyboard Backlight Brightness | `0x00` (0% / Off), `0x64` (100% / On) |
| `0x21` | GPU Fan Mode Control | `0x10` (Auto), `0x20` (Turbo/Max), `0x30` (Manual) |
| `0x22` | CPU Fan Mode Control | `0x04` (Auto), `0x08` (Turbo/Max), `0x0C` (Manual) |
| `0x37`, `0x3A` | CPU / GPU manual fan duty | 0–100 (%) |
| `0x2C` | Performance Profile | `0x01` (Default), `0x04` (Extreme) |
| `0x13`, `0x14` | CPU Fan RPM | Low byte `0x14` << 8 \| High byte `0x13` |
| `0x15`, `0x16` | GPU Fan RPM | Low byte `0x16` << 8 \| High byte `0x15` |
| `0xB0` | CPU Temperature | Integer (°C) |
| `0xB6` | GPU Temperature | Integer (°C) |

---

## 🚀 Installation

Clone this repository and run the installer once:

```bash
git clone https://github.com/Phan-Trong-Hau/linux-nitrosense.git
cd linux-nitrosense
sudo ./install.sh
```

The installer will:
1. Install the `fan` command to `/usr/local/bin/fan`.
2. Configure passwordless execution so you can run `fan` without `sudo`.
3. Configure `ec_sys` module with write permissions (`write_support=1`).
4. Enable `turn-off-kbd.service` to turn off the backlight automatically at startup.

---

## 📖 Usage

You do **NOT** need `sudo` to run these commands:

### Interactive Menu
```bash
fan
```

```text
==================================================
     ACER NITRO 5 FAN & KEYBOARD CONTROLLER      
==================================================
  • Temperature:   CPU: 48°C  |  GPU: 38°C
  • Fan Speed:     CPU: 2100 RPM  |  GPU: 2000 RPM
  • Fan Profile:   🍃 AUTO (Dynamic)
  • Keyboard LED:  ⚫ OFF (0%)
==================================================
  [1] Force Fan MAX (100% Turbo for gaming/render)
  [2] Revert Fan to AUTO (Quiet / Temperature-based)
  [3] Turn OFF Keyboard Backlight (0%)
  [4] Turn ON Keyboard Backlight (100%)
  [5] Refresh Status
  [6] Fan MID (50%)
  [0] Exit
```

### Direct CLI Commands
```bash
# Fan control
fan max       # Spin fans at 100% (Turbo)
fan mid       # Set fans to 50%
fan auto      # Revert fans to automatic mode
fan status    # Display temperatures and fan RPM

# Keyboard backlight control
fan kbd-off   # Turn off keyboard backlight (0%)
fan kbd-on    # Turn on keyboard backlight (100%)
```

---

## 🌡️ Temperature Tray Indicators

Two tray icons for the COSMIC panel (or any StatusNotifierItem tray): CPU (`60C`) and GPU (`42G`), refreshed every 2 seconds. Green is below 60°C, yellow is 60–79°C, red is 80°C and above. Click an icon for details.

`sudo ./install.sh` installs them for your user. To install only the indicators:

```bash
sudo apt install python3-dasbus python3-cairo python3-gi
./temperature-indicator/install.sh     # without sudo
```

Unlike the `fan` command, these run in the background as systemd user services.

If the GPU icon shows `--G`:

1. Run `nvidia-smi`. If it fails, the NVIDIA driver is not loaded. After a kernel update, `dkms status` must list `nvidia` for the kernel shown by `uname -r`.
2. If `nvidia-smi` works, restart the icon: `systemctl --user restart temperature-gpu-indicator`.

NVIDIA driver 620 reports temperatures with decimals (`41.97`), which older copies of this script could not parse.

---

## 🗑️ Uninstallation

To remove all scripts and services:

```bash
sudo ./uninstall.sh
```

---

## 📄 License
MIT License.

Manual mode register reference: [acer-nitro-control driver](https://github.com/Totsamuychel/acer-nitro-control/blob/main/driver/acer-nitro-ec.c). `fan off` is an alias for AUTO; it does not stop the fans.
