#!/usr/bin/python3
"""FiveLab OS Live control centre. No account creation is required."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, QSize
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QFrame, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QGridLayout, QStackedWidget, QScrollArea,
    QSizePolicy
)

APP = "FiveLab OS"
DETECTOR = "/usr/share/fivelab-os/autoconfig/detect_hardware.py"
STYLE = r"""
* { font-family: "Inter", "Noto Sans", sans-serif; }
QMainWindow, QWidget#Root { background:#090816; color:#f5f1ff; }
QFrame#Sidebar { background:#0d0b1c; border-right:1px solid #27203e; }
QFrame#Main { background:transparent; }
QLabel { color:#f5f1ff; background:transparent; }
QLabel#BrandMark { color:#c58cff; font-size:42px; font-weight:900; }
QLabel#Brand { color:#ffffff; font-size:21px; font-weight:850; }
QLabel#Version { color:#8f86aa; font-size:10px; letter-spacing:1px; }
QLabel#Eyebrow { color:#b88aff; font-size:10px; font-weight:800; letter-spacing:2px; }
QLabel#PageTitle { color:#ffffff; font-size:28px; font-weight:850; }
QLabel#SubTitle { color:#aaa3c1; font-size:13px; }
QLabel#HeroTitle { color:#ffffff; font-size:30px; font-weight:850; }
QLabel#HeroSub { color:#dfd7f3; font-size:13px; }
QLabel#CardTitle { color:#e7dcff; font-size:14px; font-weight:800; }
QLabel#CardText { color:#aaa3c1; font-size:12px; }
QLabel#StatValue { color:#ffffff; font-size:19px; font-weight:800; }
QLabel#StatName { color:#a99ec4; font-size:10px; font-weight:800; letter-spacing:1px; }
QLabel#LivePill { color:#c8f8df; background:rgba(42,177,116,0.12); border:1px solid rgba(65,205,147,0.4); border-radius:10px; padding:7px 11px; font-size:11px; font-weight:800; }
QLabel#Info { color:#c9c1dc; background:rgba(126,79,193,0.12); border:1px solid rgba(151,103,220,0.3); border-radius:12px; padding:12px; font-size:12px; }
QFrame#Hero { background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #35205f,stop:0.48 #20204c,stop:1 #11284c); border:1px solid #7251a8; border-radius:20px; }
QFrame#Card { background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #19152d,stop:1 #11182c); border:1px solid #382d59; border-radius:16px; }
QFrame#Card:hover { border:1px solid #8a5bd0; }
QFrame#Stat { background:rgba(22,18,42,0.92); border:1px solid #342a50; border-radius:14px; }
QPushButton { background:rgba(255,255,255,0.045); color:#e8e1f8; border:1px solid #463b62; border-radius:11px; padding:10px 14px; font-size:12px; font-weight:700; }
QPushButton:hover { background:rgba(146,89,222,0.18); border-color:#a274e3; }
QPushButton#Primary { background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #7936d7,stop:1 #b34fe8); color:#ffffff; border:1px solid #bd8cff; padding:12px 18px; font-size:13px; }
QPushButton#Primary:hover { background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #9250ec,stop:1 #c866f1); }
QPushButton#Nav { text-align:left; background:transparent; border:1px solid transparent; color:#a9a2c2; padding:12px 14px; }
QPushButton#Nav:checked { color:#ffffff; background:rgba(133,79,211,0.22); border:1px solid #65428e; }
QPushButton#Nav:hover { background:rgba(133,79,211,0.12); }
QScrollArea { border:0; background:transparent; }
QScrollBar:vertical { background:transparent; width:8px; margin:4px; }
QScrollBar::handle:vertical { background:#49376c; border-radius:4px; min-height:28px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height:0; }
"""

def launch(command: str, *args: str) -> bool:
    path = shutil.which(command)
    if not path:
        return False
    try:
        subprocess.Popen([path, *args], start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except OSError:
        return False

def flatpak_app(app_id: str) -> bool:
    flatpak = shutil.which("flatpak")
    if not flatpak:
        return False
    try:
        check = subprocess.run([flatpak, "info", app_id], stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, timeout=4)
        if check.returncode:
            return False
        subprocess.Popen([flatpak, "run", app_id], start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except (OSError, subprocess.TimeoutExpired):
        return False

def open_touchpad_settings() -> None:
    if launch("systemsettings", "kcm_touchpad"):
        return
    launch("systemsettings")

class HubWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("FiveLab OS — Centre de contrôle")
        self.setMinimumSize(980, 650)
        self.resize(1240, 820)
        self.setStyleSheet(STYLE)
        self.report: dict = {}
        self.nav_buttons: list[QPushButton] = []
        self.pages = QStackedWidget()
        self._build()
        QTimer.singleShot(250, self._load_hardware_summary)

    def _build(self) -> None:
        root = QWidget()
        root.setObjectName("Root")
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        side = QFrame()
        side.setObjectName("Sidebar")
        side.setFixedWidth(238)
        sl = QVBoxLayout(side)
        sl.setContentsMargins(18, 24, 18, 18)
        sl.setSpacing(7)

        mark = QLabel("F")
        mark.setObjectName("BrandMark")
        brand = QLabel("FiveLab OS")
        brand.setObjectName("Brand")
        version = QLabel("LIVE EDITION  •  BUILD")
        version.setObjectName("Version")
        sl.addWidget(mark)
        sl.addWidget(brand)
        sl.addWidget(version)
        sl.addSpacing(28)

        navs = [
            ("⌂", "Accueil"),
            ("▣", "Mon ordinateur"),
            ("◈", "Gaming"),
            ("⌘", "Développement"),
            ("⚙", "Paramètres"),
        ]
        for idx, (symbol, text) in enumerate(navs):
            btn = QPushButton(f"{symbol}    {text}")
            btn.setObjectName("Nav")
            btn.setCheckable(True)
            btn.setChecked(idx == 0)
            btn.clicked.connect(lambda checked=False, i=idx: self._navigate(i))
            self.nav_buttons.append(btn)
            sl.addWidget(btn)
        sl.addStretch(1)

        live = QLabel("●  SESSION LIVE\n\nAucun compte à créer.\n\nTu peux utiliser FiveLab immédiatement. Les changements sont temporaires et disparaissent à l'arrêt du PC.")
        live.setObjectName("Info")
        live.setWordWrap(True)
        sl.addWidget(live)
        sl.addSpacing(6)
        foot = QLabel("FiveLab OS  ·  Session USB")
        foot.setObjectName("Version")
        sl.addWidget(foot)

        main_wrap = QFrame()
        main_wrap.setObjectName("Main")
        ml = QVBoxLayout(main_wrap)
        ml.setContentsMargins(26, 22, 26, 18)
        ml.setSpacing(14)

        top = QHBoxLayout()
        top_text = QVBoxLayout()
        self.top_eyebrow = QLabel("TON ESPACE")
        self.top_eyebrow.setObjectName("Eyebrow")
        self.top_title = QLabel("Bienvenue dans FiveLab")
        self.top_title.setObjectName("PageTitle")
        self.top_subtitle = QLabel("Un système pensé pour jouer, créer et développer.")
        self.top_subtitle.setObjectName("SubTitle")
        top_text.addWidget(self.top_eyebrow)
        top_text.addWidget(self.top_title)
        top_text.addWidget(self.top_subtitle)
        top.addLayout(top_text)
        top.addStretch(1)
        pill = QLabel("●  LIVE USB  ·  RAM")
        pill.setObjectName("LivePill")
        top.addWidget(pill, alignment=Qt.AlignmentFlag.AlignTop)
        ml.addLayout(top)

        self.pages.addWidget(self._home_page())
        self.pages.addWidget(self._computer_page())
        self.pages.addWidget(self._gaming_page())
        self.pages.addWidget(self._development_page())
        self.pages.addWidget(self._settings_page())
        ml.addWidget(self.pages, 1)
        layout.addWidget(side)
        layout.addWidget(main_wrap, 1)
        self.setCentralWidget(root)

    def _scroll_page(self) -> tuple[QScrollArea, QWidget, QVBoxLayout]:
        content = QWidget()
        box = QVBoxLayout(content)
        box.setContentsMargins(0, 0, 4, 10)
        box.setSpacing(16)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(content)
        return scroll, content, box

    def _card(self, title: str, description: str, button_text: str,
              callback, accent: bool = False) -> QFrame:
        card = QFrame()
        card.setObjectName("Card")
        card.setMinimumHeight(154)
        v = QVBoxLayout(card)
        v.setContentsMargins(17, 15, 17, 15)
        h = QHBoxLayout()
        title_label = QLabel(title)
        title_label.setObjectName("CardTitle")
        h.addWidget(title_label)
        h.addStretch(1)
        v.addLayout(h)
        desc = QLabel(description)
        desc.setObjectName("CardText")
        desc.setWordWrap(True)
        v.addWidget(desc, 1)
        button = QPushButton(button_text)
        if accent:
            button.setObjectName("Primary")
        button.clicked.connect(callback)
        v.addWidget(button, alignment=Qt.AlignmentFlag.AlignLeft)
        return card

    def _stat(self, label: str, value: str, detail: str = "") -> tuple[QFrame, QLabel]:
        frame = QFrame()
        frame.setObjectName("Stat")
        v = QVBoxLayout(frame)
        v.setContentsMargins(15, 12, 15, 12)
        name = QLabel(label.upper())
        name.setObjectName("StatName")
        val = QLabel(value)
        val.setObjectName("StatValue")
        sub = QLabel(detail)
        sub.setObjectName("CardText")
        v.addWidget(name)
        v.addWidget(val)
        v.addWidget(sub)
        return frame, val

    def _home_page(self) -> QWidget:
        scroll, content, box = self._scroll_page()
        hero = QFrame()
        hero.setObjectName("Hero")
        hl = QVBoxLayout(hero)
        hl.setContentsMargins(26, 24, 26, 22)
        hl.setSpacing(9)
        eyebrow = QLabel("FIVELAB OS  /  DÉCOUVERTE")
        eyebrow.setObjectName("Eyebrow")
        title = QLabel("Ton PC. Ton espace. Ta liberté.")
        title.setObjectName("HeroTitle")
        title.setWordWrap(True)
        sub = QLabel("Le bureau est prêt. Explore FiveLab sans créer de compte et sans installer quoi que ce soit sur le SSD.")
        sub.setObjectName("HeroSub")
        sub.setWordWrap(True)
        actions = QHBoxLayout()
        start = QPushButton("Entrer sur le bureau  →")
        start.setObjectName("Primary")
        start.clicked.connect(self._enter_desktop)
        diagnose = QPushButton("Analyser mon PC")
        diagnose.clicked.connect(self.open_hardware)
        actions.addWidget(start)
        actions.addWidget(diagnose)
        actions.addStretch(1)
        hl.addWidget(eyebrow)
        hl.addWidget(title)
        hl.addWidget(sub)
        hl.addSpacing(6)
        hl.addLayout(actions)
        box.addWidget(hero)

        stats = QGridLayout()
        stats.setSpacing(10)
        self.cpu_value = QLabel("Analyse…")
        self.ram_value = QLabel("Analyse…")
        self.gpu_value = QLabel("Analyse…")
        for idx, (name, value, detail) in enumerate([
            ("Processeur", "Analyse…", "Détecté sur cet ordinateur"),
            ("Mémoire", "Analyse…", "RAM disponible"),
            ("Carte graphique", "Analyse…", "Contrôleur vidéo")
        ]):
            frame, val = self._stat(name, value, detail)
            if idx == 0: self.cpu_value = val
            elif idx == 1: self.ram_value = val
            else: self.gpu_value = val
            stats.addWidget(frame, 0, idx)
        box.addLayout(stats)

        section = QLabel("ACCÈS RAPIDES")
        section.setObjectName("Eyebrow")
        box.addWidget(section)
        grid = QGridLayout()
        grid.setSpacing(12)
        grid.addWidget(self._card("Diagnostic matériel", "CPU, carte mère, GPU, mémoire, stockage, réseau et firmware.", "Ouvrir le diagnostic", self.open_hardware, True), 0, 0)
        grid.addWidget(self._card("Pavé tactile & souris", "Ajuster la vitesse du curseur, le défilement et le clic tactile.", "Configurer le pavé tactile", open_touchpad_settings), 0, 1)
        grid.addWidget(self._card("Paramètres système", "Écran, Wi-Fi, Bluetooth, son, énergie et apparence KDE.", "Ouvrir les paramètres", lambda: launch("systemsettings")), 1, 0)
        grid.addWidget(self._card("Fichiers & terminal", "Accéder aux dossiers de cette session ou ouvrir une console.", "Ouvrir Dolphin", lambda: launch("dolphin")), 1, 1)
        box.addLayout(grid)
        note = QLabel("La session Live fonctionne depuis la clé USB avec une couche temporaire en RAM. Rien n'est installé sur le SSD interne.")
        note.setObjectName("Info")
        note.setWordWrap(True)
        box.addWidget(note)
        return scroll

    def _computer_page(self) -> QWidget:
        scroll, content, box = self._scroll_page()
        intro = QLabel("Vérifie ce que FiveLab détecte sur cet ordinateur.")
        intro.setObjectName("SubTitle")
        box.addWidget(intro)
        grid = QGridLayout()
        grid.setSpacing(12)
        grid.addWidget(self._card("Analyse complète", "Rapport détaillé du processeur, de la carte mère, de la mémoire, du GPU, du stockage et du firmware.", "Lancer l'analyse", self.open_hardware, True), 0, 0)
        grid.addWidget(self._card("Pavé tactile", "Détection et réglages du périphérique de pointage.", "Réglages pavé tactile", open_touchpad_settings), 0, 1)
        grid.addWidget(self._card("Affichage", "Résolution, écran tactile, rotation et moniteurs.", "Paramètres d'affichage", lambda: launch("systemsettings", "kcm_kscreen")), 1, 0)
        grid.addWidget(self._card("Réseau", "Gérer les connexions Wi-Fi et Ethernet.", "Paramètres réseau", lambda: launch("systemsettings", "kcm_networkmanagement")), 1, 1)
        box.addLayout(grid)
        return scroll

    def _gaming_page(self) -> QWidget:
        scroll, content, box = self._scroll_page()
        box.addWidget(QLabel("Retrouve les applications de jeu disponibles sur cette image."))
        grid = QGridLayout()
        grid.setSpacing(12)
        steam_available = bool(shutil.which("steam"))
        steam_desc = "Lancer Steam et accéder à ta bibliothèque." if steam_available else "Steam n'est pas disponible dans cette édition Live."
        grid.addWidget(self._card("Steam", steam_desc, "Lancer Steam" if steam_available else "Non installé",
                                  lambda: launch("steam") if steam_available else None, steam_available), 0, 0)
        grid.addWidget(self._card("Paramètres manette", "Configurer les manettes et périphériques de jeu.", "Paramètres système", lambda: launch("systemsettings", "kcm_gamecontroller")), 0, 1)
        grid.addWidget(self._card("Performances", "Consulter les composants et identifier la carte graphique utilisée.", "Voir mon matériel", self.open_hardware), 1, 0)
        box.addLayout(grid)
        note = QLabel("Les performances de jeu et la compatibilité dépendent du matériel et des jeux. Cette édition sert d'abord à tester la reconnaissance du PC.")
        note.setObjectName("Info")
        note.setWordWrap(True)
        box.addWidget(note)
        return scroll

    def _development_page(self) -> QWidget:
        scroll, content, box = self._scroll_page()
        box.addWidget(QLabel("Les outils de base pour commencer à travailler."))
        grid = QGridLayout()
        grid.setSpacing(12)
        grid.addWidget(self._card("Terminal", "Ouvrir Konsole pour travailler en ligne de commande.", "Ouvrir Konsole", lambda: launch("konsole"), True), 0, 0)
        code_available = bool(shutil.which("code"))
        grid.addWidget(self._card("Visual Studio Code", "Éditeur de code, si installé dans l'image.", "Ouvrir VS Code" if code_available else "Non installé",
                                  lambda: launch("code") if code_available else None, code_available), 0, 1)
        grid.addWidget(self._card("Dossiers", "Accéder aux documents de la session Live.", "Ouvrir Dolphin", lambda: launch("dolphin")), 1, 0)
        box.addLayout(grid)
        return scroll

    def _settings_page(self) -> QWidget:
        scroll, content, box = self._scroll_page()
        box.addWidget(QLabel("Configure les périphériques et l'apparence de ta session."))
        grid = QGridLayout()
        grid.setSpacing(12)
        grid.addWidget(self._card("Pavé tactile", "Vitesse du curseur, clic par pression, défilement à deux doigts.", "Ouvrir les réglages", open_touchpad_settings, True), 0, 0)
        grid.addWidget(self._card("Apparence", "Thème, couleurs, polices et effets du bureau.", "Personnaliser KDE", lambda: launch("systemsettings", "kcm_lookandfeel")), 0, 1)
        grid.addWidget(self._card("Écran", "Résolution et disposition des écrans.", "Configurer l'écran", lambda: launch("systemsettings", "kcm_kscreen")), 1, 0)
        grid.addWidget(self._card("Son", "Sortie audio, volume et microphone.", "Configurer le son", lambda: launch("systemsettings", "kcm_pulseaudio")), 1, 1)
        box.addLayout(grid)
        return scroll

    def _navigate(self, index: int) -> None:
        self.pages.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)
        titles = [
            ("TON ESPACE", "Bienvenue dans FiveLab", "Un système pensé pour jouer, créer et développer."),
            ("MATÉRIEL", "Mon ordinateur", "Tout ce que FiveLab détecte sur cette machine."),
            ("JEUX", "Gaming", "Tes outils de jeu, sans fausses promesses."),
            ("CRÉATION", "Développement", "Un espace simple pour créer et coder."),
            ("RÉGLAGES", "Paramètres", "Ajuste ton environnement FiveLab.")
        ]
        self.top_eyebrow.setText(titles[index][0])
        self.top_title.setText(titles[index][1])
        self.top_subtitle.setText(titles[index][2])

    def _load_hardware_summary(self) -> None:
        try:
            result = subprocess.run([sys.executable, DETECTOR], capture_output=True,
                                    text=True, timeout=8, check=True)
            data = json.loads(result.stdout)
            cpu = data.get("cpu", {}).get("model", "Non détecté")
            mem = data.get("memory", {}).get("total_gib", "?")
            gpus = data.get("gpus", [])
            gpu = gpus[0].get("description") or gpus[0].get("vendor") if gpus else "Non détectée"
            self.cpu_value.setText(cpu)
            self.ram_value.setText(f"{mem} Go")
            self.gpu_value.setText(gpu)
        except Exception:
            self.cpu_value.setText("Non détecté")
            self.ram_value.setText("—")
            self.gpu_value.setText("Voir le diagnostic")

    def open_hardware(self) -> None:
        launch("fivelab-hardware-info")

    def _enter_desktop(self) -> None:
        marker = Path.home() / ".config" / "fivelab" / "welcome-dismissed"
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text("ok\\n", encoding="utf-8")
        self.close()

def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(APP)
    app.setOrganizationName("FiveLab")
    app.setStyle("Fusion")
    window = HubWindow()
    window.showMaximized()
    return app.exec()

if __name__ == "__main__":
    raise SystemExit(main())
