#!/usr/bin/python3
"""Read-only FiveLab OS hardware overview for Live sessions."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QGridLayout, QMessageBox, QScrollArea
)

DETECTOR = Path("/usr/share/fivelab-os/autoconfig/detect_hardware.py")
STYLE = r"""
QMainWindow, QWidget#Root { background:#090816; color:#f5f1ff; }
QFrame#Top { background:rgba(30,22,62,0.95); border:1px solid #5b408c; border-radius:18px; }
QLabel { color:#f6f2ff; background:transparent; }
QLabel#Title { font-size:26px; font-weight:800; }
QLabel#Sub { color:#aaa2c3; font-size:12px; }
QFrame#Card { background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #191531,stop:1 #11162d); border:1px solid #4f3c7c; border-radius:16px; }
QLabel#CardTitle { color:#cbb4ff; font-size:14px; font-weight:750; }
QLabel#Value { font-size:16px; font-weight:700; color:#ffffff; }
QLabel#Detail { color:#aaa4c1; font-size:12px; }
QLabel#Safe { color:#baf1d1; background:rgba(31,157,101,0.13); border:1px solid rgba(67,205,145,0.35); border-radius:12px; padding:12px; }
QPushButton { background:#7938d4; color:white; border:1px solid #ad7aff; border-radius:10px; padding:10px 18px; font-weight:700; }
QPushButton:hover { background:#9450ea; }
QScrollArea { border:0; background:transparent; }
"""

def fmt_size(value):
    try:
        return f"{int(value) / (1024 ** 3):.0f} Go"
    except (TypeError, ValueError):
        return "—"


class HardwareWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FiveLab OS — Analyse du matériel")
        self.resize(1060, 760)
        self.setMinimumSize(820, 600)
        self.setStyleSheet(STYLE)
        root = QWidget()
        root.setObjectName("Root")
        main = QVBoxLayout(root)
        main.setContentsMargins(22, 20, 22, 20)
        main.setSpacing(14)

        header = QFrame()
        header.setObjectName("Top")
        h = QHBoxLayout(header)
        h.setContentsMargins(20, 15, 20, 15)
        brand = QLabel("F  FiveLab OS")
        brand.setStyleSheet("font-size:20px;font-weight:850;color:#c79bff;")
        h.addWidget(brand)
        h.addStretch(1)
        self.status = QLabel("Analyse en lecture seule")
        self.status.setStyleSheet("color:#baf1d1;font-weight:700;")
        h.addWidget(self.status)
        self.refresh = QPushButton("Actualiser")
        self.refresh.clicked.connect(self.load)
        h.addWidget(self.refresh)
        main.addWidget(header)

        title = QLabel("Analyse du matériel de cet ordinateur")
        title.setObjectName("Title")
        subtitle = QLabel("Détection réelle du matériel de la machine sur laquelle FiveLab OS a démarré.")
        subtitle.setObjectName("Sub")
        main.addWidget(title)
        main.addWidget(subtitle)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        body = QWidget()
        self.grid = QGridLayout(body)
        self.grid.setSpacing(12)
        self.scroll.setWidget(body)
        main.addWidget(self.scroll, 1)

        safe = QLabel("✓  Lecture seule : cette analyse ne partitionne, ne formate et ne modifie aucun disque.")
        safe.setObjectName("Safe")
        main.addWidget(safe)
        self.setCentralWidget(root)
        self.load()

    def card(self, title, value, detail):
        frame = QFrame()
        frame.setObjectName("Card")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(18, 15, 18, 15)
        label = QLabel(title.upper())
        label.setObjectName("CardTitle")
        val = QLabel(value or "Non détecté")
        val.setObjectName("Value")
        val.setWordWrap(True)
        det = QLabel(detail or "")
        det.setObjectName("Detail")
        det.setWordWrap(True)
        layout.addWidget(label)
        layout.addWidget(val)
        layout.addWidget(det)
        layout.addStretch(1)
        frame.setMinimumHeight(138)
        return frame

    def load(self):
        self.refresh.setEnabled(False)
        self.status.setText("Analyse en cours…")
        try:
            completed = subprocess.run(
                [sys.executable, str(DETECTOR)],
                capture_output=True, text=True, timeout=15, check=True
            )
            data = json.loads(completed.stdout)
            self.render(data)
            self.status.setText("Analyse terminée ✓")
        except Exception as exc:
            self.status.setText("Échec de l'analyse")
            QMessageBox.warning(self, "FiveLab OS", f"Impossible de lire le rapport matériel.\n\n{exc}")
        finally:
            self.refresh.setEnabled(True)

    def render(self, data):
        while self.grid.count():
            item = self.grid.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        cpu = data.get("cpu", {})
        memory = data.get("memory", {})
        board = data.get("motherboard", {})
        gpus = data.get("gpus", [])
        disks = data.get("storage", [])
        touchpads = data.get("touchpads", [])
        system = data.get("system", {})

        gpu_names = [g.get("description") or g.get("vendor", "GPU") for g in gpus]
        gpu_detail = "\n".join(f"{g.get('vendor','?')} · pilote : {g.get('driver','inconnu')}" for g in gpus)
        disk_lines = [f"{d.get('model') or d.get('name','Disque')} · {fmt_size(d.get('size'))}" for d in disks]
        board_name = " ".join(x for x in (board.get("board_vendor"), board.get("board_name")) if x and x != "Unavailable")
        board_detail = " · ".join(x for x in (board.get("board_version"), board.get("system_product")) if x and x != "Unavailable")
        bios = " ".join(x for x in (board.get("bios_vendor"), board.get("bios_version")) if x and x != "Unavailable")

        cards = [
            ("Processeur", cpu.get("model", "Non détecté"), f"{cpu.get('logical_threads','?')} threads logiques · {cpu.get('sockets','?')} socket(s)"),
            ("Mémoire RAM", f"{memory.get('total_gib','?')} Go", "Mémoire détectée par le noyau Linux"),
            ("Carte graphique", "\n".join(gpu_names) or "Aucune carte détectée", gpu_detail or "Contrôleur graphique non identifié"),
            ("Carte mère", board_name or "Données DMI indisponibles", board_detail or "Fabricant et modèle lus depuis SMBIOS/DMI"),
            ("Stockage", "\n".join(disk_lines) or "Aucun disque listé", "Inventaire en lecture seule — aucune partition modifiée"),
            ("Réseau", ", ".join(data.get("network_interfaces", [])) or "Aucune interface listée", "Interfaces réseau détectées"),
            ("Firmware", system.get("firmware", "Inconnu"), f"Noyau : {system.get('kernel','?')} · Architecture : {system.get('architecture','?')}"),
            ("BIOS", bios or "Non renseigné", f"Date : {board.get('bios_date','Unavailable')}"),
            ("Pavé tactile", "\\n".join(t.get("name", "Touchpad") for t in touchpads) or "Non détecté",
             "\\n".join(f"Pilote : {t.get('driver','inconnu')} · Identifiant : {t.get('vendor_id','?')}:{t.get('product_id','?')}" for t in touchpads) or "Vérifie la prise en charge I2C/HID et le firmware si le pavé tactile ne répond pas.")
        ]
        for idx, (title, value, detail) in enumerate(cards):
            self.grid.addWidget(self.card(title, value, detail), idx // 2, idx % 2)
        self.grid.setColumnStretch(0, 1)
        self.grid.setColumnStretch(1, 1)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("FiveLab Hardware")
    app.setStyle("Fusion")
    window = HardwareWindow()
    window.show()
    return app.exec()

if __name__ == "__main__":
    raise SystemExit(main())
