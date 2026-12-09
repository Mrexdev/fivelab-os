# FiveLab OS — custom Bazzite image (desktop KDE, modern NVIDIA)
# RTX 3060 is an Ampere/Turing-and-newer class GPU supported by nvidia-open.
# Build pattern follows the current Universal Blue image-template structure.
FROM scratch AS ctx
COPY build_files /
COPY system_files /system_files

FROM ghcr.io/ublue-os/bazzite-nvidia-open:stable

RUN --mount=type=bind,from=ctx,source=/,target=/ctx \
    --mount=type=cache,dst=/var/cache \
    --mount=type=cache,dst=/var/log \
    --mount=type=tmpfs,dst=/tmp \
    /ctx/build.sh

RUN bootc container lint

LABEL org.opencontainers.image.title="FiveLab OS"
LABEL org.opencontainers.image.description="FiveLab OS — Bazzite KDE desktop with NVIDIA support and read-only AutoConfig diagnostics"
LABEL io.fivelab.edition="desktop-kde"
LABEL io.fivelab.hardware="adaptive"
