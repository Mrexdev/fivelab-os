#!/usr/bin/env bash
# FiveLab OS Live - first-run profile setup.
# This customizes the temporary liveuser session only. The Live overlay is RAM-backed.
set -Eeuo pipefail
umask 077

# Wait for the Plasma desktop and its D-Bus session to finish starting.
sleep 10

APP_TITLE="FiveLab OS"
CONFIG_DIR="${HOME}/.config/fivelab"
PROFILE_FILE="${CONFIG_DIR}/profile.json"
DONE_FILE="${CONFIG_DIR}/first-run-complete"

command -v kdialog >/dev/null 2>&1 || { command -v notify-send >/dev/null 2>&1 && notify-send "FiveLab OS" "L’assistant de profil est indisponible : kdialog n’est pas installé."; exit 0; }
mkdir -p "$CONFIG_DIR"

# Run only once per Live session. The marker disappears when the RAM overlay is lost.
[[ -e "$DONE_FILE" ]] && exit 0

if ! kdialog --title "$APP_TITLE — Bienvenue" --yesno \
  "Bienvenue sur FiveLab OS !\n\nConfigurons ton profil de session : pseudo, mot de passe, photo et apparence.\n\nImportant : tu es dans la version Live USB. Ce profil est temporaire et sera effacé à l'arrêt du PC."; then
  exit 0
fi

display_name=""
while [[ -z "$display_name" ]]; do
  display_name="$(kdialog --title "$APP_TITLE — Ton profil" --inputbox \
    "Quel pseudo veux-tu afficher sur FiveLab OS ?" "mrex")" || exit 0
  display_name="$(printf '%s' "$display_name" | tr -d '\r\n' | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')"
  if [[ -z "$display_name" ]]; then
    kdialog --title "$APP_TITLE" --sorry "Le pseudo ne peut pas être vide."
  elif (( ${#display_name} > 32 )); then
    kdialog --title "$APP_TITLE" --sorry "Le pseudo doit contenir 32 caractères maximum."
    display_name=""
  fi
done

# Ask for a password for the current temporary Live account. It is never stored in the profile.
password_set="false"
while true; do
  password="$(kdialog --title "$APP_TITLE — Sécurité" --password \
    "Choisis un mot de passe pour protéger cette session Live (8 caractères minimum).\n\nTu peux annuler cette étape pour garder la session sans mot de passe.")" || break
  [[ -z "$password" ]] && break
  if (( ${#password} < 8 )); then
    kdialog --title "$APP_TITLE" --sorry "Choisis un mot de passe d'au moins 8 caractères."
    unset password
    continue
  fi
  password_confirm="$(kdialog --title "$APP_TITLE — Sécurité" --password "Confirme ton mot de passe.")" || {
    unset password
    break
  }
  if [[ "$password" != "$password_confirm" ]]; then
    kdialog --title "$APP_TITLE" --sorry "Les deux mots de passe ne correspondent pas."
    unset password password_confirm
    continue
  fi

  # chpasswd receives the secret over stdin; it is not passed in process arguments or saved.
  if command -v pkexec >/dev/null 2>&1 && [[ -x /usr/sbin/chpasswd ]]; then
    if printf '%s:%s\n' "$USER" "$password" | pkexec /usr/sbin/chpasswd; then
      password_set="true"
      unset password password_confirm
      break
    fi
  elif command -v sudo >/dev/null 2>&1 && [[ -x /usr/sbin/chpasswd ]]; then
    if printf '%s:%s\n' "$USER" "$password" | sudo -n /usr/sbin/chpasswd; then
      password_set="true"
      unset password password_confirm
      break
    fi
  fi

  unset password password_confirm
  if kdialog --title "$APP_TITLE" --warningyesno \
    "Le mot de passe n'a pas pu être appliqué à la session Live. Continuer sans mot de passe ?"; then
    break
  fi
done
unset password password_confirm 2>/dev/null || true

avatar_path=""
avatar_source="$(kdialog --title "$APP_TITLE — Photo de profil" --getopenfilename \
  "$HOME/Pictures" "Images (*.png *.jpg *.jpeg *.webp *.bmp *.avif)")" || avatar_source=""
if [[ -n "$avatar_source" && -f "$avatar_source" ]]; then
  extension="${avatar_source##*.}"
  extension="$(printf '%s' "$extension" | tr '[:upper:]' '[:lower:]')"
  case "$extension" in
    png|jpg|jpeg|webp|bmp|avif) ;;
    *) extension="png" ;;
  esac
  avatar_path="${CONFIG_DIR}/avatar.${extension}"
  install -m 0600 -- "$avatar_source" "$avatar_path"
  # KDE and compatible greeters can use this per-user avatar file.
  install -m 0600 -- "$avatar_source" "${HOME}/.face.icon"
fi

theme="$(kdialog --title "$APP_TITLE — Apparence" --radiolist \
  "Choisis le thème de ton environnement." \
  dark "Sombre" on \
  light "Clair" off)" || theme="dark"
[[ "$theme" == "light" ]] || theme="dark"

accent="$(kdialog --title "$APP_TITLE — Couleur" --radiolist \
  "Choisis ta couleur d'accent." \
  purple "Violet" on \
  blue "Bleu" off \
  cyan "Cyan" off \
  pink "Rose" off \
  green "Vert" off)" || accent="purple"

case "$accent" in
  blue)   accent_rgb="55, 120, 255" ;;
  cyan)   accent_rgb="0, 190, 220" ;;
  pink)   accent_rgb="235, 70, 180" ;;
  green)  accent_rgb="65, 190, 125" ;;
  *)      accent="purple"; accent_rgb="155, 85, 255" ;;
