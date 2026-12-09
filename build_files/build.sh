#!/usr/bin/env bash
set -euo pipefail

# Install only small diagnostic dependencies. Games and user apps stay per-user.
dnf5 install -y pciutils

# Copy FiveLab-owned files into the immutable image.
install -d /usr/share/fivelab-os
cp -a /ctx/system_files/. /

# Read-only hardware report launcher for KDE.
# /usr/local is a reserved Bazzite overlay path; use /usr/bin in the image.
cat > /usr/bin/fivelab-hardware-report <<'SCRIPT'
#!/usr/bin/env bash
set -euo pipefail
exec /usr/bin/python3 /usr/share/fivelab-os/autoconfig/detect_hardware.py
SCRIPT
chmod 0755 /usr/bin/fivelab-hardware-report

# Keep the image clean and reproducible.
dnf5 clean all
