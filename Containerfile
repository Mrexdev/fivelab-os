# FiveLab OS — custom Bazzite Desktop KDE image for modern NVIDIA GPUs.
FROM scratch AS ctx
COPY build_files /
COPY system_files /system_files

FROM ghcr.io/ublue-os/bazzite-nvidia-open:stable

# Run image customization while keeping all source files out of the final image.
RUN --mount=type=bind,from=ctx,source=/,target=/ctx \
    --mount=type=cache,dst=/var/cache \
    --mount=type=cache,dst=/var/log \
    --mount=type=tmpfs,dst=/tmp \
    /bin/bash /ctx/build.sh

RUN bootc container lint

LABEL org.opencontainers.image.title="FiveLab OS"
LABEL org.opencontainers.image.description="FiveLab OS — Bazzite KDE desktop with NVIDIA support and read-only AutoConfig diagnostics"
LABEL org.opencontainers.image.source="https://github.com/Mrexdev/fivelab-os"
LABEL io.fivelab.edition="desktop-kde"
LABEL io.fivelab.hardware="adaptive"
