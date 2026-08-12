from enum import Enum, auto

from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QPoint, QRectF
from PyQt6.QtGui import QPainter, QColor, QBrush, QPen, QCursor
from PyQt6.QtWidgets import QWidget, QMenu

SIZE = 56
MARGIN = 24

COLOR_IDLE = QColor("#4285F4")
COLOR_RECORDING = QColor("#EA4335")
COLOR_BUSY = QColor("#FBBC05")
COLOR_ERROR = QColor("#B00020")


class State(Enum):
    LOADING = auto()
    IDLE = auto()
    RECORDING = auto()
    TRANSCRIBING = auto()
    ERROR = auto()


class OverlayButton(QWidget):
    clicked = pyqtSignal()
    hotkeyTriggered = pyqtSignal()
    quitRequested = pyqtSignal()
    moved = pyqtSignal(int, int)

    def __init__(self, initial_pos=None):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(SIZE, SIZE)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        self._state = State.LOADING
        self._angle = 0
        self._pulse = 0
        self._drag_offset = None
        self._dragged = False

        self._anim_timer = QTimer(self)
        self._anim_timer.timeout.connect(self._on_tick)
        self._anim_timer.start(60)

        self._place(initial_pos)
        self.hotkeyTriggered.connect(self._on_hotkey)

    # ---- placement -----------------------------------------------------
    def _place(self, pos):
        if pos and pos[0] is not None and pos[1] is not None:
            self.move(pos[0], pos[1])
            return
        screen = self.screen().availableGeometry()
        x = screen.right() - SIZE - MARGIN
        y = screen.bottom() - SIZE - MARGIN
        self.move(x, y)

    # ---- state -----------------------------------------------------------
    def set_state(self, state: State, tooltip: str = ""):
        self._state = state
        self.setToolTip(tooltip)
        self.update()

    def flash_error(self, message: str):
        self.set_state(State.ERROR, message)
        QTimer.singleShot(1500, lambda: self.set_state(State.IDLE))

    def _on_hotkey(self):
        self.clicked.emit()

    def _on_tick(self):
        self._angle = (self._angle + 18) % 360
        self._pulse = (self._pulse + 1) % 40
        if self._state in (State.RECORDING, State.TRANSCRIBING, State.LOADING):
            self.update()
        # Re-assert top-most every couple of seconds in case another
        # always-on-top window (e.g. a video overlay) steals the top spot.
        if self._pulse == 0:
            self.raise_()

    # ---- painting ----------------------------------------------------
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        color = {
            State.LOADING: COLOR_BUSY,
            State.IDLE: COLOR_IDLE,
            State.RECORDING: COLOR_RECORDING,
            State.TRANSCRIBING: COLOR_BUSY,
            State.ERROR: COLOR_ERROR,
        }[self._state]

        rect = QRectF(4, 4, SIZE - 8, SIZE - 8)

        if self._state == State.RECORDING:
            pulse_r = 4 + (self._pulse if self._pulse <= 20 else 40 - self._pulse)
            glow_rect = rect.adjusted(-pulse_r / 2, -pulse_r / 2, pulse_r / 2, pulse_r / 2)
            glow = QColor(color)
            glow.setAlpha(60)
            painter.setBrush(QBrush(glow))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(glow_rect)

        painter.setBrush(QBrush(color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(rect)

        if self._state in (State.LOADING, State.TRANSCRIBING):
            pen = QPen(QColor("white"))
            pen.setWidth(3)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            span = 100 * 16
            painter.drawArc(rect.adjusted(6, 6, -6, -6), -self._angle * 16, span)
        else:
            self._draw_mic(painter)

    def _draw_mic(self, painter: QPainter):
        painter.setBrush(QBrush(QColor("white")))
        painter.setPen(Qt.PenStyle.NoPen)
        cx = SIZE / 2
        body = QRectF(cx - 7, 14, 14, 20)
        painter.drawRoundedRect(body, 7, 7)

        pen = QPen(QColor("white"))
        pen.setWidth(3)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        arc_rect = QRectF(cx - 11, 20, 22, 20)
        painter.drawArc(arc_rect, 200 * 16, 140 * 16)
        painter.drawLine(int(cx), 38, int(cx), 44)

    # ---- interaction ---------------------------------------------------
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.pos()
            self._dragged = False
        elif event.button() == Qt.MouseButton.RightButton:
            self._show_menu(event.globalPosition().toPoint())

    def mouseMoveEvent(self, event):
        if self._drag_offset is not None:
            new_pos = event.globalPosition().toPoint() - self._drag_offset
            if (new_pos - self.pos()).manhattanLength() > 3:
                self._dragged = True
            self.move(new_pos)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            was_dragged = self._dragged
            self._drag_offset = None
            self._dragged = False
            if was_dragged:
                self.moved.emit(self.x(), self.y())
            else:
                self.clicked.emit()

    def _show_menu(self, global_pos: QPoint):
        menu = QMenu(self)
        quit_action = menu.addAction("結束 Speak Out")
        action = menu.exec(global_pos)
        if action == quit_action:
            self.quitRequested.emit()
