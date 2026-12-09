#!/usr/bin/env bash
# Read-only inventory helper. Does not install, format, partition, or modify anything.
set -u
printf '\n=== FiveLab OS hardware report (read-only) ===\n'
printf '\n-- CPU --\n'
if command -v lscpu >/dev/null 2>&1; then lscpu | grep -E '^(Model name|CPU\(s\)|Architecture):' || true; else echo 'lscpu unavailable'; fi
printf '\n-- GPU --\n'
if command -v lspci >/dev/null 2>&1; then lspci -nn | grep -Ei 'VGA|3D|Display' || true; else echo 'lspci unavailable'; fi
if command -v nvidia-smi >/dev/null 2>&1; then nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv || true; else echo 'nvidia-smi not found (expected before NVIDIA driver is installed)'; fi
printf '\n-- Memory --\n'
if command -v free >/dev/null 2>&1; then free -h; fi
printf '\n-- Drives (identify the target SSD carefully) --\n'
if command -v lsblk >/dev/null 2>&1; then lsblk -o NAME,SIZE,MODEL,TYPE,FSTYPE,MOUNTPOINTS; fi
printf '\n-- Firmware / boot --\n'
if [ -d /sys/firmware/efi ]; then echo 'UEFI boot detected'; else echo 'Legacy/CSM boot or EFI information unavailable'; fi
printf '\nReport complete. No system changes were made.\n'
