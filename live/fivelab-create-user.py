#!/usr/bin/python3
"""Privileged helper for creating a real local user in the RAM-only Live overlay."""
from __future__ import annotations

import base64
import grp
import json
import os
import pwd
import re
import shutil
import subprocess
import sys
from pathlib import Path


def reply(ok: bool, **fields) -> None:
    print(json.dumps({"ok": ok, **fields}, ensure_ascii=False))
    sys.stdout.flush()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def write_text(path: Path, text: str, mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    os.chmod(path, mode)


def main() -> int:
    if os.geteuid() != 0:
        reply(False, error="Ce programme doit être lancé par l'autorisation système.")
        return 2

    created_user = ""
    created_home = None
    try:
        payload = json.load(sys.stdin)
        username = str(payload.get("username", "")).strip().lower()
        display_name = str(payload.get("display_name", "")).strip()
        password = str(payload.get("password", ""))
        theme = str(payload.get("theme", "sombre")).lower()
        accent = str(payload.get("accent", "purple")).lower()
        accent_rgb = str(payload.get("accent_rgb", "155, 85, 255"))
        avatar_encoded = str(payload.get("avatar_png_base64", ""))
        current_user = str(payload.get("current_user", "")).strip()

        require(bool(re.fullmatch(r"[a-z_][a-z0-9_-]{0,30}", username)), "Identifiant Linux invalide.")
        require(username not in {"root", "bin", "daemon", "nobody", "liveuser", "games", "sync", "shutdown", "halt"}, "Cet identifiant est réservé.")
        require(0 < len(display_name) <= 40, "Le nom affiché doit contenir entre 1 et 40 caractères.")
        require(len(password) >= 8 and ":" not in password and "\n" not in password and "\r" not in password, "Le mot de passe est invalide.")
        require(theme in {"sombre", "clair"}, "Thème invalide.")
        allowed_accents = {"purple", "blue", "cyan", "pink", "green", "orange"}
        require(accent in allowed_accents, "Couleur d'accent invalide.")
        require(bool(re.fullmatch(r"\d{1,3},\s*\d{1,3},\s*\d{1,3}", accent_rgb)), "Valeur de couleur invalide.")

        try:
            pwd.getpwnam(username)
            raise ValueError("Ce nom de compte existe déjà. Choisis un autre identifiant.")
        except KeyError:
            pass

        groups = []
        for group_name in ("wheel", "audio", "video", "input", "render"):
            try:
                grp.getgrnam(group_name)
                groups.append(group_name)
            except KeyError:
                continue

        useradd = shutil.which("useradd") or "/usr/sbin/useradd"
        userdel = shutil.which("userdel") or "/usr/sbin/userdel"
        chpasswd = shutil.which("chpasswd") or "/usr/sbin/chpasswd"

        command = [useradd, "--create-home", "--user-group", "--shell", "/bin/bash", "--comment", display_name]
        if groups:
            command.extend(["--groups", ",".join(groups)])
        command.append(username)
        subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        created_user = username
        account = pwd.getpwnam(username)
        created_home = Path(account.pw_dir)
        created_home.mkdir(parents=True, exist_ok=True)

        # The password is sent only to chpasswd through stdin; it is never written to a file or log.
        password_result = subprocess.run(
            [chpasswd], input=f"{username}:{password}\n", text=True,
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=False
        )
        password = ""
        if password_result.returncode != 0:
            raise RuntimeError("Le système n'a pas réussi à définir le mot de passe du nouveau compte.")

        home = created_home
        config_dir = home / ".config" / "fivelab"
        data_dir = home / ".local" / "share" / "fivelab"
        config_dir.mkdir(parents=True, exist_ok=True)
        data_dir.mkdir(parents=True, exist_ok=True)

        avatar_path = ""
        if avatar_encoded:
            require(len(avatar_encoded) <= 8_000_000, "La photo de profil est trop volumineuse.")
            try:
                image_bytes = base64.b64decode(avatar_encoded, validate=True)
            except Exception as exc:
                raise ValueError("L'image de profil reçue est invalide.") from exc
            require(image_bytes.startswith(b"\x89PNG\r\n\x1a\n"), "L'avatar doit être une image PNG valide.")
            require(len(image_bytes) <= 6_000_000, "La photo de profil est trop volumineuse.")
            avatar_path_obj = data_dir / "avatar.png"
            avatar_path_obj.write_bytes(image_bytes)
            os.chmod(avatar_path_obj, 0o600)
            face_path = home / ".face.icon"
            face_path.write_bytes(image_bytes)
            os.chmod(face_path, 0o644)

            accounts_icon_dir = Path("/var/lib/AccountsService/icons")
            accounts_user_dir = Path("/var/lib/AccountsService/users")
            accounts_icon_dir.mkdir(parents=True, exist_ok=True)
            accounts_user_dir.mkdir(parents=True, exist_ok=True)
            icon = accounts_icon_dir / f"{username}.png"
            icon.write_bytes(image_bytes)
            os.chmod(icon, 0o644)
            write_text(
                accounts_user_dir / username,
                "[User]\nSystemAccount=false\nIcon=" + str(icon) + "\n",
                0o644
            )
            avatar_path = str(avatar_path_obj)

        accent_map = {
            "purple": "155, 85, 255", "blue": "55, 120, 255",
            "cyan": "0, 190, 220", "pink": "235, 70, 180",
            "green": "65, 190, 125", "orange": "240, 145, 45"
        }
        accent_rgb = accent_map[accent]
        scheme = "BreezeLight" if theme == "clair" else "BreezeDark"
        kdeglobals = (
            "[General]\n"
            f"ColorScheme={scheme}\n"
            f"AccentColor={accent_rgb}\n"
            "\n[Icons]\nTheme=breeze-dark\n"
        )
        write_text(home / ".config" / "kdeglobals", kdeglobals, 0o600)

        profile = {
            "display_name": display_name,
            "username": username,
            "avatar": avatar_path,
            "theme": theme,
            "accent": accent,
            "mode": "live-temporary",
            "account_type": "local-linux-user",
            "password_configured": True
        }
        write_text(config_dir / "profile.json", json.dumps(profile, ensure_ascii=False, indent=2) + "\n")
        write_text(config_dir / "first-run-complete", "ok\n")

        # Mark the current auto-login account too, so the wizard does not reopen if it is revisited.
        try:
            current = pwd.getpwnam(current_user)
            marker_dir = Path(current.pw_dir) / ".config" / "fivelab"
            marker_dir.mkdir(parents=True, exist_ok=True)
            write_text(marker_dir / "first-run-complete", "ok\n")
        except (KeyError, OSError):
            pass

        # Disable automatic re-login after the user deliberately logs out, so SDDM can show the new account.
        sddm_conf = Path("/etc/sddm.conf.d/99-fivelab-live.conf")
        write_text(sddm_conf, "[Autologin]\nUser=\nSession=\nRelogin=false\n", 0o644)

        os.chown(home, account.pw_uid, account.pw_gid)
        for root, dirs, filenames in os.walk(home):
            os.chown(root, account.pw_uid, account.pw_gid)
            for name in filenames:
                try:
                    os.chown(Path(root) / name, account.pw_uid, account.pw_gid)
                except OSError:
                    pass

        reply(True, username=username, display_name=display_name, message="Compte créé.")
        return 0
    except Exception as exc:
        # Roll back a partially created account to avoid leaving an unusable login.
        if created_user:
            userdel = shutil.which("userdel") or "/usr/sbin/userdel"
            try:
                subprocess.run([userdel, "--remove", created_user], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
            except OSError:
                pass
        reply(False, error=str(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
