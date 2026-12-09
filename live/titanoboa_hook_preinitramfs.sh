#!/usr/bin/env bash
set -euo pipefail

# Use Fedora's signed generic kernel for the Live ISO boot environment.
# The Live desktop uses the standard Bazzite graphics stack; the installed
# FiveLab NVIDIA image is built separately.
kernel_pkgs=(
    kernel
    kernel-core
    kernel-devel
    kernel-devel-matched
    kernel-modules
    kernel-modules-core
    kernel-modules-extra
)

dnf -y versionlock delete "${kernel_pkgs[@]}"
dnf --setopt=protect_running_kernel=False -y remove "${kernel_pkgs[@]}"
rm -rf /usr/lib/modules/*
dnf -y --repo fedora,updates --setopt=tsflags=noscripts install kernel kernel-core
kernel="$(find /usr/lib/modules -mindepth 1 -maxdepth 1 -type d -printf '%f\n' | head -n1)"
test -n "$kernel"
depmod "$kernel"

# Keep firmware available for the Live session.
dnf install -yq nvidia-gpu-firmware || true
dnf clean all -yq
