"""Non-invasive Studio Dark UI theme and NLE ergonomics layer for CapCap.

This module enhances CapCap's existing PySide6 MainWindow, PreviewPanel,
EditorTimeline, and Launcher at runtime without modifying any upstream file,
so upstream ``git pull`` updates remain conflict-free.
"""

from __future__ import annotations

import math
import types
from PySide6.QtCore import QEvent, QObject, QPointF, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QAbstractScrollArea,
    QAbstractSpinBox,
    QApplication,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QRadioButton,
    QSizePolicy,
    QSlider,
    QSplitter,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

# ---------------------------------------------------------------------------
# Neutral Pro NLE Studio Dark Stylesheet (CapCut PC / DaVinci / Premiere tone)
# ---------------------------------------------------------------------------
STUDIO_QSS = """
QMainWindow, #centralWidget, #rightPanel {
    background-color: #0e0e11;
    color: #e4e4e7;
    font-family: 'Segoe UI', 'Inter', Arial, sans-serif;
}
QWidget {
    color: #e4e4e7;
    font-family: 'Segoe UI', 'Inter', Arial, sans-serif;
}
#leftPanelArea, #leftPanelContainer {
    background-color: #141418;
    border-right: 1px solid #26262e;
}
QFrame#heroCard, QFrame#statusCard, QFrame#sideInfoCard {
    background-color: #16161b;
    border: 1px solid #272730;
    border-radius: 6px;
}
QFrame#audioSourcePanel {
    background-color: #1a1a20;
    border: 1px solid #2b2b35;
    border-radius: 5px;
}
QLabel#heroTitle {
    font-size: 16px;
    font-weight: 800;
    color: #fafafa;
    letter-spacing: 0.3px;
}
QLabel#statusHeadline {
    font-size: 13px;
    font-weight: 700;
    color: #f4f4f5;
}
QLabel#sectionTitle {
    font-size: 11px;
    font-weight: 700;
    color: #a1a1aa;
    text-transform: uppercase;
    letter-spacing: 0.6px;
}
QLabel#heroBody, QLabel#statusBody, QLabel#helperLabel, QLabel#previewContextLabel {
    color: #a1a1aa;
    font-size: 11px;
}
QLabel#statusPill, QLabel#timingChip {
    background-color: #1d272c;
    color: #67e8f9;
    border: 1px solid #254854;
    border-radius: 4px;
    padding: 2px 8px;
    font-size: 11px;
    font-weight: 600;
}
QLabel#subtitleSummaryBadge {
    background-color: #18292b;
    color: #5eead4;
    border: 1px solid #234c4e;
    border-radius: 4px;
    padding: 2px 8px;
    font-size: 11px;
    font-weight: 700;
}
QLabel#statusChip {
    background-color: #1e1e24;
    color: #d4d4d8;
    border: 1px solid #2e2e38;
    border-radius: 4px;
    padding: 2px 8px;
    font-size: 11px;
    font-weight: 600;
}
QLabel#statusChip[state="ok"] {
    background-color: #13281f;
    color: #86efac;
    border: 1px solid #1f513b;
}
QLabel#statusChip[state="running"] {
    background-color: #2f2511;
    color: #fde047;
    border: 1px solid #6b531b;
}
QPushButton {
    background-color: #222229;
    color: #f4f4f5;
    border: 1px solid #32323d;
    border-radius: 5px;
    padding: 5px 10px;
    font-weight: 600;
    font-size: 11px;
}
QPushButton:hover {
    background-color: #2c2c35;
    border-color: #464655;
}
QPushButton:pressed {
    background-color: #1a1a20;
    border-color: #22d3ee;
}
QPushButton:disabled {
    background-color: #17171c;
    color: #52525b;
    border-color: #23232a;
}
QPushButton#mainActionBtn, QToolButton#mainActionBtn {
    background-color: #06b6d4;
    color: #09090b;
    border: none;
    border-radius: 5px;
    font-size: 12px;
    font-weight: 800;
    padding: 5px 14px;
}
QPushButton#mainActionBtn:hover, QToolButton#mainActionBtn:hover {
    background-color: #22d3ee;
}
QPushButton#mainActionBtn:disabled, QToolButton#mainActionBtn:disabled {
    background-color: #1e293b;
    color: #64748b;
}
QPushButton#secondaryActionBtn {
    background-color: #222229;
    color: #e4e4e7;
    border: 1px solid #343440;
    border-radius: 5px;
    padding: 5px 12px;
    font-size: 11px;
    font-weight: 600;
}
QPushButton#secondaryActionBtn:hover {
    background-color: #2d2d36;
    border-color: #525263;
}
QPushButton#studioAccentBtn {
    background-color: #14b8a6;
    color: #041311;
    border: none;
    border-radius: 5px;
    padding: 5px 14px;
    font-size: 12px;
    font-weight: 800;
}
QPushButton#studioAccentBtn:hover {
    background-color: #2dd4bf;
}
QPushButton#studioQuickBtn {
    background-color: #1e1e25;
    color: #d4d4d8;
    border: 1px solid #30303b;
    border-radius: 5px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 600;
}
QPushButton#studioQuickBtn:hover {
    background-color: #2a2a34;
    border-color: #22d3ee;
    color: #ffffff;
}
QPushButton#studioQuickBtn:checked {
    background-color: #16323a;
    border-color: #22d3ee;
    color: #67e8f9;
}
QPushButton#sidebarCollapseTab, QPushButton#inspectorCollapseTab {
    background-color: #1a1a20;
    color: #71717a;
    border: 1px solid #272730;
    border-radius: 2px;
    font-size: 9px;
    font-weight: 700;
    min-width: 12px;
    max-width: 12px;
}
QPushButton#sidebarCollapseTab:hover, QPushButton#inspectorCollapseTab:hover {
    background-color: #272730;
    color: #22d3ee;
}
QLineEdit, QTextEdit, QPlainTextEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background-color: #121216;
    color: #f4f4f5;
    border: 1px solid #2c2c36;
    border-radius: 4px;
    padding: 4px 7px;
    selection-background-color: #0891b2;
    selection-color: #ffffff;
}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border-color: #22d3ee;
}
QComboBox::drop-down {
    border: none;
    width: 20px;
}
QComboBox QAbstractItemView {
    background-color: #18181e;
    color: #f4f4f5;
    border: 1px solid #32323e;
    selection-background-color: #164e63;
    selection-color: #ffffff;
}
QMenu {
    background-color: #18181e;
    color: #e4e4e7;
    border: 1px solid #32323e;
    border-radius: 5px;
    padding: 4px;
}
QMenu::item {
    padding: 6px 20px 6px 10px;
    border-radius: 4px;
}
QMenu::item:selected {
    background-color: #272732;
    color: #ffffff;
}
QTabWidget::pane {
    border: 1px solid #272730;
    background-color: #141418;
    border-radius: 5px;
}
QTabBar::tab {
    background-color: #1a1a20;
    color: #a1a1aa;
    border: 1px solid #272730;
    padding: 5px 10px;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    margin-right: 2px;
    font-size: 11px;
    font-weight: 600;
}
QTabBar::tab:selected {
    background-color: #23232b;
    color: #22d3ee;
    border-bottom: 2px solid #22d3ee;
}
QSplitter::handle {
    background-color: #1c1c22;
}
QSplitter::handle:hover {
    background-color: #22d3ee;
}
QScrollBar:vertical {
    background: #121216;
    width: 8px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #30303a;
    border-radius: 4px;
    min-height: 24px;
}
QScrollBar::handle:vertical:hover {
    background: #4b4b5a;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QScrollBar:horizontal {
    background: #121216;
    height: 8px;
    margin: 0;
}
QScrollBar::handle:horizontal {
    background: #30303a;
    border-radius: 4px;
    min-width: 24px;
}
QScrollBar::handle:horizontal:hover {
    background: #4b4b5a;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}
QSlider::groove:horizontal {
    height: 4px;
    background: #272732;
    border-radius: 2px;
}
QSlider::sub-page:horizontal {
    background: #22d3ee;
    border-radius: 2px;
}
QSlider::handle:horizontal {
    background: #f4f4f5;
    border: 1px solid #22d3ee;
    width: 12px;
    height: 12px;
    margin: -4px 0;
    border-radius: 6px;
}
QProgressBar {
    background-color: #18181e;
    border: 1px solid #2b2b35;
    border-radius: 4px;
    text-align: center;
    color: #e4e4e7;
    font-size: 10px;
}
QProgressBar::chunk {
    background-color: #06b6d4;
    border-radius: 3px;
}
"""


