from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, 
    QHBoxLayout, QGraphicsOpacityEffect
)
from PyQt6.QtGui import QPixmap, QFont, QImage, QColor, QPainter
from PyQt6.QtCore import Qt, QPoint

from camera_thread import CameraThread


class OverlayWindow(QWidget):
    
    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint  | 
            Qt.WindowType.WindowStaysOnTopHint  |
            Qt.WindowType.Tool                     
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(410, 490)

        self._drag_pos      = QPoint()
        self._camera_thread = None
        self._running       = False

        self._build_ui()

    # ── UI construction ──────────────────────────────────────────────────────

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(8)

        # Title bar
        title_bar = QHBoxLayout()
        title = QLabel("Virtual Mouse")
        title.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        title_bar.addWidget(title)
        title_bar.addStretch()

        close_btn = QPushButton("✕")
        close_btn.setFixedSize(28, 28)
        close_btn.setStyleSheet("""
            QPushButton {
                background: rgba(220,50,50,100);
                color: white; border-radius: 14px;
                font-weight: bold; font-size: 13px;
            }
            QPushButton:hover { background: rgba(255,0,0,100); }
        """)
        close_btn.clicked.connect(self._on_close)
        title_bar.addWidget(close_btn)
        root.addLayout(title_bar)

        # Camera feed
        self.feed_label = QLabel("Press Start  to begin")
        self.feed_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.feed_label.setFixedSize(384, 288)
        self.feed_label.setStyleSheet("""
            QLabel {
                background: rgba(0,0,0,80);
                color: #999; border-radius: 10px; font-size: 13px;
            }
        """)
        # Make the camera feed semi-transparent
        opacity_effect = QGraphicsOpacityEffect()
        opacity_effect.setOpacity(0.2)  
        self.feed_label.setGraphicsEffect(opacity_effect)
        root.addWidget(self.feed_label)

        # Gesture status
        self.status_label = QLabel("Idle")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setFont(QFont("Consolas", 10))
        self.status_label.setStyleSheet("color: #90ee90; padding: 2px;")
        root.addWidget(self.status_label)

        # Gesture cheat-sheet
        hint = QLabel(
            "👆 Index = Move    ✌️ V = Left Click    👍 Thumb = Right Click    "
            "✊ Fist = Drag                    ☝️☝️☝️ 3-Finger = Double Click    \t"
            "🤏 R-Pinch → Scroll    🤏 L-Pinch → Vol / Brightness    "
            "👌 OK = Mute    👌👌 Both OK = Screenshot"
        )
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setFont(QFont("Arial", 7))
        hint.setStyleSheet("color: #bbb; padding: 1px;")
        hint.setWordWrap(True)
        root.addWidget(hint)

        # Start / Stop buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.start_btn = QPushButton("▶   Start Tracking")
        self.start_btn.setFixedHeight(44)
        self.start_btn.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        self.start_btn.setStyleSheet("""
            QPushButton {
                background: rgba(30,140,30,100);
                color: white; border-radius: 8px;
            }
            QPushButton:hover   { background: rgba(0,200,0,100); }
            QPushButton:disabled{ background: rgba(60,60,60,50); color: #555; }
        """)
        self.start_btn.clicked.connect(self._start_tracking)
        btn_row.addWidget(self.start_btn)

        self.stop_btn = QPushButton("⏹   Stop")
        self.stop_btn.setFixedHeight(44)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background: rgba(170,35,35,100);
                color: white; border-radius: 8px;
            }
            QPushButton:hover   { background: rgba(220,0,0,100); }
            QPushButton:disabled{ background: rgba(60,60,60,50); color: #555; }
        """)
        self.stop_btn.clicked.connect(self._stop_tracking)
        btn_row.addWidget(self.stop_btn)

        root.addLayout(btn_row)

    # ── Paint: dark translucent rounded rect ─────────────────────────────────

    def paintEvent(self, event):
        """Paint the semi-transparent background."""
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setBrush(QColor(15, 15, 25, 80))  # Reduced alpha for more transparency
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(self.rect(), 16, 16)

    # ── Drag to reposition ───────────────────────────────────────────────────

    def mousePressEvent(self, event):
        """Handle mouse press for dragging."""
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = (
                event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            )

    def mouseMoveEvent(self, event):
        """Handle mouse move for dragging."""
        if event.buttons() == Qt.MouseButton.LeftButton and self._drag_pos:
            self.move(event.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, event):
        """Handle mouse release."""
        self._drag_pos = QPoint()

    # ── Tracking lifecycle ───────────────────────────────────────────────────

    def _start_tracking(self):
        """Start the camera and hand tracking."""
        if self._running:
            return
        self._running = True
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.status_label.setText("Starting camera…")

        self._camera_thread = CameraThread()
        self._camera_thread.frame_ready.connect(self._update_frame)
        self._camera_thread.status_changed.connect(self.status_label.setText)
        self._camera_thread.finished.connect(self._on_thread_finished)
        self._camera_thread.start()

    def _stop_tracking(self):
        """Stop the camera and hand tracking."""
        if self._camera_thread:
            self._camera_thread.stop()
        self._running = False

    def _on_thread_finished(self):
        """Handle camera thread finishing."""
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.status_label.setText("Stopped")
        self.feed_label.clear()
        self.feed_label.setText("Press  ▶ Start  to begin")
        self._running = False

    def _update_frame(self, qt_image: QImage):
        """Update the camera feed display."""
        px = QPixmap.fromImage(qt_image).scaled(
            self.feed_label.width(),
            self.feed_label.height(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.feed_label.setPixmap(px)

    def _on_close(self):
        """Handle window close."""
        self._stop_tracking()
        self.close()
