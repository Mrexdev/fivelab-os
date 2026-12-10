#!/usr/bin/env bash
# FiveLab OS Live desktop initialization. Runs as the temporary live user.
set -Eeuo pipefail
umask 077

mkdir -p "$HOME/.cache/fivelab" "$HOME/.config/fivelab" "$HOME/.config"
LOG="$HOME/.cache/fivelab/startup.log"
exec >>"$LOG" 2>&1

echo "[$(date --iso-8601=seconds)] Starting FiveLab Live desktop"

# Wait for Plasma and the session bus; never block the desktop indefinitely.
for _ in $(seq 1 50); do
    if pgrep -x plasmashell >/dev/null 2>&1 && [[ -n "\${DBUS_SESSION_BUS_ADDRESS:-}" ]]; then
        break
    fi
    sleep 1
done

# Apply the FiveLab dark palette and our own wallpaper to this temporary session.
if command -v plasma-apply-colorscheme >/dev/null 2>&1; then
    plasma-apply-colorscheme BreezeDark || true
fi
if command -v kwriteconfig6 >/dev/null 2>&1; then
    kwriteconfig6 --file kdeglobals --group General --key ColorScheme BreezeDark
    kwriteconfig6 --file kdeglobals --group General --key AccentColor "155, 85, 255"
    kwriteconfig6 --file kdeglobals --group Icons --key Theme breeze-dark
fi
WALLPAPER="/usr/share/backgrounds/fivelab-os/fivelab-aurora.png"
if [[ -f "$WALLPAPER" ]] && command -v plasma-apply-wallpaperimage >/dev/null 2>&1; then
    plasma-apply-wallpaperimage "$WALLPAPER" || true
fi

# Use a responsive adaptive pointer profile and enable tap-to-click.
# Apply it both as the generic libinput fallback and to any touchpad identified on this PC.
if command -v kwriteconfig6 >/dev/null 2>&1; then
    INPUT_CONFIG="$HOME/.config/kcminputrc"
    kwriteconfig6 --file "$INPUT_CONFIG" --group Libinput --key PointerAcceleration "0.50"
    kwriteconfig6 --file "$INPUT_CONFIG" --group Libinput --key PointerAccelerationProfile "2"
    kwriteconfig6 --file "$INPUT_CONFIG" --group Libinput --key TapToClick "true"
    kwriteconfig6 --file "$INPUT_CONFIG" --group Libinput --key DisableWhileTyping "false"
    kwriteconfig6 --file "$INPUT_CONFIG" --group Mouse --key PointerAccelerationProfile "2"

    for event in /sys/class/input/event*; do
        [[ -e "$event/device/name" ]] || continue
        device_name="$(cat "$event/device/name" 2>/dev/null || true)"
        [[ "$device_name" =~ [Tt]ouchpad|[Tt]rack[Pp]ad ]] || continue
        vendor_hex="$(cat "$event/device/id/vendor" 2>/dev/null || echo 0)"
        product_hex="$(cat "$event/device/id/product" 2>/dev/null || echo 0)"
        [[ "$vendor_hex" =~ ^[0-9a-fA-F]+$ && "$product_hex" =~ ^[0-9a-fA-F]+$ ]] || continue
        vendor=$((16#$vendor_hex))
        product=$((16#$product_hex))
        kwriteconfig6 --file "$INPUT_CONFIG" \
            --group Libinput --group "$vendor" --group "$product" --group "$device_name" \
            --key Enabled "true"
        kwriteconfig6 --file "$INPUT_CONFIG" \
            --group Libinput --group "$vendor" --group "$product" --group "$device_name" \
            --key PointerAcceleration "0.50"
        kwriteconfig6 --file "$INPUT_CONFIG" \
            --group Libinput --group "$vendor" --group "$product" --group "$device_name" \
            --key PointerAccelerationProfile "2"
        kwriteconfig6 --file "$INPUT_CONFIG" \
            --group Libinput --group "$vendor" --group "$product" --group "$device_name" \
            --key TapToClick "true"
        kwriteconfig6 --file "$INPUT_CONFIG" \
            --group Libinput --group "$vendor" --group "$product" --group "$device_name" \
            --key DisableWhileTyping "false"
        echo "Touchpad configured: $device_name ($vendor:$product)"
    done

    if command -v qdbus6 >/dev/null 2>&1; then
        qdbus6 org.kde.KWin /KWin reconfigure || true
    fi
fi

# No account creation is needed for a Live test: the temporary live user is ready.
# Show the FiveLab control centre once per RAM session unless the user dismissed it.
if [[ ! -e "$HOME/.config/fivelab/welcome-dismissed" ]] && [[ -x /usr/bin/fivelab-hub ]]; then
    sleep 2
    /usr/bin/fivelab-hub &
fi

echo "[$(date --iso-8601=seconds)] FiveLab Live desktop initialization complete"