# ---------------------------------------------------------------------------
# Wheel Guard: require click/focus before mouse wheel changes input values
# ---------------------------------------------------------------------------
class _WheelGuardFilter(QObject):
    """Prevent accidental value changes on hover-scroll; forward wheel to parent scroll area."""

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Wheel:
            owner = None
            if isinstance(watched, (QComboBox, QAbstractSpinBox, QSlider)):
                owner = watched
            elif isinstance(watched, QLineEdit) and isinstance(
                watched.parentWidget(), (QComboBox, QAbstractSpinBox)
            ):
                owner = watched.parentWidget()

            if owner is not None:
                if owner.focusPolicy() == Qt.WheelFocus:
                    owner.setFocusPolicy(Qt.StrongFocus)
                line_edit = owner.lineEdit() if hasattr(owner, "lineEdit") else None
                focused = owner.hasFocus() or (line_edit is not None and line_edit.hasFocus())
                if not focused:
                    event.ignore()
                    parent = owner.parentWidget()
                    while parent is not None:
                        if isinstance(parent, QAbstractScrollArea):
                            QApplication.sendEvent(parent.viewport(), event)
                            break
                        parent = parent.parentWidget()
                    return True
        return False


def install_wheel_guard() -> None:
    app = QApplication.instance()
    if app is None or getattr(app, "_studio_wheel_guard", None) is not None:
        return
    guard = _WheelGuardFilter(app)
    app.installEventFilter(guard)
    app._studio_wheel_guard = guard


# ---------------------------------------------------------------------------
# Click-through 9:16 Safe Zone Guide Overlay (TikTok / Reels / Shorts)
# ---------------------------------------------------------------------------
class SafeZoneOverlay(QWidget):
    """Translucent click-through 9:16 safe-zone guide drawn above the video view."""

    def __init__(self, target_view: QWidget):
        super().__init__(None, Qt.FramelessWindowHint | Qt.Tool | Qt.WindowTransparentForInput)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.setWindowFlag(Qt.WindowDoesNotAcceptFocus, True)
        self._target = target_view
        self._enabled = False
        self._install_watchers()
        self.hide()

    def _install_watchers(self):
        if self._target is not None:
            self._target.installEventFilter(self)
            win = self._target.window()
            if win is not None:
                win.installEventFilter(self)

    def set_enabled(self, enabled: bool):
        self._enabled = bool(enabled)
        self.sync_geometry()

    def sync_geometry(self):
        if not self._enabled or self._target is None or not self._target.isVisible():
            self.hide()
            return
        win = self._target.window()
        if win is None or not win.isVisible() or win.isMinimized():
            self.hide()
            return
        top_left = self._target.mapToGlobal(self._target.rect().topLeft())
        self.setGeometry(top_left.x(), top_left.y(), self._target.width(), self._target.height())
        self.show()
        self.update()

    def eventFilter(self, watched, event):
        etype = event.type()
        if etype in (QEvent.Resize, QEvent.Move, QEvent.Show, QEvent.Hide, QEvent.WindowStateChange):
            QTimer.singleShot(0, self.sync_geometry)
        return False

    def paintEvent(self, _event):
        if not self._enabled:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        w, h = self.width(), self.height()
        if w < 60 or h < 60:
            return

        # Compute centered 9:16 inner frame inside the preview widget
        target_ratio = 9.0 / 16.0
        if (w / float(h)) > target_ratio:
            fh = float(h)
            fw = fh * target_ratio
        else:
            fw = float(w)
            fh = fw / target_ratio
        fx = (w - fw) * 0.5
        fy = (h - fh) * 0.5

        # Subtle danger zones: top 12% (status), bottom 22% (caption/nav), right 16% (action buttons)
        danger = QColor(244, 63, 94, 34)
        painter.fillRect(QRectF(fx, fy, fw, fh * 0.12), danger)
        painter.fillRect(QRectF(fx, fy + fh * 0.78, fw, fh * 0.22), danger)
        painter.fillRect(QRectF(fx + fw * 0.84, fy + fh * 0.12, fw * 0.16, fh * 0.66), danger)

        # Safe-zone dashed border
        safe_rect = QRectF(fx + fw * 0.05, fy + fh * 0.12, fw * 0.79, fh * 0.66)
        painter.setPen(QPen(QColor(34, 211, 238, 175), 1.2, Qt.DashLine))
        painter.drawRect(safe_rect)

        # Center crosshair (very subtle)
        painter.setPen(QPen(QColor(255, 255, 255, 45), 1.0, Qt.DotLine))
        painter.drawLine(QPointF(fx + fw * 0.5, fy), QPointF(fx + fw * 0.5, fy + fh))
        painter.drawLine(QPointF(fx, fy + fh * 0.5), QPointF(fx + fw, fy + fh * 0.5))

        painter.setFont(QFont("Consolas", 8))
        painter.setPen(QColor(103, 232, 249, 210))
        painter.drawText(int(safe_rect.left() + 6), int(safe_rect.top() + 14), "9:16 SAFE ZONE")
        painter.end()


