#!/usr/bin/python3
"""FiveLab OS first-run wizard for the RAM-only Live environment."""
from __future__ import annotations

import base64
import getpass
import json
import re
import sys
import unicodedata
from pathlib import Path

from PySide6.QtCore import Qt, QBuffer, QIODevice, QProcess, QSize
from PySide6.QtGui import QPixmap, QImage, QPainter, QPainterPath, QColor, QFont
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QFrame, QLabel, QPushButton, QLineEdit,
    QVBoxLayout, QHBoxLayout, QGridLayout, QStackedWidget, QFileDialog,
    QMessageBox, QSizePolicy, QButtonGroup, QRadioButton, QProgressBar
)

APP = "FiveLab OS"
ICON_PATH = "/usr/share/icons/hicolor/scalable/apps/fivelab-os.svg"
AVATAR_SIZE = 320

STYLE = r"""
* { font-family: "Inter", "Noto Sans", sans-serif; }
QMainWindow, QWidget#Root { background: #090816; color: #f7f3ff; }
QFrame#Shell { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #15112e, stop:0.55 #10142b, stop:1 #0b1021); border: 1px solid #574080; border-radius: 24px; }
QFrame#Sidebar { background: rgba(8,8,24,0.70); border: 0; border-top-left-radius: 24px; border-bottom-left-radius: 24px; }
QFrame#Content { background: transparent; border: 0; }
QLabel { color: #f4f0ff; background: transparent; }
QLabel#Brand { font-size: 23px; font-weight: 800; }
QLabel#BrandMark { color: #c18cff; font-size: 42px; font-weight: 900; }
QLabel#Eyebrow { color: #a998d1; font-size: 10px; font-weight: 700; letter-spacing: 2px; }
QLabel#Title { font-size: 28px; font-weight: 800; }
QLabel#Subtitle { color: #bcb4d5; font-size: 13px; }
QLabel#Muted { color: #a9a2c2; font-size: 12px; }
QLabel#FieldLabel { color: #d7d0eb; font-size: 12px; font-weight: 650; }
QLabel#Info { color: #c7bee1; background: rgba(122,83,194,0.13); border: 1px solid rgba(164,117,242,0.30); border-radius: 12px; padding: 12px; }
QLabel#Success { color: #bff4d7; background: rgba(35,166,110,0.15); border: 1px solid rgba(58,207,146,0.4); border-radius: 12px; padding: 12px; }
QLineEdit { background: rgba(7,8,22,0.72); border: 1px solid #484065; border-radius: 12px; padding: 13px 15px; color: #ffffff; selection-background-color: #8951dc; font-size: 14px; min-height: 22px; }
QLineEdit:focus { border: 1px solid #b984ff; background: rgba(20,15,42,0.95); }
QLineEdit::placeholder { color: #77718d; }
QPushButton { background: rgba(255,255,255,0.045); color: #e9e3fa; border: 1px solid #46405f; border-radius: 12px; padding: 11px 16px; font-size: 13px; font-weight: 650; }
QPushButton:hover { background: rgba(141,91,224,0.20); border-color: #9063cf; }
QPushButton:disabled { color: #6f6881; border-color: #302b44; }
QPushButton#Primary { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #7834d8, stop:0.55 #9147ed, stop:1 #b052ee); border: 1px solid #b783ff; color: white; padding: 13px 22px; font-size: 14px; }
QPushButton#Primary:hover { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #8e43ef, stop:1 #c56aff); }
QPushButton#Step { text-align: left; padding: 13px; border: 1px solid transparent; background: transparent; color: #aaa3c1; }
QPushButton#Step[active="true"] { color: white; background: rgba(137,82,219,0.22); border: 1px solid #8657c9; }
QPushButton#Step[done="true"] { color: #c9b4ff; }
QPushButton#Choice { padding: 15px; min-height: 58px; }
QPushButton#Choice[selected="true"] { border: 1px solid #bd8cff; background: rgba(140,80,224,0.24); color: white; }
QFrame#AvatarFrame { background: rgba(13,12,30,0.72); border: 1px solid #8e63d7; border-radius: 90px; }
QLabel#AvatarHint { color: #aaa2c3; font-size: 12px; }
QProgressBar { background: #24203b; border: 0; border-radius: 5px; height: 7px; text-align: center; }
QProgressBar::chunk { background: #a66af0; border-radius: 5px; }
QFrame#Divider { background: #332c4a; max-height: 1px; }
"""

