# FiveLab OS Live demo image.
# This image boots the already-built FiveLab OS desktop from a read-only SquashFS
# on USB, with a temporary RAM overlay. It is not an installer.
FROM localhost/fivelab-os:latest

RUN dnf5 install -y \
    dracut-live \
    livesys-scripts \
    grub2-efi-x64-cdboot \
    grub2-pc-modules \
    grub2-common \
    jq \
    && dnf5 clean all

# Titanoboa expects the EFI boot files at this location.
RUN mkdir -p /boot/efi && cp -ra /usr/lib/efi/*/*/EFI /boot/efi

# Live ISO boot menu. There is deliberately no installation entry.
RUN mkdir -p /usr/lib/bootc-image-builder
COPY live/iso.yaml /usr/lib/bootc-image-builder/iso.yaml

# Configure the standard Bazzite live desktop session.
RUN sed -i 's/^livesys_session=.*/livesys_session=kde/' /etc/sysconfig/livesys && \
    systemctl enable livesys.service livesys-late.service

# Build a generic live initramfs. dmsquash-live loads the read-only SquashFS
# from the USB; dmsquash-live-autooverlay creates a disposable writable layer.
RUN kernel="$(kernel-install list --json pretty | jq -r '.[] | select(.has_kernel == true) | .version' | head -n1)" && \
    test -n "$kernel" && \
    DRACUT_NO_XATTR=1 dracut --force -v --zstd --reproducible --no-hostonly \
      --add "dmsquash-live dmsquash-live-autooverlay" \
      "/usr/lib/modules/$kernel/initramfs.img" "$kernel"

# Keep large temporary files in RAM during a Live session.
RUN rm -rf /var/tmp && mkdir -p /var/tmp && \
    printf '%s\\n' \
      '[Unit]' \
      'Description=Temporary RAM space for FiveLab OS Live' \
      '' \
      '[Mount]' \
      'What=tmpfs' \
      'Where=/var/tmp' \
      'Type=tmpfs' \
      'Options=size=50%,nr_inodes=1m' \
      '' \
      '[Install]' \
      'WantedBy=local-fs.target' \
      > /etc/systemd/system/var-tmp.mount && \
    systemctl enable var-tmp.mount

LABEL org.opencontainers.image.title="FiveLab OS Live"
LABEL org.opencontainers.image.description="FiveLab OS KDE desktop preview booted from USB with a temporary RAM overlay"
LABEL io.fivelab.edition="live-demo"
LABEL io.fivelab.mode="ram-overlay"