# ---------------------------------------------------------------------------
# Studio Timeline Visual Upgrades (Monospace Ruler + Pro Playhead)
# ---------------------------------------------------------------------------
def _upgrade_timeline_visuals(timeline) -> None:
    if timeline is None or getattr(timeline, "_studio_upgraded", False):
        return
    timeline._studio_upgraded = True
    timeline.setStyleSheet("background-color: #111115; border: none;")

    def _studio_draw_ruler_sticky(self, painter: QPainter, scroll_x: int, view_w: int, scroll_y: int = 0) -> None:
        ruler_y = 0
        painter.fillRect(0, ruler_y, view_w, self.RULER_HEIGHT, QColor("#15151a"))
        painter.setPen(QColor("#2a2a34"))
        painter.drawLine(0, ruler_y + self.RULER_HEIGHT - 1, view_w, ruler_y + self.RULER_HEIGHT - 1)

        font = QFont("Consolas", 8)
        painter.setFont(font)
        major_interval = self._tick_interval()
        pps = max(0.001, self.pixels_per_second)
        if major_interval >= 5 and (major_interval / 5.0) * pps >= 10.0:
            tick_step = major_interval / 5.0
        elif major_interval >= 2 and (major_interval / 2.0) * pps >= 10.0:
            tick_step = major_interval / 2.0
        else:
            tick_step = float(major_interval)

        start_sec = max(0.0, (float(scroll_x) - self.CONTENT_LEFT_PAD - 20.0) / pps)
        t_val = math.floor(start_sec / tick_step) * tick_step
        max_t = self._duration + 5.0

        while t_val <= max_t:
            x = self.CONTENT_LEFT_PAD + int(round(t_val * self.pixels_per_second)) - scroll_x
            if x > view_w + 50:
                break
            if x > -40:
                is_major = abs(round(t_val / major_interval) * major_interval - t_val) < 1e-4
                if is_major:
                    painter.setPen(QColor("#3f3f4e"))
                    painter.drawLine(x, ruler_y + self.RULER_HEIGHT - 10, x, ruler_y + self.RULER_HEIGHT)
                    if t_val >= 3600.0:
                        h = int(t_val // 3600)
                        m = int((t_val % 3600) // 60)
                        s = int(t_val % 60)
                        ts = f"{h}:{m:02d}:{s:02d}"
                    else:
                        ts = f"{int(t_val // 60):02d}:{int(t_val % 60):02d}"
                    painter.setPen(QColor("#8e8ea0"))
                    painter.drawText(int(x) + 4, ruler_y + 15, ts)
                else:
                    painter.setPen(QColor("#262630"))
                    painter.drawLine(x, ruler_y + self.RULER_HEIGHT - 5, x, ruler_y + self.RULER_HEIGHT)
            t_val += tick_step

    def _studio_draw_playhead(self, painter: QPainter, scroll_x: int) -> None:
        x = self.CONTENT_LEFT_PAD + int(self._playhead * self.pixels_per_second) - scroll_x
        view_w = self.viewport().width() if self.viewport() else 0
        if x < -10 or x > view_w + 10:
            return
        scene_h = int(self._scene.height()) if self._scene else 0
        h = max(self.viewport().height() if self.viewport() else 0, scene_h)

        # Subtle glow + sharp 1.5px Studio Cyan playhead stem
        painter.setPen(QPen(QColor(34, 211, 238, 60), 4.0))
        painter.drawLine(int(x), 10, int(x), int(h))
        painter.setPen(QPen(QColor("#22d3ee"), 1.6))
        painter.drawLine(int(x), 0, int(x), int(h))

        # Shield / pentagon handle on the ruler
        painter.setBrush(QColor("#22d3ee"))
        painter.setPen(QPen(QColor("#09090b"), 0.8))
        painter.drawPolygon([
            QPointF(x - 6, 1),
            QPointF(x + 6, 1),
            QPointF(x + 6, 9),
            QPointF(x, 15),
            QPointF(x - 6, 9),
        ])

    timeline._draw_ruler_sticky = types.MethodType(_studio_draw_ruler_sticky, timeline)
    timeline._draw_playhead = types.MethodType(_studio_draw_playhead, timeline)
    timeline.viewport().update()


# ---------------------------------------------------------------------------
# CapCut-Style Left Navigation Rail + Compact Top Stage Strip
# ---------------------------------------------------------------------------
def _apply_capcut_left_tabs(win) -> None:
    """Convert the 2x4 workflow button grid into a CapCut-style Left Icon Rail."""
    sidebar_wrapper = getattr(win, "sidebar_wrapper", None)
    tab_buttons = getattr(win, "workflow_tab_buttons", None)
    if sidebar_wrapper is None or not isinstance(tab_buttons, dict) or not tab_buttons:
        return
    wrapper_layout = sidebar_wrapper.layout()
    if wrapper_layout is None:
        return

    # Find the old 2x4 tab_bar container (parent of the media button) and hide it
    sample_btn = next(iter(tab_buttons.values()))
    old_tab_bar = sample_btn.parentWidget() if sample_btn is not None else None

    rail = QFrame()
    rail.setObjectName("studioLeftRail")
    rail.setFixedWidth(76)
    rail.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)
    rail.setStyleSheet(
        "QFrame#studioLeftRail { background-color: #101014; border-right: 1px solid #26262e; }"
    )
    rail_layout = QVBoxLayout(rail)
    rail_layout.setContentsMargins(4, 8, 4, 8)
    rail_layout.setSpacing(4)

    rail_btn_qss = """
        QPushButton {
            background-color: transparent;
            color: #9ca3af;
            border: none;
            border-left: 3px solid transparent;
            border-radius: 6px;
            padding: 5px 2px;
            font-size: 9.5px;
            font-weight: 600;
            text-align: center;
        }
        QPushButton:hover {
            background-color: #1b1b22;
            color: #f4f4f5;
        }
        QPushButton:checked {
            background-color: #18272d;
            color: #22d3ee;
            border-left: 3px solid #22d3ee;
            font-weight: 700;
        }
        QPushButton:disabled {
            color: #4b5563;
            background-color: transparent;
        }
    """

    tab_specs = [
        ("media", "🎬\nMedia", "Video & Đầu ra"),
        ("audio", "🎵\nÂm thanh", "Âm thanh & Nhạc nền"),
        ("language", "🌐\nPhụ đề", "Tạo phụ đề & Dịch AI"),
        ("voice", "🎙\nLồng tiếng", "Giọng đọc & TTS"),
        ("style", "Aa\nKiểu chữ", "Font, màu & hiệu ứng phụ đề"),
        ("layout", "⬜\nKhung", "Tỷ lệ & căn khung hình"),
        ("advanced", "⚙\nNâng cao", "Log & cài đặt nâng cao"),
    ]

    def _expand_if_collapsed(checked: bool):
        if checked:
            scroll = getattr(win, "left_panel_scroll_area", None)
            if scroll is not None and not scroll.isVisible() and hasattr(win, "toggle_sidebar_panel"):
                win.toggle_sidebar_panel()

    for key, label, tip in tab_specs:
        btn = tab_buttons.get(key)
        if btn is None:
            continue
        btn.setParent(rail)
        btn.setText(label)
        btn.setToolTip(tip)
        btn.setFixedHeight(48)
        btn.setMinimumWidth(0)
        btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        btn.setStyleSheet(rail_btn_qss)
        btn.toggled.connect(_expand_if_collapsed)
        rail_layout.addWidget(btn)

    rail_layout.addStretch(1)

    show_progress_btn = getattr(win, "show_progress_btn", None)
    if show_progress_btn is not None:
        show_progress_btn.setParent(rail)
        show_progress_btn.setText("⏳\nTiến độ")
        show_progress_btn.setFixedHeight(44)
        show_progress_btn.setStyleSheet(rail_btn_qss)
        rail_layout.addWidget(show_progress_btn)

    if old_tab_bar is not None and old_tab_bar is not rail:
        old_tab_bar.hide()
        old_tab_bar.setMaximumHeight(0)

    wrapper_layout.insertWidget(0, rail)
    win.studio_left_rail = rail

    # Compact the vertical 5-row stage status box into a 2-row 3+2 compact chip grid
    # so Vietnamese status strings never clip horizontally.
    stage_badges = getattr(win, "workflow_stage_badges", None)
    stage_labels = getattr(win, "workflow_stage_labels", None)
    if isinstance(stage_badges, dict) and stage_badges:
        first_badge = next(iter(stage_badges.values()))
        stage_box = first_badge.parentWidget() if first_badge is not None else None
        if stage_box is not None and stage_box.layout() is not None:
            old_layout = stage_box.layout()
            chips_host = QWidget(stage_box)
            chips_grid = QGridLayout(chips_host)
            chips_grid.setContentsMargins(2, 2, 2, 2)
            chips_grid.setHorizontalSpacing(8)
            chips_grid.setVerticalSpacing(3)
            positions = [
                ("prepare", "Chuẩn bị", 0, 0),
                ("transcript", "Phụ đề", 0, 1),
                ("translate", "Dịch", 1, 0),
                ("tts", "Giọng đọc", 1, 1),
                ("export", "Xuất", 2, 0),
            ]
            chips_grid.setColumnStretch(0, 1)
            chips_grid.setColumnStretch(1, 1)
            for key, short_txt, r, c in positions:
                cell = QWidget(chips_host)
                cell.setMinimumWidth(0)
                cell_l = QHBoxLayout(cell)
                cell_l.setContentsMargins(0, 0, 0, 0)
                cell_l.setSpacing(4)
                lbl = stage_labels.get(key) if isinstance(stage_labels, dict) else None
                st = stage_badges.get(key)
                if lbl is not None:
                    lbl.setText(f"{short_txt}:")
                    lbl.setMinimumWidth(0)
                    lbl.setStyleSheet("font-size: 10px; color: #9ca3af; font-weight: 600;")
                    cell_l.addWidget(lbl)
                if st is not None:
                    st.setMinimumWidth(0)
                    st.setStyleSheet("font-size: 10px; color: #67e8f9; font-weight: 700;")
                    cell_l.addWidget(st, 1)
                chips_grid.addWidget(cell, r, c)
            while old_layout.count():
                item = old_layout.takeAt(0)
                if item.layout() is not None:
                    while item.layout().count():
                        item.layout().takeAt(0)
            old_layout.setContentsMargins(6, 4, 6, 4)
            old_layout.setSpacing(2)
            old_layout.addWidget(chips_host)

    # Tighten left_panel_container margins and flatten all nested cards & dropdowns
    left_container = getattr(win, "left_panel_container", None)
    if left_container is not None and left_container.layout() is not None:
        left_container.layout().setContentsMargins(8, 6, 8, 8)
        left_container.layout().setSpacing(6)
        left_container.setMinimumWidth(0)
        _flatten_left_panel_cards(win, left_container)


def _flatten_left_panel_cards(win, left_container: QWidget) -> None:
    """Remove nested card borders and expand all collapsible dropdowns in the left tabs."""
    stage_badges = getattr(win, "workflow_stage_badges", None)
    stage_box = None
    if isinstance(stage_badges, dict) and stage_badges:
        first_badge = next(iter(stage_badges.values()))
        stage_box = first_badge.parentWidget() if first_badge is not None else None

    # 1. Expand all collapsible sections and convert ▼/▶ toggle buttons into flat section headers
    for btn in left_container.findChildren(QToolButton):
        if btn is getattr(win, "toggle_advanced_btn", None):
            continue
        txt = (btn.text() or "").strip()
        if btn.isCheckable() or txt.startswith(("▼", "▶")):
            if btn.isCheckable() and not btn.isChecked():
                btn.setChecked(True)
            clean_title = txt.lstrip("▼▶ ").strip()
            parent = btn.parentWidget()
            if parent is not None:
                for child in parent.findChildren(QWidget, options=Qt.FindDirectChildrenOnly):
                    if child is not btn:
                        child.setVisible(True)
                        child.setMaximumHeight(16777215)
            btn.setCheckable(False)
            btn.setText(clean_title)
            btn.setStyleSheet(
                "QToolButton { background: transparent; color: #22d3ee; font-size: 11px; "
                "font-weight: 700; text-transform: uppercase; letter-spacing: 0.6px; "
                "border: none; border-bottom: 1px solid #26262e; padding: 6px 0 4px 0; "
                "text-align: left; }"
            )

    # 2. Flatten nested statusCard frames; keep only Preset Cards and stage_box styled
    for card in left_container.findChildren(QFrame):
        if card.objectName() != "statusCard":
            continue
        if card is stage_box:
            card.setStyleSheet(
                "QFrame#statusCard { background-color: #18181e; border: 1px solid #282832; border-radius: 5px; }"
            )
            continue
        has_preset_radio = bool(card.findChildren(QRadioButton, options=Qt.FindDirectChildrenOnly))
        if has_preset_radio:
            card.setStyleSheet(
                "QFrame#statusCard { background-color: #1a1a21; border: 1px solid #2e2e3a; border-radius: 6px; }"
                "QFrame#statusCard:hover { border-color: #22d3ee; }"
            )
            continue
        # Otherwise it's a nested structural wrapper card -> flatten it completely
        card.setStyleSheet("QFrame#statusCard { background-color: transparent; border: none; border-radius: 0px; }")
        if card.layout() is not None:
            card.layout().setContentsMargins(0, 2, 0, 2)
            card.layout().setSpacing(6)


# ---------------------------------------------------------------------------
# Main Studio UI Applicator (Non-invasive runtime restyle & ergonomics)
# ---------------------------------------------------------------------------
def apply_studio_ui(win) -> None:
    """Apply Studio Dark theme, slim topbar, resizable sidebar, and NLE controls to ``win``."""
    install_wheel_guard()
    if win is None or getattr(win, "_studio_ui_applied", False):
        return
    win._studio_ui_applied = True

    # 1. Global Neutral Studio Dark Stylesheet & StrongFocus for all wheel inputs
    win.setStyleSheet(STUDIO_QSS)
    for cls in (QComboBox, QAbstractSpinBox, QSlider):
        for w in win.findChildren(cls):
            if w.focusPolicy() == Qt.WheelFocus:
                w.setFocusPolicy(Qt.StrongFocus)

    # 2. Tighter docked workspace spacing (6px instead of 15px web-card padding)
    root_layout = getattr(win, "root_layout", None)
    if root_layout is not None:
        root_layout.setContentsMargins(6, 6, 6, 6)
        root_layout.setSpacing(6)

    # 3. Slim Studio Header Bar (44-46px) + Quick Layout & Settings buttons
    header_bar = getattr(win, "header_bar", None)
    header_layout = getattr(win, "header_layout", None)
    if header_bar is not None and header_layout is not None:
        header_bar.setStyleSheet(
            "QFrame#statusCard { background-color: #141418; border: 1px solid #26262e; border-radius: 5px; }"
        )
        header_layout.setContentsMargins(12, 6, 12, 6)
        header_layout.setSpacing(8)

        brand = getattr(win, "header_brand_label", None)
        if brand is not None:
            brand.setText("CapCap")
            brand.setStyleSheet("color: #ffffff; font-size: 15px; font-weight: 800;")
            badge = QLabel("STUDIO")
            badge.setStyleSheet(
                "background-color: #133038; color: #22d3ee; border: 1px solid #1e5463; "
                "border-radius: 3px; padding: 1px 6px; font-size: 9px; font-weight: 800; letter-spacing: 0.8px;"
            )
            idx = header_layout.indexOf(brand)
            if idx >= 0:
                header_layout.insertWidget(idx + 1, badge)

        for btn_name, min_w in (
            ("run_all_btn", 110),
            ("export_btn", 110),
            ("preview_5s_btn", 105),
            ("more_actions_btn", 78),
        ):
            btn = getattr(win, btn_name, None)
            if btn is not None:
                btn.setMinimumHeight(30)
                btn.setMaximumHeight(32)
                btn.setMinimumWidth(min_w)

        export_btn = getattr(win, "export_btn", None)
        if export_btn is not None:
            export_btn.setObjectName("studioAccentBtn")
            export_btn.style().unpolish(export_btn)
            export_btn.style().polish(export_btn)

        # Add quick Layout toggle (16:9 / 9:16) & Settings button directly on the topbar
        more_btn = getattr(win, "more_actions_btn", None)
        insert_at = header_layout.indexOf(more_btn) if more_btn is not None else header_layout.count()

        if hasattr(win, "toggle_workspace_layout_mode"):
            layout_btn = QPushButton("Bố cục 9:16")
            layout_btn.setObjectName("studioQuickBtn")
            layout_btn.setCheckable(True)
            layout_btn.setMinimumHeight(30)
            layout_btn.setToolTip("Chuyển nhanh giữa giao diện Ngang (16:9) và Dọc (9:16)")

            def _sync_layout_btn():
                is_portrait = getattr(win, "_workspace_layout_mode", "landscape") == "portrait"
                layout_btn.blockSignals(True)
                layout_btn.setChecked(is_portrait)
                layout_btn.setText("Bố cục 16:9" if is_portrait else "Bố cục 9:16")
                layout_btn.blockSignals(False)

            def _toggle_layout():
                win.toggle_workspace_layout_mode()
                QTimer.singleShot(80, _sync_layout_btn)
                QTimer.singleShot(220, _sync_layout_btn)

            layout_btn.clicked.connect(_toggle_layout)
            header_layout.insertWidget(insert_at, layout_btn)
            win.studio_layout_toggle_btn = layout_btn
            win._studio_sync_layout_btn = _sync_layout_btn
            _sync_layout_btn()
            insert_at += 1

        if hasattr(win, "open_model_settings_dialog"):
            settings_btn = QPushButton("⚙ Cài đặt")
            settings_btn.setObjectName("studioQuickBtn")
            settings_btn.setMinimumHeight(30)
            settings_btn.setToolTip("Mở cài đặt AI / Model / API")
            settings_btn.clicked.connect(win.open_model_settings_dialog)
            header_layout.insertWidget(insert_at, settings_btn)
            win.studio_settings_btn = settings_btn

    # 4. CapCut Left Icon Rail + Full-Width Bottom Timeline + 3-Column Top Workspace
    _apply_capcut_left_tabs(win)
    content_layout = getattr(win, "content_layout", None)
    sidebar_wrapper = getattr(win, "sidebar_wrapper", None)
    left_scroll = getattr(win, "left_panel_scroll_area", None)
    right_panel = getattr(win, "right_panel", None)
    timeline_card = getattr(win, "timeline_card", None)
    pt_splitter = getattr(win, "preview_timeline_splitter", None)
    workspace_row = getattr(win, "preview_workspace_layout", None)
    preview_card = getattr(win, "preview_card", None)
    inspector_shell = getattr(win, "subtitle_inspector_shell", None)

    def _enforce_center_preview_order():
        mode = getattr(win, "_workspace_layout_mode", "landscape")
        v_toolbar = getattr(win, "vertical_layer_toolbar", None)
        p_preview_layout = getattr(win, "portrait_preview_layout", None)
        p_top_layout = getattr(win, "portrait_top_deck_layout", None)
        if mode == "portrait":
            p_splitter = getattr(win, "portrait_workspace_splitter", None)
            p_preview = getattr(win, "portrait_preview_widget", None)
            pt_split = getattr(win, "preview_timeline_splitter", None)
            if v_toolbar is not None and p_preview_layout is not None:
                if p_top_layout is not None:
                    p_top_layout.removeWidget(v_toolbar)
                if p_preview_layout.indexOf(v_toolbar) < 0:
                    p_preview_layout.addWidget(v_toolbar)
                v_toolbar.show()
            if p_splitter is not None and p_preview is not None and pt_split is not None:
                if p_splitter.indexOf(p_preview) != 0:
                    p_splitter.insertWidget(0, p_preview)
                p_splitter.setStretchFactor(0, 1)
                p_splitter.setStretchFactor(1, 1)
                avail_w = sum(p_splitter.sizes()) or p_splitter.width()
                if avail_w > 0:
                    preview_w = min(560, max(420, int(round(avail_w * 0.50))))
                    p_splitter.setSizes([preview_w, max(280, avail_w - preview_w)])
        else:
            if v_toolbar is not None and p_preview_layout is not None:
                p_preview_layout.removeWidget(v_toolbar)
                v_toolbar.hide()
            if preview_card is not None:
                preview_card.setMinimumWidth(0)
                preview_card.setMaximumWidth(16777215)
                preview_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            if workspace_row is not None and preview_card is not None and inspector_shell is not None:
                workspace_row.setSpacing(6)
                workspace_row.setStretchFactor(preview_card, 3)
                workspace_row.setStretchFactor(inspector_shell, 1)
            reapply_fn = getattr(win, "_studio_reapply_margins", None)
            if callable(reapply_fn):
                reapply_fn()

    _enforce_center_preview_order()

    orig_apply_mode = getattr(win, "_apply_workspace_layout_mode", None)
    orig_set_mode = getattr(win, "set_workspace_layout_mode", None)
    if callable(orig_apply_mode):
        def _studio_apply_mode(mode: str):
            orig_apply_mode(mode)
            _enforce_center_preview_order()
        win._apply_workspace_layout_mode = _studio_apply_mode
    if callable(orig_set_mode):
        def _studio_set_mode(mode: str):
            orig_set_mode(mode)
            _enforce_center_preview_order()
        win.set_workspace_layout_mode = _studio_set_mode

    if hasattr(win, "inspector_stack") and win.inspector_stack is not None:
        win.inspector_stack.setStyleSheet(
            "QScrollArea#inspectorCardScroll { background: transparent; border: none; }"
            "QScrollBar:vertical { border: none; background: #121216; width: 8px; margin: 0; }"
            "QScrollBar::handle:vertical { background: #30303a; min-height: 24px; border-radius: 4px; }"
            "QScrollBar::handle:vertical:hover { background: #4b4b5a; }"
            "QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }"
        )

    if content_layout is not None and sidebar_wrapper is not None and right_panel is not None:
        content_layout.setSpacing(6)

        def _reapply_studio_sidebar_and_margins():
            if root_layout is not None:
                root_layout.setContentsMargins(6, 6, 6, 6)
                root_layout.setSpacing(6)
            if header_layout is not None:
                header_layout.setContentsMargins(12, 6, 12, 6)
                header_layout.setSpacing(8)
            if left_scroll is not None:
                left_scroll.setMinimumWidth(300)
                left_scroll.setMaximumWidth(16777215)
                left_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
                left_scroll.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            lc = getattr(win, "left_panel_container", None)
            if lc is not None and left_scroll is not None:
                vw = max(0, left_scroll.viewport().width())
                if vw > 0:
                    lc.setMinimumWidth(0)
                    lc.setMaximumWidth(max(260, vw - 10))
            if left_scroll is not None and not left_scroll.isVisible():
                sidebar_wrapper.setMinimumWidth(88)
                sidebar_wrapper.setMaximumWidth(88)
            else:
                sidebar_wrapper.setMinimumWidth(390)
                sidebar_wrapper.setMaximumWidth(620)
                sidebar_wrapper.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)

            # In landscape mode, keep Inspector compact (<= 360px) so Center Preview
            # stays wide and genuinely horizontal instead of getting squeezed into a vertical box.
            if (
                getattr(win, "_workspace_layout_mode", "landscape") == "landscape"
                and inspector_shell is not None
                and not bool(getattr(win, "_inspector_collapsed", False))
            ):
                win_w = win.width() if hasattr(win, "width") else 1440
                insp_w = 330 if win_w < 1500 else 365
                inspector_shell.setMinimumWidth(insp_w)
                inspector_shell.setMaximumWidth(insp_w)
            if callable(getattr(win, "_studio_sync_layout_btn", None)):
                win._studio_sync_layout_btn()

        win._studio_reapply_margins = _reapply_studio_sidebar_and_margins
        _reapply_studio_sidebar_and_margins()

        # Override responsive layout & width sync so main_window.py never re-locks
        # left_panel_scroll_area to a narrow fixed width (320px) or bloats inspector.
        orig_prepare_resp = getattr(win, "prepare_responsive_layout", None)
        if callable(orig_prepare_resp):
            def _studio_prepare_responsive(*args, **kwargs):
                res = orig_prepare_resp(*args, **kwargs)
                _reapply_studio_sidebar_and_margins()
                return res
            win.prepare_responsive_layout = _studio_prepare_responsive

        orig_apply_resp = getattr(win, "apply_responsive_layout", None)
        if callable(orig_apply_resp):
            def _studio_apply_responsive(*args, **kwargs):
                res = orig_apply_resp(*args, **kwargs)
                _reapply_studio_sidebar_and_margins()
                return res
            win.apply_responsive_layout = _studio_apply_responsive

        orig_sync_insp = getattr(win, "_sync_subtitle_inspector_shell_width", None)
        if callable(orig_sync_insp):
            def _studio_sync_insp(visible=None):
                res = orig_sync_insp(visible)
                _reapply_studio_sidebar_and_margins()
                return res
            win._sync_subtitle_inspector_shell_width = _studio_sync_insp

        def _studio_sync_container_width():
            lc = getattr(win, "left_panel_container", None)
            if left_scroll is None or lc is None:
                return
            vw = max(0, left_scroll.viewport().width())
            if vw > 0:
                lc.setMinimumWidth(0)
                lc.setMaximumWidth(max(260, vw - 10))

        win.sync_left_panel_container_width = _studio_sync_container_width
        QTimer.singleShot(50, _reapply_studio_sidebar_and_margins)
        QTimer.singleShot(250, _reapply_studio_sidebar_and_margins)

        main_h_splitter = QSplitter(Qt.Horizontal)
        main_h_splitter.setObjectName("studioMainSplitter")
        main_h_splitter.setChildrenCollapsible(False)
        main_h_splitter.setOpaqueResize(True)
        main_h_splitter.setHandleWidth(5)
        content_layout.removeWidget(sidebar_wrapper)
        content_layout.removeWidget(right_panel)
        main_h_splitter.addWidget(sidebar_wrapper)
        main_h_splitter.addWidget(right_panel)
        main_h_splitter.setStretchFactor(0, 0)
        main_h_splitter.setStretchFactor(1, 1)
        main_h_splitter.setSizes([450, 1000])
        content_layout.addWidget(main_h_splitter, 1)
        win.studio_main_splitter = main_h_splitter

        # Make collapsing/expanding the left sidebar actually push Preview over!
        orig_toggle_sidebar = getattr(win, "toggle_sidebar_panel", None)
        win._studio_expanded_sb_w = 450

        def _studio_toggle_sidebar():
            if callable(orig_toggle_sidebar):
                sizes = main_h_splitter.sizes()
                if left_scroll is not None and left_scroll.isVisible() and len(sizes) == 2 and sizes[0] > 140:
                    win._studio_expanded_sb_w = sizes[0]
                orig_toggle_sidebar()
                now_visible = left_scroll.isVisible() if left_scroll is not None else True
                total_w = sum(main_h_splitter.sizes()) or main_h_splitter.width()
                if now_visible:
                    sidebar_wrapper.setMinimumWidth(420)
                    sidebar_wrapper.setMaximumWidth(660)
                    target_w = max(430, min(580, int(getattr(win, "_studio_expanded_sb_w", 455) or 455)))
                    if total_w > target_w:
                        main_h_splitter.setSizes([target_w, total_w - target_w])
                else:
                    # Keep only the 76px icon rail + 12px collapse tab = 88px
                    collapsed_w = 88
                    sidebar_wrapper.setMinimumWidth(collapsed_w)
                    sidebar_wrapper.setMaximumWidth(collapsed_w)
                    if total_w > collapsed_w:
                        main_h_splitter.setSizes([collapsed_w, total_w - collapsed_w])

        if callable(orig_toggle_sidebar):
            win.toggle_sidebar_panel = _studio_toggle_sidebar
            collapse_tab = getattr(win, "sidebar_collapse_tab", None)
            if collapse_tab is not None:
                try:
                    collapse_tab.clicked.disconnect()
                except Exception:
                    pass
                collapse_tab.clicked.connect(win.toggle_sidebar_panel)

        # Move timeline_card out of preview_timeline_splitter into a full-width
        # bottom pane so the Timeline spans 100% of the window width.
        if (
            root_layout is not None
            and timeline_card is not None
            and pt_splitter is not None
        ):
            # Keep a zero-height hidden placeholder at index 1 of preview_timeline_splitter
            # so upstream layout-mode switching (portrait/landscape) never breaks.
            placeholder = QWidget()
            placeholder.setFixedHeight(0)
            placeholder.hide()
            pt_splitter.replaceWidget(1, placeholder)
            pt_splitter.setHandleWidth(0)

            top_deck_host = QWidget()
            top_deck_host.setObjectName("studioTopDeckHost")
            top_deck_layout = QHBoxLayout(top_deck_host)
            top_deck_layout.setContentsMargins(0, 0, 0, 0)
            top_deck_layout.setSpacing(0)
            content_layout.removeWidget(main_h_splitter)
            root_layout.removeItem(content_layout)
            top_deck_layout.addWidget(main_h_splitter, 1)

            root_v_splitter = QSplitter(Qt.Vertical)
            root_v_splitter.setObjectName("studioRootVSplitter")
            root_v_splitter.setChildrenCollapsible(False)
            root_v_splitter.setOpaqueResize(True)
            root_v_splitter.setHandleWidth(6)

            timeline_card.setMinimumHeight(230)
            win._responsive_timeline_minimum_height = 230
            if preview_card is not None:
                preview_card.setMinimumHeight(220)
            if hasattr(win, "video_view") and win.video_view is not None:
                win.video_view.setMinimumHeight(180)
            if getattr(win, "preview_workspace_widget", None) is not None:
                win.preview_workspace_widget.setMinimumHeight(260)

            root_v_splitter.addWidget(top_deck_host)
            root_v_splitter.addWidget(timeline_card)
            root_v_splitter.setStretchFactor(0, 58)
            root_v_splitter.setStretchFactor(1, 42)
            root_layout.addWidget(root_v_splitter, 1)
            win.studio_root_vsplitter = root_v_splitter

            orig_set_sizes = getattr(win, "_set_default_preview_timeline_sizes", None)

            def _studio_set_default_sizes():
                if callable(orig_set_sizes):
                    try:
                        orig_set_sizes()
                    except Exception:
                        pass
                avail_h = sum(root_v_splitter.sizes()) or root_v_splitter.height()
                if avail_h > 0:
                    tl_h = max(250, min(int(round(avail_h * 0.40)), avail_h - 300))
                    top_h = max(280, avail_h - tl_h)
                    root_v_splitter.setSizes([top_h, tl_h])
                avail_w = sum(main_h_splitter.sizes()) or main_h_splitter.width()
                if avail_w > 0:
                    if left_scroll is not None and not left_scroll.isVisible():
                        main_h_splitter.setSizes([88, max(400, avail_w - 88)])
                    else:
                        sb_w = max(395, min(425, int(round(avail_w * 0.27))))
                        main_h_splitter.setSizes([sb_w, max(400, avail_w - sb_w)])

            win._set_default_preview_timeline_sizes = _studio_set_default_sizes
            QTimer.singleShot(0, _studio_set_default_sizes)

    # 5. Clean NLE Transport Bar + Frame-Step (±1f) + Safe Zone 9:16 Guide
    time_label = getattr(win, "time_label", None)
    if time_label is not None:
        time_label.setStyleSheet(
            "font-family: 'Consolas', 'JetBrains Mono', monospace; font-size: 12px; "
            "font-weight: 700; color: #e4e4e7; background: #1c1c22; "
            "border: 1px solid #2e2e38; border-radius: 4px; padding: 3px 10px; min-width: 112px;"
        )
        time_label.setAlignment(Qt.AlignCenter)

    # Unify clashing layer buttons into sleek neutral studio pills
    layer_btn_specs = [
        ("blur_add_btn", "#f59e0b", 46),
        ("add_logo_btn", "#2dd4bf", 46),
        ("add_mask_btn", "#fb923c", 46),
        ("add_text_btn", "#c084fc", 44),
        ("add_background_btn", "#60a5fa", 74),
        ("ocr_translator_btn", "#a78bfa", 86),
    ]
    for btn_name, dot_color, width in layer_btn_specs:
        btn = getattr(win, btn_name, None)
        if btn is not None:
            btn.setFixedSize(width, 28)
            btn.setStyleSheet(
                f"QPushButton {{ background: #1e1e25; color: #e4e4e7; border: 1px solid #30303b; "
                f"border-bottom: 2px solid {dot_color}; border-radius: 4px; font-weight: 600; "
                f"font-size: 11px; padding: 0 5px; }}"
                f"QPushButton:hover {{ background: #2a2a34; border-color: {dot_color}; color: #ffffff; }}"
                f"QPushButton:checked {{ background: #222938; border-color: {dot_color}; color: #ffffff; }}"
                f"QPushButton:disabled {{ background: #15151a; color: #52525b; border-color: #23232a; border-bottom-color: #23232a; }}"
            )

    for icon_btn_name in ("play_btn", "stop_btn", "preview_btn"):
        btn = getattr(win, icon_btn_name, None)
        if btn is not None:
            btn.setFixedSize(32, 30)

    # Inject Frame-Step (◀1f / 1f▶) and Safe-Zone 9:16 Guide into preview transport bar
    preview_card = getattr(win, "preview_card", None)
    video_view = getattr(win, "video_view", None)
    if preview_card is not None and preview_card.layout() is not None:
        p_layout = preview_card.layout()
        p_layout.setContentsMargins(8, 8, 8, 8)
        p_layout.setSpacing(6)
        last_item = p_layout.itemAt(p_layout.count() - 1)
        transport_row = last_item.layout() if last_item is not None else None
        if isinstance(transport_row, QHBoxLayout):
            def _step_ms(delta_ms: int):
                try:
                    cur_ms = int(round(float(getattr(win.timeline, "_playhead", 0.0)) * 1000.0))
                    win.set_position(max(0, cur_ms + delta_ms), exact=True)
                except Exception:
                    pass

            step_back = QPushButton("◀1f")
            step_back.setObjectName("studioQuickBtn")
            step_back.setFixedSize(38, 28)
            step_back.setToolTip("Lùi 1 khung hình (-40ms)")
            step_back.clicked.connect(lambda: _step_ms(-40))

            step_fwd = QPushButton("1f▶")
            step_fwd.setObjectName("studioQuickBtn")
            step_fwd.setFixedSize(38, 28)
            step_fwd.setToolTip("Tiến 1 khung hình (+40ms)")
            step_fwd.clicked.connect(lambda: _step_ms(40))

            transport_row.insertWidget(1, step_back)
            transport_row.insertWidget(2, step_fwd)
            win.studio_step_back_btn = step_back
            win.studio_step_fwd_btn = step_fwd

            if video_view is not None:
                safe_overlay = SafeZoneOverlay(video_view)
                win.studio_safe_zone_overlay = safe_overlay
                safe_btn = QPushButton("Safe 9:16")
                safe_btn.setObjectName("studioQuickBtn")
                safe_btn.setCheckable(True)
                safe_btn.setFixedHeight(28)
                safe_btn.setToolTip("Bật/tắt khung an toàn TikTok / Reels / Shorts (9:16)")
                safe_btn.toggled.connect(safe_overlay.set_enabled)
                transport_row.insertWidget(max(0, transport_row.count() - 1), safe_btn)
                win.studio_safe_zone_btn = safe_btn

    # 6. Studio Timeline Toolbar + Smooth Zoom Slider + Ruler/Playhead upgrade
    timeline = getattr(win, "timeline", None)
    _upgrade_timeline_visuals(timeline)

    compact_tl_btns = (
        "timeline_undo_btn",
        "timeline_redo_btn",
        "timeline_split_btn",
        "timeline_delete_btn",
        "timeline_selection_mode_btn",
        "timeline_clear_selection_btn",
        "timeline_alt_transcribe_btn",
        "timeline_extend_range_btn",
        "timeline_layers_btn",
        "add_layer_btn",
        "timeline_zoom_out_btn",
        "timeline_zoom_in_btn",
        "timeline_zoom_reset_btn",
    )
    for name in compact_tl_btns:
        btn = getattr(win, name, None)
        if btn is not None:
            btn.setFixedHeight(26)
            btn.setStyleSheet(
                "QPushButton { background: #1e1e25; color: #e4e4e7; border: 1px solid #30303b; "
                "border-radius: 4px; padding: 2px 7px; font-weight: 600; font-size: 11px; }"
                "QPushButton:hover { background: #2a2a34; border-color: #22d3ee; color: #ffffff; }"
                "QPushButton:checked { background: #16323a; border-color: #22d3ee; color: #67e8f9; }"
                "QPushButton:disabled { background: #15151a; color: #52525b; border-color: #23232a; }"
            )

    # Insert a smooth Studio Zoom Slider right between '-' and '+'
    zoom_in_btn = getattr(win, "timeline_zoom_in_btn", None)
    if timeline is not None and zoom_in_btn is not None:
        parent_w = zoom_in_btn.parentWidget()
        if parent_w is not None and parent_w.layout() is not None:
            zoom_slider = QSlider(Qt.Horizontal)
            zoom_slider.setRange(30, 500)
            zoom_slider.setValue(max(30, min(500, timeline.zoom_percent())))
            zoom_slider.setFixedWidth(92)
            zoom_slider.setToolTip("Kéo để phóng to / thu nhỏ Timeline")

            def _on_slider_zoom(val: int):
                target_pps = max(
                    timeline._effective_min_pps(),
                    min(float(timeline.MAX_PPS), (val / 100.0) * float(timeline.DEFAULT_PPS)),
                )
                timeline.pixels_per_second = round(target_pps, 4) if target_pps < 1.0 else int(round(target_pps))
                timeline._redraw()
                if hasattr(win, "timeline_zoom_label"):
                    win.timeline_zoom_label.setText(f"{timeline.zoom_percent()}%")

            def _sync_slider_from_timeline(pct: int):
                zoom_slider.blockSignals(True)
                zoom_slider.setValue(max(30, min(500, int(pct))))
                zoom_slider.blockSignals(False)

            zoom_slider.valueChanged.connect(_on_slider_zoom)
            timeline.zoomChanged.connect(_sync_slider_from_timeline)
            win.studio_zoom_slider = zoom_slider

            # Find the layout holding timeline_zoom_in_btn
            def _insert_before_widget(layout, target_w, new_w) -> bool:
                for i in range(layout.count()):
                    item = layout.itemAt(i)
                    if item.widget() is target_w:
                        layout.insertWidget(i, new_w)
                        return True
                    sub = item.layout()
                    if sub is not None and _insert_before_widget(sub, target_w, new_w):
                        return True
                return False

            _insert_before_widget(parent_w.layout(), zoom_in_btn, zoom_slider)

    # Track labels bar neutral dark polish
    track_label_bar = getattr(win, "track_label_bar", None)
    if track_label_bar is not None:
        track_label_bar.setStyleSheet("background-color: #141418; border-right: 1px solid #26262e;")

    # Keep title reflecting Studio mode
    try:
        cur_title = win.windowTitle() or "CapCap"
        if "Studio" not in cur_title:
            win.setWindowTitle(f"{cur_title} — Studio UI")
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Runtime Hook Installer (Zero modification to existing CapCap files)
# ---------------------------------------------------------------------------
def install_studio_hooks() -> None:
    """Wrap ``editor_factory.create_editor`` so every editor window gets Studio UI."""
    import editor_factory

    install_wheel_guard()
    if getattr(editor_factory, "_studio_hook_installed", False):
        return

    original_create_editor = editor_factory.create_editor

    def _studio_create_editor(*args, **kwargs):
        editor = original_create_editor(*args, **kwargs)
        apply_studio_ui(editor)
        return editor

    editor_factory.create_editor = _studio_create_editor
    editor_factory._studio_hook_installed = True
