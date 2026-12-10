#!/usr/bin/env bash
set -u

mkdir -p "$HOME/.cache/fivelab"
LOG="$HOME/.cache/fivelab/startup.log"
{
    echo "[$(date --iso-8601=seconds)] FiveLab Live startup"
    # Wait until Plasma has created its desktop shell and the session bus is ready.
    for _ in $(seq 1 45); do
        if pgrep -x plasmashell >/dev/null 2>&1; then
            break
        fi
        sleep 1
    done

    # Apply FiveLab's wallpaper and dark palette to this temporary user session.
    WALLPAPER="/usr/share/backgrounds/fivelab-os/fivelab-aurora.png"
    if [[ -f "$WALLPAPER" ]] && command -v plasma-apply-wallpaperimage >/dev/null 2>&1; then
        plasma-apply-wallpaperimage "$WALLPAPER" || true
    fi
    if command -v plasma-apply-colorscheme >/dev/null 2>&1; then
        plasma-apply-colorscheme BreezeDark || true
    fi

    # Start the real Qt-based first-run assistant only when the current user has not completed it.
    if [[ ! -f "$HOME/.config/fivelab/first-run-complete" ]] && [[ -x /usr/bin/fivelab-setup ]]; then
        exec /usr/bin/fivelab-setup
    fi
} >>"$LOG" 2>&1
exit 0