esac

# Set the account's display name, avatar and Plasma appearance for this Live session.
if command -v chfn >/dev/null 2>&1; then
  chfn -f "$display_name" "$USER" >/dev/null 2>&1 || true
fi
if command -v plasma-apply-colorscheme >/dev/null 2>&1; then
  if [[ "$theme" == "light" ]]; then
    plasma-apply-colorscheme BreezeLight >/dev/null 2>&1 || true
  else
    plasma-apply-colorscheme BreezeDark >/dev/null 2>&1 || true
  fi
fi
if command -v kwriteconfig6 >/dev/null 2>&1; then
  kwriteconfig6 --file kdeglobals --group General --key AccentColor "$accent_rgb" >/dev/null 2>&1 || true
fi

# Save only non-secret profile metadata.
jq -n \
  --arg display_name "$display_name" \
  --arg avatar "$avatar_path" \
  --arg theme "$theme" \
  --arg accent "$accent" \
  --arg session_user "$USER" \
  --arg created_at "$(date --iso-8601=seconds)" \
  --argjson password_set "$password_set" \
  '{
    display_name: $display_name,
    avatar: $avatar,
    theme: $theme,
    accent: $accent,
    session_user: $session_user,
    password_set: $password_set,
    mode: "live-temporary",
    created_at: $created_at
  }' > "${PROFILE_FILE}.tmp"
chmod 0600 "${PROFILE_FILE}.tmp"
mv -f "${PROFILE_FILE}.tmp" "$PROFILE_FILE"
touch "$DONE_FILE"
chmod 0600 "$DONE_FILE"

password_message="Aucun mot de passe n'a été appliqué."
[[ "$password_set" == "true" ]] && password_message="Le mot de passe protège maintenant la session Live."
avatar_message="Avatar par défaut conservé."
[[ -n "$avatar_path" ]] && avatar_message="Ta photo de profil a été enregistrée."

kdialog --title "$APP_TITLE — Profil prêt" --msgbox \
  "Ton profil FiveLab OS est prêt, ${display_name} !\n\n${avatar_message}\n${password_message}\n\nThème : ${theme}\nCouleur : ${accent}\n\nCette édition Live utilise une session temporaire en RAM. Ton profil et tes changements disparaîtront à l'arrêt du PC."
