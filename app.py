import sys
from PyQt6.QtWidgets import QApplication
from ui import OverlayWindow


if __name__ == "__main__":
    app    = QApplication(sys.argv)
    window = OverlayWindow()

    screen = app.primaryScreen().availableGeometry()
    window.move(screen.right() - window.width() - 20, screen.top() + 20)
    window.show()
    sys.exit(app.exec())
