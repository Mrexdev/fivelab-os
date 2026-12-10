# FiveLab OS Live demo image.
# This boots a read-only SquashFS from USB with a temporary RAM overlay.
# No installer is included; internal disks are not modified by the Live session.
FROM localhost/fivelab-os:latest AS fivelab

FROM ghcr.io/ublue-os/bazzite:stable

# Bring FiveLab branding and read-only hardware diagnostics into the Live desktop.
COPY --from=fivelab /usr/share/fivelab-os /usr/share/fivelab-os
COPY --from=fivelab /usr/share/backgrounds/fivelab-os /usr/share/backgrounds/fivelab-os
COPY --from=fivelab /usr/share/applications/fivelab-hardware-report.desktop /usr/share/applications/fivelab-hardware-report.desktop
COPY --from=fivelab /usr/share/icons/hicolor/scalable/apps/fivelab-os.svg /usr/share/icons/hicolor/scalable/apps/fivelab-os.svg
COPY --from=fivelab /usr/bin/fivelab-hardware-report /usr/bin/fivelab-hardware-report

# Titanoboa's Live ISO contract and UEFI boot files.
RUN dnf install -y grub2-efi-x64-cdboot grub2-pc-modules grub2-common jq && dnf clean all
RUN mkdir -p /boot/efi && cp -ra /usr/lib/efi/*/*/EFI /boot/efi && \
    mkdir -p /boot/efi/EFI/BOOT && \
    test -f /boot/efi/EFI/fedora/grubx64.efi && \
    cp -v /boot/efi/EFI/fedora/grubx64.efi /boot/efi/EFI/BOOT/fbx64.efi

# Match the Fedora/Bazzite fallback bootloader preparation used by the upstream Live ISO recipe.

# Swap to the signed generic kernel used by the Bazzite Live ISO recipe.
COPY live/titanoboa_hook_preinitramfs.sh /usr/local/bin/fivelab-live-prepare-kernel
RUN chmod 0755 /usr/local/bin/fivelab-live-prepare-kernel && /usr/local/bin/fivelab-live-prepare-kernel

# Install Live session support and rebuild a generic initramfs with a RAM overlay.
RUN dnf install -y dracut-live livesys-scripts kdialog
RUN kernel="$(kernel-install list --json pretty | jq -r '.[] | select(.has_kernel == true) | .version' | head -n1)" && \
    test -n "$kernel" && \
    DRACUT_NO_XATTR=1 dracut --force -v --zstd --reproducible --no-hostonly \
      --add "dmsquash-live dmsquash-live-autooverlay" \
      "/usr/lib/modules/$kernel/initramfs.img" "$kernel"

RUN sed -i 's/^livesys_session=.*/livesys_session=kde/' /etc/sysconfig/livesys && \
    systemctl enable livesys.service livesys-late.service && \
    systemctl mask bootloader-update.service

# Titanoboa reads this configuration to generate the boot menu.
RUN mkdir -p /usr/lib/bootc-image-builder
COPY live/iso.yaml /usr/lib/bootc-image-builder/iso.yaml

# Temporary RAM-backed space for large session files.
COPY live/var-tmp.mount /etc/systemd/system/var-tmp.mount
RUN systemctl enable var-tmp.mount

# First-run profile setup for the temporary Live session.
# This creates a RAM-only profile (display name, avatar, optional session password and theme).
RUN mkdir -p /etc/xdg/autostart /usr/share/applications
COPY live/fivelab-first-run.desktop /etc/xdg/autostart/fivelab-first-run.desktop
COPY live/fivelab-first-run.desktop /usr/share/applications/fivelab-profile-setup.desktop
COPY live/fivelab-first-run.sh /usr/bin/fivelab-first-run
RUN chmod 0755 /usr/bin/fivelab-first-run

LABEL org.opencontainers.image.title="FiveLab OS Live"
LABEL org.opencontainers.image.description="FiveLab OS KDE desktop preview booted from USB with temporary RAM overlay"
LABEL io.fivelab.edition="live-demo"
LABEL io.fivelab.mode="ram-overlay"
