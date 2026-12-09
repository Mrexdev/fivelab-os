# Interactive Anaconda environment used only to install the FiveLab OS payload.
# bootc-image-builder embeds the separately built FiveLab OS image in the ISO.
FROM quay.io/fedora/fedora-bootc:latest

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
    lorax-templates-* \
    biosdevname \
    prefixdevname \
    && dnf clean all

# Fedora 43+ places EFI files here; Anaconda expects them in /boot/efi.
RUN mkdir -p /boot/efi && cp -ra /usr/lib/efi/*/*/EFI /boot/efi

# lorax creates a symlink in /mnt that targets /var/mnt on bootc.
RUN mkdir -p /var/mnt
