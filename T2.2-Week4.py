import sys
from PySide6.QtCore import Qt, QPoint, Signal, QSize
from PySide6.QtGui import QPainter, QPen, QColor, QPixmap
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QPushButton, QLabel,
    QHBoxLayout, QVBoxLayout, QSlider, QMessageBox
)


class ColorButton(QPushButton):
    colorSelected = Signal(QColor)

    def __init__(self, color_hex, parent=None):
        super().__init__(parent)
        self.color = QColor(color_hex)
        self.setFixedSize(28, 28)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {color_hex};
                border: 2px solid white;
                border-radius: 14px;
            }}
            QPushButton:hover {{
                border: 2px solid #dfe6e9;
            }}
        """)
        self.clicked.connect(self.emit_color)

    def emit_color(self):
        self.colorSelected.emit(self.color)


class DrawingCanvas(QWidget):
    mousePositionChanged = Signal(int, int)
    canvasCleared = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setMinimumSize(900, 430)
        self.setMouseTracking(True)
        self.setStyleSheet("background-color: #eeeeee;")

        self.brush_color = QColor("#3498db")
        self.brush_size = 5

        self.last_point = QPoint()
        self.drawing = False

        self.canvas = QPixmap(self.size())
        self.canvas.fill(QColor("#eeeeee"))

    def sizeHint(self):
        return QSize(1000, 470)

    def set_brush_color(self, color):
        self.brush_color = color

    def set_brush_size(self, size):
        self.brush_size = size

    def clear_canvas(self):
        self.canvas.fill(QColor("#eeeeee"))
        self.update()
        self.canvasCleared.emit()

    def resizeEvent(self, event):
        if self.width() > self.canvas.width() or self.height() > self.canvas.height():
            new_canvas = QPixmap(self.size())
            new_canvas.fill(QColor("#eeeeee"))

            painter = QPainter(new_canvas)
            painter.drawPixmap(0, 0, self.canvas)
            painter.end()

            self.canvas = new_canvas

        super().resizeEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawPixmap(0, 0, self.canvas)

        # Tulisan pojok kanan bawah
        painter.setPen(QColor("#b0b7c3"))
        text_rect = self.rect().adjusted(0, 0, -12, -8)
        painter.drawText(
            text_rect,
            Qt.AlignRight | Qt.AlignBottom,
            "Double-click untuk clear"
        )

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drawing = True
            self.last_point = event.position().toPoint()
            self.mousePositionChanged.emit(self.last_point.x(), self.last_point.y())

    def mouseMoveEvent(self, event):
        point = event.position().toPoint()
        self.mousePositionChanged.emit(point.x(), point.y())

        if self.drawing and (event.buttons() & Qt.LeftButton):
            painter = QPainter(self.canvas)
            pen = QPen(
                self.brush_color,
                self.brush_size,
                Qt.SolidLine,
                Qt.RoundCap,
                Qt.RoundJoin
            )
            painter.setPen(pen)
            painter.drawLine(self.last_point, point)
            painter.end()

            self.last_point = point
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drawing = False

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drawing = False
            self.clear_canvas()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎨 Drawing Canvas")
        self.resize(1365, 330)

        self.current_color_name = "Biru"
        self.current_brush_size = 5
        self.last_x = 0
        self.last_y = 0

        self.init_ui()
        self.apply_styles()
        self.update_statusbar()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        self.topbar = QWidget()
        topbar_layout = QHBoxLayout(self.topbar)
        topbar_layout.setContentsMargins(14, 8, 14, 8)
        topbar_layout.setSpacing(8)

        warna_label = QLabel("Warna:")
        topbar_layout.addWidget(warna_label)

        color_data = [
            ("#e74c3c", "Merah"),
            ("#3498db", "Biru"),
            ("#27ae60", "Hijau"),
            ("#f39c12", "Oranye"),
            ("#2c3e50", "Gelap"),
        ]

        self.color_name_map = {}

        for hex_color, name in color_data:
            btn = ColorButton(hex_color)
            btn.colorSelected.connect(self.change_color)
            topbar_layout.addWidget(btn)
            self.color_name_map[hex_color.lower()] = name

        topbar_layout.addSpacing(10)

        ukuran_label = QLabel("Ukuran:")
        topbar_layout.addWidget(ukuran_label)

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setMinimum(1)
        self.slider.setMaximum(30)
        self.slider.setValue(5)
        self.slider.setFixedWidth(95)
        self.slider.valueChanged.connect(self.change_brush_size)
        topbar_layout.addWidget(self.slider)

        self.size_label = QLabel("5px")
        topbar_layout.addWidget(self.size_label)

        topbar_layout.addStretch()

        self.clear_button = QPushButton("🗑 Clear")
        self.clear_button.clicked.connect(self.confirm_clear)
        self.clear_button.setFixedSize(78, 30)
        topbar_layout.addWidget(self.clear_button)

        self.canvas = DrawingCanvas()
        self.canvas.mousePositionChanged.connect(self.handle_mouse_position)
        self.canvas.canvasCleared.connect(self.handle_canvas_cleared)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.topbar)
        layout.addWidget(self.canvas)

    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f4f4f4;
            }

            QWidget {
                font-family: Segoe UI;
                font-size: 14px;
            }

            QWidget#topbarWidget {
                background-color: #34495e;
            }

            QLabel {
                color: white;
                font-weight: 600;
            }

            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 5px 10px;
                font-weight: 600;
            }

            QPushButton:hover {
                background-color: #d84334;
            }

            QSlider::groove:horizontal {
                border: none;
                height: 8px;
                background: #d9d9d9;
                border-radius: 4px;
            }

            QSlider::handle:horizontal {
                background: #1e88e5;
                border: none;
                width: 18px;
                margin: -5px 0;
                border-radius: 9px;
            }

            QStatusBar {
                background: #ecf0f1;
                color: #7f8c8d;
                border-top: 1px solid #dcdde1;
            }
        """)
        self.topbar.setObjectName("topbarWidget")

    def update_statusbar(self):
        self.statusBar().showMessage(
            f"X: {self.last_x} | Y: {self.last_y} | Warna: {self.current_color_name} | Brush: {self.current_brush_size}px"
        )

    def handle_mouse_position(self, x, y):
        self.last_x = x
        self.last_y = y
        self.update_statusbar()

    def handle_canvas_cleared(self):
        self.update_statusbar()

    def change_color(self, color):
        self.canvas.set_brush_color(color)
        self.current_color_name = self.color_name_map.get(color.name().lower(), color.name())
        self.update_statusbar()

    def change_brush_size(self, value):
        self.current_brush_size = value
        self.canvas.set_brush_size(value)
        self.size_label.setText(f"{value}px")
        self.update_statusbar()

    def confirm_clear(self):
        reply = QMessageBox.question(
            self,
            "Konfirmasi Clear",
            "Apakah Anda yakin ingin menghapus seluruh gambar?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.canvas.clear_canvas()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())