# FiveLab OS — custom Bazzite Desktop KDE image for modern NVIDIA GPUs.
FROM scratch AS ctx
COPY build_files /
COPY system_files /system_files

FROM ghcr.io/ublue-os/bazzite-nvidia-open:stable

# build.sh is kept as a normal source file in Git; invoke it through bash so
# the Git executable bit is not required in the repository.
RUN --mount=type=bind,from=ctx,source=/,target=/ctx \
    --mount=type=cache,dst=/var/cache \
    --mount=type=cache,dst=/var/log \
    --mount=type=tmpfs,dst=/tmp \
    /bin/bash /ctx/build.sh

RUN bootc container lint

LABEL org.opencontainers.image.title="FiveLab OS"
LABEL org.opencontainers.image.description="FiveLab OS — Bazzite KDE desktop with NVIDIA support and read-only AutoConfig diagnostics"
LABEL io.fivelab.edition="desktop-kde"
LABEL io.fivelab.hardware="adaptive"
