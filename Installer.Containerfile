# Anaconda environment that boots from the ISO and installs the embedded FiveLab OS image.
# This follows the current osbuild Image Builder bootc-generic-iso container contract.
FROM quay.io/fedora/fedora-bootc:latest

RUN dnf install -y \
    anaconda \
    anaconda-install-img-deps \
    anaconda-dracut \
    dracut-config-generic \
    dracut-network \
    net-tools \
    grub2-efi-x64-cdboot \
    plymouth \
    default-fonts-core-sans \
    default-fonts-other-sans \
    google-noto-sans-cjk-fonts \
    xorrisofs \
    squashfs-tools \
    jq \
    && dnf clean all

# Fedora 43+ places EFI files here; Image Builder expects them in /boot/efi.
RUN mkdir -p /boot/efi && cp -ra /usr/lib/efi/*/*/EFI /boot/efi

# ISO boot menu contract for image-builder bootc-generic-iso.
RUN mkdir -p /usr/lib/image-builder/bootc
COPY installer/iso.yaml /usr/lib/image-builder/bootc/iso.yaml

# The payload is embedded by --bootc-installer-payload-ref.
# Anaconda installs from the local containers-storage copy and sets the GHCR
# reference as the update origin on the installed system.
RUN mkdir -p /usr/share/anaconda && \
    printf '%s\n' \
      'bootc --source-imgref containers-storage:localhost/fivelab-os:latest --target-imgref ghcr.io/mrexdev/fivelab-os:latest' \
      > /usr/share/anaconda/interactive-defaults.ks

# Minimal Anaconda live environment setup documented by osbuild.
RUN printf '%s\n' 'install:x:0:0:root:/root:/usr/libexec/anaconda/run-anaconda' >> /etc/passwd && \
    printf '%s\n' 'install::14438:0:99999:7:::' >> /etc/shadow && \
    passwd -d root

RUN mv /usr/share/anaconda/list-harddrives-stub /usr/bin/list-harddrives && \
    mv /etc/yum.repos.d /etc/anaconda.repos.d && \
    ln -s /lib/systemd/system/anaconda.target /etc/systemd/system/default.target && \
    rm -v /usr/lib/systemd/system-generators/systemd-gpt-auto-generator

RUN ln -s /usr/lib/systemd/system/anaconda-shell@.service /usr/lib/systemd/system/autovt@.service
RUN mkdir -p /usr/lib/systemd/logind.conf.d && \
    printf '%s\n' '[Login]' 'ReserveVT=2' > /usr/lib/systemd/logind.conf.d/anaconda-shell.conf

# Rebuild the initramfs with the Anaconda dracut module.
RUN mkdir -p "$(realpath /root)" && \
    kernel="$(kernel-install list --json pretty | jq -r '.[] | select(.has_kernel == true) | .version' | head -n1)" && \
    test -n "$kernel" && \
    DRACUT_NO_XATTR=1 dracut --force -v --zstd --reproducible --no-hostonly \
      --add anaconda "/usr/lib/modules/$kernel/initramfs.img" "$kernel"

# Allow PipeWire to run in the root-owned Anaconda live session.
RUN mkdir -p /etc/systemd/user/pipewire.service.d /etc/systemd/user/pipewire.socket.d && \
    printf '%s\n' '[Unit]' 'ConditionUser=' > /etc/systemd/user/pipewire.service.d/allowroot.conf && \
    printf '%s\n' '[Unit]' 'ConditionUser=' > /etc/systemd/user/pipewire.socket.d/allowroot.conf
