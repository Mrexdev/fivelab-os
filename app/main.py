import os
import shutil
import subprocess
import sys
from pathlib import Path

import psutil
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QGridLayout, QMessageBox, QProgressBar, QLineEdit
)

APP_NAME = "FiveLab Hub"


def launch_first_available(candidates):
    for candidate in candidates:
        executable = shutil.which(candidate)
        if executable:
            subprocess.Popen([executable], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
    return False


class Panel(QFrame):
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.setObjectName("panel")
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(18, 15, 18, 15)
        self.layout.setSpacing(10)
        heading = QLabel(title)
        heading.setObjectName("panelTitle")
        self.layout.addWidget(heading)


class FiveLabHub(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FiveLab OS — Hub")
        self.resize(1180, 760)
        self.setMinimumSize(900, 620)
        self.setStyleSheet("""
            QWidget { background: #08091a; color: #f5f2ff; font-family: 'Inter', 'Noto Sans', sans-serif; }
            #topbar { background: #0c0b20; border-bottom: 1px solid #39206d; }
            #brand { font-size: 21px; font-weight: 800; }
            #muted { color: #b6afd0; }
            #panel { background: rgba(18, 15, 43, 0.96); border: 1px solid #6534a5; border-radius: 18px; }
            #panelTitle { font-size: 16px; font-weight: 700; color: #e8d8ff; }
            QPushButton { background: #21164a; border: 1px solid #7541c7; border-radius: 12px; padding: 11px 14px; text-align: left; font-weight: 600; }
            QPushButton:hover { background: #382071; border: 1px solid #b65bff; }
            QPushButton#primary { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #8b24f5, stop:1 #2469ff); border: 0; text-align: center; }
            QLineEdit { background: #100e2a; border: 1px solid #57328e; border-radius: 12px; padding: 12px; color: white; }
            QProgressBar { background: #25213e; border: 0; border-radius: 6px; height: 9px; text-align: center; }
            QProgressBar::chunk { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #b32cff, stop:1 #2588ff); border-radius: 6px; }
        """)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        top = QFrame()
        top.setObjectName("topbar")
        top_layout = QHBoxLayout(top)
        top_layout.setContentsMargins(24, 13, 24, 13)
        brand = QLabel("F   FiveLab OS")
        brand.setObjectName("brand")
        top_layout.addWidget(brand)
        top_layout.addStretch(1)
        self.clock = QLabel()
        self.clock.setObjectName("muted")
        top_layout.addWidget(self.clock)
        root.addWidget(top)

        body = QHBoxLayout()
        body.setContentsMargins(22, 20, 22, 20)
        body.setSpacing(16)
        root.addLayout(body, 1)

        left = QVBoxLayout()
        left.setSpacing(12)
        welcome = QLabel("Bonjour, MREX")
        welcome.setFont(QFont("Inter", 22, QFont.Bold))
        subtitle = QLabel("Votre espace gaming et création.")
        subtitle.setObjectName("muted")
        left.addWidget(welcome)
        left.addWidget(subtitle)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Rechercher une application, un jeu, un fichier…")
        left.addWidget(self.search)

        games = Panel("Jeux & plateformes")
        for label, candidates in [
            ("Steam — Bibliothèque", ["steam"]),
            ("Epic / GOG — Heroic", ["heroic"]),
            ("Windows apps — Bottles", ["bottles"]),
        ]:
            btn = QPushButton(label)
            btn.clicked.connect(lambda checked=False, c=candidates, l=label: self.launch(c, l))
            games.layout.addWidget(btn)
        left.addWidget(games)

        apps = Panel("Applications")
        for label, candidates in [
            ("Discord", ["discord", "Discord"]),
            ("VS Code", ["code", "codium"]),
            ("OBS Studio", ["obs"]),
            ("Fichiers", ["dolphin"]),
            ("Terminal", ["konsole"]),
        ]:
            btn = QPushButton(label)
            btn.clicked.connect(lambda checked=False, c=candidates, l=label: self.launch(c, l))
            apps.layout.addWidget(btn)
        left.addWidget(apps)

        fivem = Panel("FiveM — compatibilité")
        status = QLabel("Client Linux non pris en charge officiellement par Cfx.re.")
        status.setWordWrap(True)
        status.setObjectName("muted")
        fivem.layout.addWidget(status)
        fivem_btn = QPushButton("Ouvrir les informations de compatibilité")
        fivem_btn.clicked.connect(lambda: self.open_url("https://support.cfx.re/hc/en-us/articles/8016397932444-FiveM-Client-and-Server-Platform-Support-FAQ"))
        fivem.layout.addWidget(fivem_btn)
        left.addWidget(fivem)
        left.addStretch(1)
        body.addLayout(left, 3)

        center = QVBoxLayout()
        center.addStretch(1)
        logo = QLabel("F")
        logo.setAlignment(Qt.AlignCenter)
        logo.setStyleSheet("font-size: 150px; font-weight: 900; color: #b84dff;")
        title = QLabel("FiveLab OS")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 42px; font-weight: 800;")
        tagline = QLabel("GAMING  •  CRÉATION  •  PERFORMANCE")
        tagline.setAlignment(Qt.AlignCenter)
        tagline.setObjectName("muted")
        center.addWidget(logo)
        center.addWidget(title)
        center.addWidget(tagline)
        center.addStretch(1)
        body.addLayout(center, 4)

        right = QVBoxLayout()
        right.setSpacing(12)
        perf = Panel("Performances en direct")
        self.cpu_label, self.cpu_bar = self.metric(perf, "CPU")
        self.ram_label, self.ram_bar = self.metric(perf, "RAM")
        self.gpu_label, self.gpu_bar = self.metric(perf, "GPU")
        right.addWidget(perf)

        gaming = Panel("Mode Gaming")
        gaming_desc = QLabel("Profil de réglages à appliquer avant une session.")
        gaming_desc.setWordWrap(True)
        gaming_desc.setObjectName("muted")
        gaming.layout.addWidget(gaming_desc)
        gaming_btn = QPushButton("Activer le profil Gaming")
        gaming_btn.clicked.connect(lambda: QMessageBox.information(self, "Mode Gaming", "Le profil Gaming sera connecté aux réglages système dans une prochaine étape. Aucun réglage système n'est modifié par ce prototype."))
        gaming.layout.addWidget(gaming_btn)
        right.addWidget(gaming)

        storage = Panel("Stockage système")
        self.disk_label, self.disk_bar = self.metric(storage, "Disque principal")
        right.addWidget(storage)
        right.addStretch(1)
        body.addLayout(right, 3)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_stats)
        self.timer.start(1500)
        self.refresh_stats()

    def metric(self, panel, name):
        label = QLabel(name)
        panel.layout.addWidget(label)
        value = QLabel("—")
        value.setObjectName("muted")
        panel.layout.addWidget(value)
        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setValue(0)
        panel.layout.addWidget(bar)
        return value, bar

    def refresh_stats(self):
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent
        disk = psutil.disk_usage(str(Path.home())).percent
        self.cpu_label.setText(f"{cpu:.0f} %")
        self.cpu_bar.setValue(int(cpu))
        self.ram_label.setText(f"{ram:.0f} %")
        self.ram_bar.setValue(int(ram))
        self.disk_label.setText(f"{disk:.0f} % utilisé")
        self.disk_bar.setValue(int(disk))
        gpu = "GPU : pilote à connecter"
        if shutil.which("nvidia-smi"):
            try:
                result = subprocess.check_output(["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"], text=True, timeout=1).strip().splitlines()[0]
                gpu = f"{result} %"
                self.gpu_bar.setValue(max(0, min(100, int(result))))
            except Exception:
                pass
        self.gpu_label.setText(gpu)
        from datetime import datetime
        self.clock.setText(datetime.now().strftime("%d/%m/%Y  •  %H:%M"))

    def launch(self, candidates, label):
        if not launch_first_available(candidates):
            QMessageBox.information(self, label, f"{label} n'est pas installé ou son exécutable n'est pas disponible. Installez-le depuis sa source officielle ou le gestionnaire d'applications.")

    def open_url(self, url):
        from PySide6.QtGui import QDesktopServices
        from PySide6.QtCore import QUrl
        QDesktopServices.openUrl(QUrl(url))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    window = FiveLabHub()
    window.show()
    sys.exit(app.exec())
