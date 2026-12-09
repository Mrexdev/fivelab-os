# FiveLab OS Live demo image.
# Boots the FiveLab desktop from a read-only SquashFS on USB.
# Any changes during the session live in a temporary RAM overlay and vanish on shutdown.
FROM localhost/fivelab-os:latest

RUN dnf5 install -y \
    dracut-live \
    livesys-scripts \
    grub2-efi-x64-cdboot \
    grub2-pc-modules \
    grub2-common \
    jq \
    && dnf5 clean all

# Titanoboa expects EFI boot files in /boot/efi.
RUN mkdir -p /boot/efi && cp -ra /usr/lib/efi/*/*/EFI /boot/efi

# Live ISO contract.
RUN mkdir -p /usr/lib/bootc-image-builder
COPY live/iso.yaml /usr/lib/bootc-image-builder/iso.yaml

# Configure the standard Bazzite KDE Live session.
RUN sed -i 's/^livesys_session=.*/livesys_session=kde/' /etc/sysconfig/livesys && \
    systemctl enable livesys.service livesys-late.service && \
    systemctl mask bootloader-update.service

# The root filesystem is a read-only SquashFS; dracut-live-autooverlay
# creates a disposable overlay for the Live session.
RUN kernel="$(kernel-install list --json pretty | jq -r '.[] | select(.has_kernel == true) | .version' | head -n1)" && \
    test -n "$kernel" && \
    DRACUT_NO_XATTR=1 dracut --force -v --zstd --reproducible --no-hostonly \
      --add "dmsquash-live dmsquash-live-autooverlay" \
      "/usr/lib/modules/$kernel/initramfs.img" "$kernel"

# Keep large temporary working files in RAM during a Live session.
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

# A small welcome notice. No installer is shipped or launched in the Live edition.
RUN mkdir -p /etc/xdg/autostart
COPY live/fivelab-live-welcome.desktop /etc/xdg/autostart/fivelab-live-welcome.desktop
COPY live/fivelab-live-welcome.sh /usr/bin/fivelab-live-welcome
RUN chmod 0755 /usr/bin/fivelab-live-welcome

LABEL org.opencontainers.image.title="FiveLab OS Live"
LABEL org.opencontainers.image.description="FiveLab OS KDE desktop preview booted from USB with a temporary RAM overlay"
LABEL io.fivelab.edition="live-demo"
LABEL io.fivelab.mode="ram-overlay"