ACCENTS = {
    "Violet": ("purple", "155, 85, 255"),
    "Bleu": ("blue", "55, 120, 255"),
    "Cyan": ("cyan", "0, 190, 220"),
    "Rose": ("pink", "235, 70, 180"),
    "Vert": ("green", "65, 190, 125"),
    "Orange": ("orange", "240, 145, 45"),
}


def account_slug(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.lower()).strip("-_")
    if not value:
        value = "fivelab-user"
    if not re.match(r"^[a-z_]", value):
        value = "user-" + value
    return value[:31]


class SetupWizard(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("FiveLab OS — Première configuration")
        self.setMinimumSize(940, 650)
        self.resize(1120, 740)
        self.setStyleSheet(STYLE)
        self.current_step = 0
        self.avatar_b64 = ""
        self.avatar_image = QImage()
        self.process: QProcess | None = None
        self.created = False
        self.accent_name = "Violet"
        self.theme_name = "Sombre"
        self._build_ui()
        self._update_steps()

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("Root")
        outer = QVBoxLayout(root)
        outer.setContentsMargins(22, 18, 22, 18)

        shell = QFrame()
        shell.setObjectName("Shell")
        shell_layout = QHBoxLayout(shell)
        shell_layout.setContentsMargins(0, 0, 0, 0)
        shell_layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(238)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(22, 28, 18, 22)
        side.setSpacing(10)

        mark = QLabel("F")
        mark.setObjectName("BrandMark")
        mark.setAlignment(Qt.AlignmentFlag.AlignLeft)
        brand = QLabel("FiveLab OS")
        brand.setObjectName("Brand")
        brand_sub = QLabel("PREMIÈRE CONFIGURATION")
        brand_sub.setObjectName("Eyebrow")
        side.addWidget(mark)
        side.addWidget(brand)
        side.addWidget(brand_sub)
        side.addSpacing(28)

        self.step_buttons = []
        steps = [("01", "Compte"), ("02", "Photo de profil"), ("03", "Personnalisation"), ("04", "Finalisation")]
        for number, name in steps:
            button = QPushButton(f"  {number}    {name}")
            button.setObjectName("Step")
            button.setProperty("active", False)
            button.setProperty("done", False)
            button.clicked.connect(lambda checked=False, idx=len(self.step_buttons): self._go_step(idx))
            self.step_buttons.append(button)
            side.addWidget(button)
        side.addStretch(1)

        live_note = QLabel("MODE LIVE USB\n\nLe compte est créé dans la session temporaire. Les changements disparaissent à l'arrêt du PC.")
        live_note.setObjectName("Info")
        live_note.setWordWrap(True)
        side.addWidget(live_note)

        content = QFrame()
        content.setObjectName("Content")
        main = QVBoxLayout(content)
        main.setContentsMargins(32, 26, 32, 22)
        main.setSpacing(12)

        header = QHBoxLayout()
        heading = QVBoxLayout()
        self.eyebrow = QLabel("ÉTAPE 1 SUR 4")
        self.eyebrow.setObjectName("Eyebrow")
        self.page_title = QLabel("Créons ton compte")
        self.page_title.setObjectName("Title")
        self.page_subtitle = QLabel("Choisis un pseudo et sécurise ta session FiveLab OS.")
        self.page_subtitle.setObjectName("Subtitle")
        heading.addWidget(self.eyebrow)
        heading.addWidget(self.page_title)
        heading.addWidget(self.page_subtitle)
        header.addLayout(heading)
        header.addStretch(1)
        self.progress = QProgressBar()
        self.progress.setFixedWidth(112)
        self.progress.setRange(0, 4)
        self.progress.setValue(1)
        self.progress.setTextVisible(False)
        header.addWidget(self.progress, alignment=Qt.AlignmentFlag.AlignVCenter)
        main.addLayout(header)

        self.stack = QStackedWidget()
        self.stack.addWidget(self._page_account())
        self.stack.addWidget(self._page_avatar())
        self.stack.addWidget(self._page_appearance())
        self.stack.addWidget(self._page_summary())
        main.addWidget(self.stack, 1)

        divider = QFrame()
        divider.setObjectName("Divider")
        main.addWidget(divider)

        footer = QHBoxLayout()
        self.back_button = QPushButton("←  Précédent")
        self.back_button.clicked.connect(self._previous)
        self.back_button.setEnabled(False)
        self.footer_note = QLabel("Aucun disque interne ne sera partitionné ou formaté.")
        self.footer_note.setObjectName("Muted")
        self.next_button = QPushButton("Continuer  →")
        self.next_button.setObjectName("Primary")
        self.next_button.clicked.connect(self._next)
        footer.addWidget(self.back_button)
        footer.addStretch(1)
        footer.addWidget(self.footer_note)
        footer.addStretch(1)
        footer.addWidget(self.next_button)
        main.addLayout(footer)

        shell_layout.addWidget(sidebar)
        shell_layout.addWidget(content, 1)
        outer.addWidget(shell)
        self.setCentralWidget(root)

    def _section(self, title: str, hint: str) -> QVBoxLayout:
        layout = QVBoxLayout()
        label = QLabel(title)
        label.setObjectName("FieldLabel")
        sub = QLabel(hint)
        sub.setObjectName("Muted")
        layout.addWidget(label)
        layout.addWidget(sub)
        return layout

    def _field(self, label_text: str, placeholder: str, secret: bool = False) -> tuple[QVBoxLayout, QLineEdit]:
        layout = QVBoxLayout()
        label = QLabel(label_text)
        label.setObjectName("FieldLabel")
        edit = QLineEdit()
        edit.setPlaceholderText(placeholder)
        if secret:
            edit.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(label)
        layout.addWidget(edit)
        return layout, edit

    def _page_account(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(8, 14, 8, 4)
        layout.setSpacing(16)

        intro = QLabel("Ton espace, tes règles.")
        intro.setStyleSheet("font-size:20px;font-weight:750;color:#ffffff;")
        layout.addWidget(intro)
        row = QHBoxLayout()
        left = QVBoxLayout()
        right = QVBoxLayout()

        l1, self.display_name = self._field("Nom affiché", "Ex. Mrex")
        self.display_name.textChanged.connect(self._suggest_username)
        l2, self.username = self._field("Nom de session Linux", "ex. mrex")
        self.username.setText("mrex")
        self.username.setToolTip("Identifiant système : lettres minuscules, chiffres, tirets et tirets bas.")
        self.username_manual = False
        self.username.textEdited.connect(lambda _: setattr(self, "username_manual", True))
        l3, self.password = self._field("Mot de passe", "8 caractères minimum", True)
        l4, self.password_confirm = self._field("Confirmer le mot de passe", "Saisis-le une seconde fois", True)
        left.addLayout(l1)
        left.addLayout(l2)
        right.addLayout(l3)
        right.addLayout(l4)
        row.addLayout(left)
        row.addSpacing(22)
        row.addLayout(right)
        layout.addLayout(row)

        self.password_strength = QProgressBar()
        self.password_strength.setRange(0, 4)
        self.password_strength.setValue(0)
        self.password_strength.setTextVisible(False)
        self.password.textChanged.connect(self._password_strength)
        layout.addWidget(self.password_strength)
        self.password_hint = QLabel("Le mot de passe sera enregistré par le système, jamais dans le fichier de profil.")
        self.password_hint.setObjectName("Muted")
        layout.addWidget(self.password_hint)
        info = QLabel("Compte Linux local : tu pourras fermer la session Live et te connecter avec ce nouvel utilisateur. Il restera temporaire, car le système fonctionne depuis la clé USB.")
        info.setObjectName("Info")
        info.setWordWrap(True)
        layout.addWidget(info)
        layout.addStretch(1)
        return page

    def _page_avatar(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        layout.setSpacing(12)
        layout.addStretch(1)

        self.avatar_preview = QLabel()
        self.avatar_preview.setFixedSize(172, 172)
        self.avatar_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.avatar_preview.setStyleSheet("background:rgba(125,75,205,0.18);border:2px solid #a87aff;border-radius:86px;color:#cbb6f2;font-size:54px;font-weight:800;")
        self.avatar_preview.setText("F")
        layout.addWidget(self.avatar_preview, alignment=Qt.AlignmentFlag.AlignHCenter)

        title = QLabel("Choisis ton image de profil")
        title.setStyleSheet("font-size:21px;font-weight:750;")
        desc = QLabel("Elle apparaîtra sur l'écran de connexion de ta session.")
        desc.setObjectName("Muted")
        layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(desc, alignment=Qt.AlignmentFlag.AlignHCenter)

        buttons = QHBoxLayout()
        choose = QPushButton("Importer une photo")
        choose.clicked.connect(self._choose_avatar)
        remove = QPushButton("Retirer")
        remove.clicked.connect(self._remove_avatar)
        buttons.addWidget(choose)
        buttons.addWidget(remove)
        layout.addLayout(buttons)
        note = QLabel("Formats pris en charge : PNG, JPG, JPEG, WEBP, BMP — l'image est recadrée en carré.")
        note.setObjectName("Muted")
        note.setWordWrap(True)
        note.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(note)
        layout.addStretch(1)
        return page

    def _page_appearance(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(8, 12, 8, 4)
        layout.setSpacing(18)

        theme_title = QLabel("Thème du bureau")
        theme_title.setObjectName("FieldLabel")
        layout.addWidget(theme_title)
        theme_row = QHBoxLayout()
        self.theme_group = QButtonGroup(self)
        self.theme_buttons = {}
        for label in ("Sombre", "Clair"):
            button = QPushButton(label)
            button.setObjectName("Choice")
            button.setCheckable(True)
            button.setChecked(label == "Sombre")
            self.theme_group.addButton(button)
            self.theme_buttons[label] = button
            button.clicked.connect(lambda checked=False, value=label: self._select_theme(value))
            theme_row.addWidget(button)
        layout.addLayout(theme_row)

        accent_title = QLabel("Couleur d'accent")
        accent_title.setObjectName("FieldLabel")
        layout.addWidget(accent_title)
        accent_row = QGridLayout()
        self.accent_buttons = {}
        self.accent_group = QButtonGroup(self)
        self.accent_group.setExclusive(True)
        colors = {"Violet":"#9b55ff","Bleu":"#3778ff","Cyan":"#00bedc","Rose":"#eb46b4","Vert":"#41be7d","Orange":"#f0912d"}
        for idx, (name, color) in enumerate(colors.items()):
            button = QPushButton(name)
            button.setObjectName("Choice")
            button.setCheckable(True)
            button.setChecked(name == "Violet")
            self.accent_group.addButton(button)
            button.setStyleSheet(f"QPushButton {{ border:1px solid {color}; }} QPushButton:checked {{ background:{color}; color:white; }}")
            button.clicked.connect(lambda checked=False, value=name: self._select_accent(value))
            self.accent_buttons[name] = button
            accent_row.addWidget(button, idx // 3, idx % 3)
        layout.addLayout(accent_row)

        info = QLabel("Ces choix configurent le profil KDE du nouvel utilisateur. Tu pourras les modifier plus tard dans les paramètres.")
        info.setObjectName("Info")
        info.setWordWrap(True)
        layout.addWidget(info)
        layout.addStretch(1)
        return page

    def _page_summary(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(8, 12, 8, 4)
        layout.setSpacing(16)

        self.summary_title = QLabel("Tout est prêt.")
        self.summary_title.setStyleSheet("font-size:22px;font-weight:800;")
        layout.addWidget(self.summary_title)
        self.summary = QLabel()
        self.summary.setObjectName("Info")
        self.summary.setWordWrap(True)
        self.summary.setMinimumHeight(140)
        layout.addWidget(self.summary)

        self.live_warning = QLabel("IMPORTANT — ÉDITION LIVE USB\n\nLe compte Linux, le mot de passe, la photo et les paramètres sont créés dans la couche temporaire de la clé. Ils seront perdus quand tu éteindras ou redémarreras le PC. Aucun disque interne ne sera modifié.")
        self.live_warning.setWordWrap(True)
        self.live_warning.setStyleSheet("color:#ffe8b0;background:rgba(166,112,26,0.16);border:1px solid rgba(244,178,66,0.65);border-radius:14px;padding:15px;")
        layout.addWidget(self.live_warning)
        self.result_label = QLabel("")
        self.result_label.setWordWrap(True)
        layout.addWidget(self.result_label)
        layout.addStretch(1)
        return page

    def _suggest_username(self, text: str) -> None:
        if not self.username_manual:
            self.username.setText(account_slug(text) if text.strip() else "")

    def _password_strength(self, text: str) -> None:
        score = 0
        if len(text) >= 8: score += 1
        if len(text) >= 12: score += 1
        if re.search(r"[A-Z]", text) and re.search(r"[a-z]", text): score += 1
        if re.search(r"\d", text) and re.search(r"[^A-Za-z0-9]", text): score += 1
        self.password_strength.setValue(score)

    def _choose_avatar(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Choisir une photo de profil", str(Path.home()),
            "Images (*.png *.jpg *.jpeg *.webp *.bmp)"
        )
        if not path:
            return
        image = QImage(path)
        if image.isNull():
            QMessageBox.warning(self, APP, "Cette image ne peut pas être ouverte.")
            return
        side = min(image.width(), image.height())
        x = (image.width() - side) // 2
        y = (image.height() - side) // 2
        self.avatar_image = image.copy(x, y, side, side).scaled(
            AVATAR_SIZE, AVATAR_SIZE,
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        buffer = QBuffer()
        buffer.open(QIODevice.OpenModeFlag.WriteOnly)
        self.avatar_image.save(buffer, "PNG")
        self.avatar_b64 = bytes(buffer.data().toBase64()).decode("ascii")
        self._render_avatar()

    def _render_avatar(self) -> None:
        if self.avatar_image.isNull():
            self.avatar_preview.setPixmap(QPixmap())
            self.avatar_preview.setText("F")
            return
        source = QPixmap.fromImage(self.avatar_image).scaled(
            168, 168, Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        result = QPixmap(172, 172)
        result.fill(Qt.GlobalColor.transparent)
        painter = QPainter(result)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        path = QPainterPath()
        path.addEllipse(2, 2, 168, 168)
        painter.setClipPath(path)
        painter.drawPixmap(2, 2, source)
        painter.end()
        self.avatar_preview.setText("")
        self.avatar_preview.setPixmap(result)

    def _remove_avatar(self) -> None:
        self.avatar_image = QImage()
        self.avatar_b64 = ""
        self._render_avatar()

    def _select_theme(self, theme: str) -> None:
        self.theme_name = theme
        for name, button in self.theme_buttons.items():
            button.setChecked(name == theme)
            button.setProperty("selected", name == theme)
            button.style().unpolish(button)
            button.style().polish(button)

    def _select_accent(self, accent: str) -> None:
        self.accent_name = accent
        for name, button in self.accent_buttons.items():
            button.setChecked(name == accent)
            button.setProperty("selected", name == accent)
            button.style().unpolish(button)
            button.style().polish(button)

    def _validate_account(self) -> bool:
        display = self.display_name.text().strip()
        username = self.username.text().strip().lower()
        password = self.password.text()
        confirm = self.password_confirm.text()
        if not display:
            QMessageBox.warning(self, APP, "Saisis le nom à afficher.")
            self.display_name.setFocus()
            return False
        if len(display) > 40:
            QMessageBox.warning(self, APP, "Le nom affiché doit contenir 40 caractères maximum.")
            return False
        if not re.fullmatch(r"[a-z_][a-z0-9_-]{0,30}", username):
            QMessageBox.warning(self, APP, "Identifiant invalide. Utilise des minuscules, chiffres, tirets ou tirets bas (31 caractères maximum).")
            self.username.setFocus()
            return False
        if username in {"root","bin","daemon","nobody","liveuser","games","systemd-network","systemd-resolve","sync","shutdown","halt"}:
            QMessageBox.warning(self, APP, "Cet identifiant est réservé. Choisis-en un autre.")
            return False
        if len(password) < 8:
            QMessageBox.warning(self, APP, "Le mot de passe doit contenir au moins 8 caractères.")
            self.password.setFocus()
            return False
        if password != confirm:
            QMessageBox.warning(self, APP, "Les deux mots de passe ne correspondent pas.")
            self.password_confirm.setFocus()
            return False
        return True

    def _go_step(self, step: int) -> None:
        if step <= self.current_step and not self.created:
            self.current_step = step
            self.stack.setCurrentIndex(step)
            self._update_steps()

    def _next(self) -> None:
        if self.created:
            self.close()
            return
        if self.current_step == 0 and not self._validate_account():
            return
        if self.current_step < 3:
            self.current_step += 1
            if self.current_step == 3:
                self._refresh_summary()
            self.stack.setCurrentIndex(self.current_step)
            self._update_steps()
            return
        self._create_account()

    def _previous(self) -> None:
        if self.current_step > 0 and not self.created:
            self.current_step -= 1
            self.stack.setCurrentIndex(self.current_step)
            self._update_steps()

    def _refresh_summary(self) -> None:
        avatar_status = "Photo importée" if self.avatar_b64 else "Avatar FiveLab par défaut"
        self.summary.setText(
            f"<b>Nom affiché</b> : {self.display_name.text().strip()}<br>"
            f"<b>Identifiant Linux</b> : {self.username.text().strip()}<br>"
            f"<b>Photo</b> : {avatar_status}<br>"
            f"<b>Thème</b> : {self.theme_name}<br>"
            f"<b>Couleur</b> : {self.accent_name}"
        )

    def _update_steps(self) -> None:
        names = ["Compte", "Photo de profil", "Personnalisation", "Finalisation"]
        self.eyebrow.setText(f"ÉTAPE {self.current_step + 1} SUR 4")
        self.progress.setValue(self.current_step + 1)
        titles = [
            ("Créons ton compte", "Choisis ton pseudo et sécurise ta session FiveLab OS."),
            ("Ajoute une touche personnelle", "Choisis la photo qui représentera ton compte."),
            ("Personnalise ton bureau", "Sélectionne le thème et la couleur de ton environnement."),
            ("Vérifie ton profil", "Ton compte local sera créé dans la session Live.")
        ]
        self.page_title.setText(titles[self.current_step][0])
        self.page_subtitle.setText(titles[self.current_step][1])
        for idx, button in enumerate(self.step_buttons):
            button.setProperty("active", idx == self.current_step)
            button.setProperty("done", idx < self.current_step)
            button.style().unpolish(button)
            button.style().polish(button)
        self.back_button.setEnabled(self.current_step > 0)
        if self.created:
            self.next_button.setText("Terminer  ✓")
        else:
            self.next_button.setText("Créer mon compte  →" if self.current_step == 3 else "Continuer  →")

    def _create_account(self) -> None:
        if not self._validate_account():
            self.current_step = 0
            self.stack.setCurrentIndex(0)
            self._update_steps()
            return
        payload = {
            "display_name": self.display_name.text().strip(),
            "username": self.username.text().strip().lower(),
            "password": self.password.text(),
            "avatar_png_base64": self.avatar_b64,
            "theme": self.theme_name.lower(),
            "accent": ACCENTS[self.accent_name][0],
            "accent_rgb": ACCENTS[self.accent_name][1],
            "current_user": getpass.getuser()
        }
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        payload["password"] = ""
        self.password.clear()
        self.password_confirm.clear()
        self.next_button.setEnabled(False)
        self.back_button.setEnabled(False)
        self.next_button.setText("Création du compte…")
        self.result_label.setText("Demande d'autorisation système…")
        self.process = QProcess(self)
        self.process.started.connect(lambda: self._send_payload(data))
        self.process.finished.connect(self._creation_finished)
        self.process.errorOccurred.connect(self._creation_error)
        self.process.start("pkexec", ["/usr/libexec/fivelab-create-user"])

    def _send_payload(self, data: bytes) -> None:
        if self.process:
            self.process.write(data)
            self.process.closeWriteChannel()

    def _creation_error(self, _error) -> None:
        if self.process:
            detail = self.process.errorString()
        else:
            detail = "Le service d'autorisation n'a pas démarré."
        self.next_button.setEnabled(True)
        self.back_button.setEnabled(True)
        self.next_button.setText("Réessayer")
        self.result_label.setText(f"Erreur : {detail}")
        QMessageBox.warning(self, APP, f"Impossible de lancer l'autorisation système.\n\n{detail}\n\nVérifie que la session Live dispose de son agent Polkit.")

    def _creation_finished(self, exit_code: int, _exit_status) -> None:
        stdout = bytes(self.process.readAllStandardOutput()).decode("utf-8", "replace") if self.process else ""
        stderr = bytes(self.process.readAllStandardError()).decode("utf-8", "replace") if self.process else ""
        self.next_button.setEnabled(True)
        self.back_button.setEnabled(False)
        if exit_code == 0:
            try:
                result = json.loads(stdout.strip().splitlines()[-1])
            except (ValueError, IndexError):
                result = {"ok": True, "message": "Compte créé."}
            self.created = True
            self.next_button.setText("Terminer  ✓")
            self.page_title.setText("Ton compte FiveLab est prêt")
            self.page_subtitle.setText("Tu peux maintenant ouvrir ta propre session.")
            self.eyebrow.setText("CONFIGURATION TERMINÉE")
            self.progress.setValue(4)
            self.summary.setText(
                f"<b>Compte créé :</b> {self.username.text().strip()}<br>"
                f"<b>Nom affiché :</b> {self.display_name.text().strip()}<br>"
                f"<b>Avatar :</b> {'personnalisé' if self.avatar_b64 else 'FiveLab par défaut'}<br>"
                f"<b>Thème :</b> {self.theme_name} · <b>Couleur :</b> {self.accent_name}"
            )
            self.live_warning.setText(
                "POUR OUVRIR TON COMPTE\n\nOuvre le menu de session de KDE, choisis « Déconnexion », puis sélectionne ton nouvel utilisateur à l'écran de connexion et saisis le mot de passe.\n\nRappel : cette édition Live fonctionne en RAM. Le compte et ses fichiers disparaîtront à l'arrêt du PC."
            )
            self.result_label.setObjectName("Success")
            self.result_label.setText("✓  Compte Linux créé avec succès.")
            self.stack.setCurrentIndex(3)
            self._update_steps()
            self.page_title.setText("Ton compte FiveLab est prêt")
            self.page_subtitle.setText("Déconnecte-toi pour ouvrir ta nouvelle session.")
            QMessageBox.information(self, APP, "Ton compte a été créé. Déconnecte-toi de la session Live actuelle pour ouvrir ta nouvelle session FiveLab.")
        else:
            try:
                result = json.loads(stdout.strip().splitlines()[-1])
                message = result.get("error", "La création du compte a échoué.")
            except (ValueError, IndexError):
                message = stderr.strip() or "La création du compte a échoué."
            self.next_button.setText("Réessayer")
            self.result_label.setText(f"Échec : {message}")
            QMessageBox.warning(self, APP, message)

def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(APP)
    app.setStyle("Fusion")
    window = SetupWizard()
    window.show()
    return app.exec()

if __name__ == "__main__":
    raise SystemExit(main())
