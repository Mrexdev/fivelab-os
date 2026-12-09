# FiveLab AutoConfig

## Goal

One FiveLab OS experience that detects each PC and chooses a safe configuration profile. Hardware detection is read-only. It must never silently repartition disks, format drives, install kernel drivers, overclock, undervolt, change BIOS settings, or rebase the operating-system image.

## Two phases

1. **Before installation:** detect CPU/GPU and recommend the matching Bazzite image family. GPU vendor alone is not enough to distinguish modern NVIDIA open-module GPUs from legacy NVIDIA GPUs. If the model cannot be identified confidently, show the official Bazzite image picker and require the user to confirm.
2. **After installation / every boot:** detect CPU threads, RAM, GPUs, storage and network interfaces; create a local hardware profile; choose conservative UI and game recommendations. Do not change low-level settings automatically.

## Bazzite image selection

- AMD/Intel GPU only: standard KDE desktop image is the initial candidate.
- Modern NVIDIA (Turing or newer): `bazzite-nvidia-open` candidate.
- Legacy supported NVIDIA: `bazzite-nvidia` candidate.
- Hybrid graphics: detect all GPUs and ask which GPU is primary / used for games; do not assume the first PCI device is primary.
- Desktop vs handheld/HTPC image is a separate choice. FiveLab desktop targets KDE Desktop, not Steam Gaming Mode.

Bazzite's image variants and guidance can change. Re-check the official image picker and FAQ at build time.

## Runtime profiles

- RAM under 16 GiB: conservative background services, warn before heavy multitasking; never kill user apps.
- 16–31 GiB: balanced defaults.
- 32 GiB or more: high-headroom defaults, still no forced background memory clearing.
- CPU profile uses logical thread count and detected model; no fixed Ryzen 5 assumption.
- GPU profile uses vendor, model, driver and Vulkan capability where available; no forced overclock or undervolt.
- Storage profile identifies SSD/NVMe/HDD and free space; never auto-format or move game libraries.
- Display profile should read current resolution/refresh rate and offer suggestions; never force unsupported modes.

## Safety and UX

- Show a preview of proposed changes and why they are recommended.
- Separate reversible user-space preferences from driver/image changes.
- Require explicit confirmation for every system-level change.
- Keep a timestamped profile and a restore-defaults action.
- If hardware changes after install, explain whether a different Bazzite image is required. Do not silently rebase. Bazzite documents that switching to/from NVIDIA can require changing image variants.

## Current prototype

Run:

```bash
./autoconfig/detect_hardware.py
./autoconfig/detect_hardware.py --output hardware-report.json
```

This produces a read-only JSON report. It is an initial detector, not a production hardware compatibility oracle. The installer integration, model database, Vulkan/display probing and full UI confirmation flow remain future work.
