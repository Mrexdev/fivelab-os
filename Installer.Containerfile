# FiveLab OS interactive Anaconda installer environment.
# The FiveLab Bazzite image is embedded separately by bootc-image-builder.
FROM quay.io/fedora/fedora-bootc:43

RUN dnf install -y \
    anaconda \
    anaconda-install-env-deps \
    anaconda-dracut \
    dracut-config-generic \
    dracut-network \
    net-tools \
    squashfs-tools \
    grub2-efi-x64-cdboot \
    python3-mako \
    lorax-templates-\* \
    biosdevname \
    prefixdevname \
    && dnf clean all

# Fedora 43+ places EFI files here; Anaconda expects them in /boot/efi.
RUN mkdir -p /boot/efi && cp -ra /usr/lib/efi/*/*/EFI /boot/efi

# Required by lorax on bootc environments.
RUN mkdir -p /var/mnt /usr/share/anaconda

# Interactive Anaconda uses the embedded local payload, but installs a registry
# reference for later updates once that image is published to GHCR.
RUN printf '%s\n' \
    'bootc --source-imgref containers-storage:localhost/fivelab-os:latest --target-imgref ghcr.io/mrexdev/fivelab-os:latest' \
    > /usr/share/anaconda/interactive-defaults.ks
