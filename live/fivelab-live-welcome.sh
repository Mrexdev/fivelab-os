#!/usr/bin/env bash
set -euo pipefail

if command -v kdialog >/dev/null 2>&1; then
    kdialog --title "FiveLab OS Live" --msgbox "Bienvenue dans FiveLab OS Live.\n\nTu utilises une session de démonstration démarrée depuis la clé USB. Les changements de cette session sont temporaires et disparaissent à l'arrêt.\n\nAucun installateur n'est présent dans cette édition : tes SSD internes ne seront pas modifiés par FiveLab OS Live."
elif command -v notify-send >/dev/null 2>&1; then
    notify-send "FiveLab OS Live" "Session temporaire démarrée depuis la clé USB. Aucun installateur n'est inclus."
fi
