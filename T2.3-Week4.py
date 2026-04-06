import sys
import re
from PySide6.QtCore import Qt, Signal, QDate, QRectF, QPointF
from PySide6.QtGui import QColor, QPainter, QPen, QFont
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QLineEdit, QTextEdit,
    QPushButton, QVBoxLayout, QHBoxLayout, QFormLayout, QDateEdit,
    QRadioButton, QButtonGroup, QStackedWidget, QMessageBox, QFrame
)


class StepProgressWidget(QWidget):
    def __init__(self, steps, parent=None):
        super().__init__(parent)
        self.steps = steps
        self.current_step = 0
        self.setMinimumHeight(95)

    def update_step(self, step_index, _title=""):
        self.current_step = step_index
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        total = len(self.steps)
        if total == 0:
            return

        margin = 45
        y = 32
        radius = 18
        available_width = self.width() - (margin * 2)
        gap = available_width / (total - 1) if total > 1 else 0
        centers = [margin + i * gap for i in range(total)]

        for i in range(total - 1):
            line_color = QColor("#2ecc71") if i < self.current_step else QColor("#c7ced6")
            painter.setPen(QPen(line_color, 4))
            painter.drawLine(
                int(centers[i] + radius),
                y,
                int(centers[i + 1] - radius),
                y
            )

        for i, x in enumerate(centers):
            if i < self.current_step:
                fill_color = QColor("#2ecc71")
                text = "✓"
                label_color = QColor("#2ecc71")
            elif i == self.current_step:
                fill_color = QColor("#3498db")
                text = str(i + 1)
                label_color = QColor("#3498db")
            else:
                fill_color = QColor("#c7ced6")
                text = str(i + 1)
                label_color = QColor("#7f8c8d")

            painter.setPen(Qt.NoPen)
            painter.setBrush(fill_color)
            painter.drawEllipse(QPointF(x, y), radius, radius)

            painter.setPen(QColor("white"))
            painter.setFont(QFont("Segoe UI", 10, QFont.Bold))
            painter.drawText(
                QRectF(x - radius, y - radius, radius * 2, radius * 2),
                Qt.AlignCenter,
                text
            )

            painter.setPen(label_color)
            painter.setFont(QFont("Segoe UI", 9, QFont.Medium))
            painter.drawText(
                QRectF(x - 60, y + 28, 120, 24),
                Qt.AlignHCenter | Qt.AlignTop,
                self.steps[i]
            )


class RegistrationWindow(QMainWindow):
    stepChangedCustom = Signal(int, str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("📋 Form Registrasi")
        self.resize(620, 700)

        self.step_titles = ["Data Pribadi", "Kontak", "Akun", "Review"]
        self.current_step = 0

        self.setup_ui()
        self.setup_connections()
        self.apply_main_style()
        self.set_current_step(0)

    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.header = QFrame()
        self.header.setObjectName("headerFrame")
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(16, 12, 16, 12)

        title = QLabel("📋 Form Registrasi")
        title.setObjectName("titleLabel")
        header_layout.addWidget(title)

        self.progress_widget = StepProgressWidget(self.step_titles)

        progress_container = QWidget()
        progress_layout = QVBoxLayout(progress_container)
        progress_layout.setContentsMargins(18, 14, 18, 8)
        progress_layout.addWidget(self.progress_widget)

        self.stack = QStackedWidget()

        self.page1 = self.build_step1()
        self.page2 = self.build_step2()
        self.page3 = self.build_step3()
        self.page4 = self.build_review_page()

        self.stack.addWidget(self.page1)
        self.stack.addWidget(self.page2)
        self.stack.addWidget(self.page3)
        self.stack.addWidget(self.page4)

        nav_container = QWidget()
        nav_layout = QHBoxLayout(nav_container)
        nav_layout.setContentsMargins(24, 16, 24, 16)
        nav_layout.setSpacing(12)

        self.back_button = QPushButton("← Kembali")
        self.back_button.setObjectName("secondaryButton")
        self.next_button = QPushButton("Lanjut →")
        self.next_button.setObjectName("primaryButton")

        nav_layout.addWidget(self.back_button)
        nav_layout.addStretch()
        nav_layout.addWidget(self.next_button)

        self.info_bar = QLabel("")
        self.info_bar.setObjectName("infoBar")
        self.info_bar.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.info_bar.setContentsMargins(18, 0, 18, 0)
        self.info_bar.setFixedHeight(34)

        main_layout.addWidget(self.header)
        main_layout.addWidget(progress_container)
        main_layout.addWidget(self.stack, 1)
        main_layout.addWidget(nav_container)
        main_layout.addWidget(self.info_bar)

    def build_step1(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 18, 24, 18)
        layout.setSpacing(16)

        title = QLabel("Step 1: Data Pribadi")
        title.setStyleSheet("font-size: 17px; font-weight: 700; color: #1f3b5b;")
        layout.addWidget(title)

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignLeft)
        form.setFormAlignment(Qt.AlignTop)
        form.setSpacing(14)

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Masukkan nama lengkap")

        self.birth_edit = QDateEdit()
        self.birth_edit.setCalendarPopup(True)
        self.birth_edit.setDisplayFormat("dd MMMM yyyy")
        self.birth_edit.setMaximumDate(QDate.currentDate().addDays(-1))
        self.birth_edit.setDate(QDate(2005, 1, 1))

        self.gender_frame = QFrame()
        gender_layout = QHBoxLayout(self.gender_frame)
        gender_layout.setContentsMargins(10, 8, 10, 8)
        gender_layout.setSpacing(18)

        self.male_radio = QRadioButton("Laki-laki")
        self.female_radio = QRadioButton("Perempuan")

        self.gender_group = QButtonGroup(self)
        self.gender_group.addButton(self.male_radio)
        self.gender_group.addButton(self.female_radio)

        gender_layout.addWidget(self.male_radio)
        gender_layout.addWidget(self.female_radio)
        gender_layout.addStretch()

        form.addRow(self.make_field_label("Nama"), self.name_edit)
        form.addRow(self.make_field_label("Tanggal Lahir"), self.birth_edit)
        form.addRow(self.make_field_label("Jenis Kelamin"), self.gender_frame)

        layout.addLayout(form)
        layout.addStretch()
        return page

    def build_step2(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 18, 24, 18)
        layout.setSpacing(16)

        title = QLabel("Step 2: Informasi Kontak")
        title.setStyleSheet("font-size: 17px; font-weight: 700; color: #1f3b5b;")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(14)

        self.email_edit = QLineEdit()
        self.email_edit.setPlaceholderText("contoh@email.com")

        self.phone_edit = QLineEdit()
        self.phone_edit.setPlaceholderText("Minimal 10 digit")

        self.address_edit = QTextEdit()
        self.address_edit.setPlaceholderText("Masukkan alamat lengkap")
        self.address_edit.setFixedHeight(90)

        form.addRow(self.make_field_label("Email"), self.email_edit)
        form.addRow(self.make_field_label("Telepon"), self.phone_edit)
        form.addRow(self.make_field_label("Alamat"), self.address_edit)

        layout.addLayout(form)
        layout.addStretch()
        return page

    def build_step3(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 18, 24, 18)
        layout.setSpacing(16)

        title = QLabel("Step 3: Informasi Akun")
        title.setStyleSheet("font-size: 17px; font-weight: 700; color: #1f3b5b;")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(14)

        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("4-20 karakter, huruf/angka/_")

        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.password_edit.setPlaceholderText("Minimal 6 karakter")

        self.confirm_edit = QLineEdit()
        self.confirm_edit.setEchoMode(QLineEdit.Password)
        self.confirm_edit.setPlaceholderText("Ulangi password")

        form.addRow(self.make_field_label("Username"), self.username_edit)
        form.addRow(self.make_field_label("Password"), self.password_edit)
        form.addRow(self.make_field_label("Confirm Password"), self.confirm_edit)

        layout.addLayout(form)
        layout.addStretch()
        return page

    def build_review_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 18, 24, 18)
        layout.setSpacing(16)

        title = QLabel("Review Data")
        title.setStyleSheet("font-size: 17px; font-weight: 700; color: #1f3b5b;")
        layout.addWidget(title)

        subtitle = QLabel("Periksa kembali seluruh data sebelum submit.")
        subtitle.setStyleSheet("color: #6b7280; font-size: 13px;")
        layout.addWidget(subtitle)

        self.review_box = QTextEdit()
        self.review_box.setReadOnly(True)
        self.review_box.setFixedHeight(320)
        self.review_box.setStyleSheet("""
            QTextEdit {
                background: white;
                border: 2px solid #d7dce2;
                border-radius: 8px;
                padding: 8px;
                font-size: 14px;
            }
        """)
        layout.addWidget(self.review_box)
        layout.addStretch()
        return page

    def setup_connections(self):
        self.back_button.clicked.connect(self.go_back)
        self.next_button.clicked.connect(self.go_next)

        self.stepChangedCustom.connect(self.progress_widget.update_step)
        self.stepChangedCustom.connect(self.show_step_notification)

        self.name_edit.textChanged.connect(self.on_step1_changed)
        self.birth_edit.dateChanged.connect(self.on_step1_changed)
        self.male_radio.toggled.connect(self.on_step1_changed)
        self.female_radio.toggled.connect(self.on_step1_changed)

        self.email_edit.textChanged.connect(self.on_step2_changed)
        self.phone_edit.textChanged.connect(self.on_step2_changed)
        self.address_edit.textChanged.connect(self.on_step2_changed)

        self.username_edit.textChanged.connect(self.on_step3_changed)
        self.password_edit.textChanged.connect(self.on_step3_changed)
        self.confirm_edit.textChanged.connect(self.on_step3_changed)

    def apply_main_style(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f4f5f7;
            }

            QFrame#headerFrame {
                background-color: #2f4358;
            }

            QLabel#titleLabel {
                color: white;
                font-size: 18px;
                font-weight: 700;
            }

            QLabel {
                font-family: Segoe UI;
            }

            QPushButton {
                min-width: 110px;
                min-height: 40px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 600;
            }

            QPushButton#primaryButton {
                background-color: #3498db;
                color: white;
                border: none;
            }

            QPushButton#primaryButton:hover:!disabled {
                background-color: #2f89c5;
            }

            QPushButton#primaryButton:disabled {
                background-color: #bfc7cf;
                color: white;
            }

            QPushButton#secondaryButton {
                background-color: #edf0f2;
                color: #2f4358;
                border: 1px solid #cbd2d9;
            }

            QPushButton#secondaryButton:hover {
                background-color: #e4e8ec;
            }

            QLabel#infoBar {
                background-color: #eef1f4;
                color: #7b8794;
                border-top: 1px solid #d8dde3;
                font-size: 13px;
            }
        """)

        for widget in [
            self.name_edit, self.birth_edit, self.email_edit, self.phone_edit,
            self.address_edit, self.username_edit, self.password_edit, self.confirm_edit
        ]:
            self.set_input_style(widget, "neutral")

        self.set_group_style(self.gender_frame, "neutral")

    def make_field_label(self, text):
        label = QLabel(text)
        label.setStyleSheet("color: #6b7280; font-size: 14px;")
        return label

    def set_input_style(self, widget, state):
        colors = {
            "neutral": "#c8d0d8",
            "valid": "#2ecc71",
            "invalid": "#e74c3c"
        }
        border = colors[state]

        extra = "padding: 8px 10px;"
        if isinstance(widget, QTextEdit):
            extra = "padding: 6px 8px;"

        widget.setStyleSheet(f"""
            background: white;
            border: 2px solid {border};
            border-radius: 8px;
            {extra}
            font-size: 14px;
        """)

    def set_group_style(self, widget, state):
        colors = {
            "neutral": "#c8d0d8",
            "valid": "#2ecc71",
            "invalid": "#e74c3c"
        }
        border = colors[state]
        widget.setStyleSheet(f"""
            background: white;
            border: 2px solid {border};
            border-radius: 8px;
        """)

    def on_step1_changed(self):
        self.validate_name()
        self.validate_birth()
        self.validate_gender()
        if self.current_step == 0:
            self.update_navigation_buttons()

    def on_step2_changed(self):
        self.validate_email()
        self.validate_phone()
        self.validate_address()
        if self.current_step == 1:
            self.update_navigation_buttons()

    def on_step3_changed(self):
        self.validate_username()
        self.validate_password()
        self.validate_confirm_password()
        if self.current_step == 2:
            self.update_navigation_buttons()

    def validate_name(self, paint=True):
        value = self.name_edit.text().strip()
        valid = len(value) >= 3
        if paint:
            state = "valid" if valid else ("invalid" if value else "neutral")
            self.set_input_style(self.name_edit, state)
        return valid

    def validate_birth(self, paint=True):
        valid = self.birth_edit.date() < QDate.currentDate()
        if paint:
            self.set_input_style(self.birth_edit, "valid" if valid else "invalid")
        return valid

    def validate_gender(self, paint=True):
        valid = self.male_radio.isChecked() or self.female_radio.isChecked()
        if paint:
            self.set_group_style(self.gender_frame, "valid" if valid else "invalid")
        return valid

    def validate_email(self, paint=True):
        value = self.email_edit.text().strip()
        pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        valid = bool(re.match(pattern, value))
        if paint:
            state = "valid" if valid else ("invalid" if value else "neutral")
            self.set_input_style(self.email_edit, state)
        return valid

    def validate_phone(self, paint=True):
        value = self.phone_edit.text().strip()
        valid = value.isdigit() and 10 <= len(value) <= 15
        if paint:
            state = "valid" if valid else ("invalid" if value else "neutral")
            self.set_input_style(self.phone_edit, state)
        return valid

    def validate_address(self, paint=True):
        value = self.address_edit.toPlainText().strip()
        valid = len(value) >= 10
        if paint:
            state = "valid" if valid else ("invalid" if value else "neutral")
            self.set_input_style(self.address_edit, state)
        return valid

    def validate_username(self, paint=True):
        value = self.username_edit.text().strip()
        valid = bool(re.match(r"^[A-Za-z0-9_]{4,20}$", value))
        if paint:
            state = "valid" if valid else ("invalid" if value else "neutral")
            self.set_input_style(self.username_edit, state)
        return valid

    def validate_password(self, paint=True):
        value = self.password_edit.text()
        valid = len(value) >= 6
        if paint:
            state = "valid" if valid else ("invalid" if value else "neutral")
            self.set_input_style(self.password_edit, state)
        return valid

    def validate_confirm_password(self, paint=True):
        value = self.confirm_edit.text()
        password = self.password_edit.text()
        valid = value == password and len(value) >= 6
        if paint:
            state = "valid" if valid else ("invalid" if value else "neutral")
            self.set_input_style(self.confirm_edit, state)
        return valid

    def is_step1_valid(self, paint=False):
        return (
            self.validate_name(paint) and
            self.validate_birth(paint) and
            self.validate_gender(paint)
        )

    def is_step2_valid(self, paint=False):
        return (
            self.validate_email(paint) and
            self.validate_phone(paint) and
            self.validate_address(paint)
        )

    def is_step3_valid(self, paint=False):
        return (
            self.validate_username(paint) and
            self.validate_password(paint) and
            self.validate_confirm_password(paint)
        )

    def update_navigation_buttons(self):
        self.back_button.setVisible(self.current_step > 0)

        if self.current_step == 3:
            self.next_button.setText("Submit")
            self.next_button.setEnabled(True)
            return

        self.next_button.setText("Lanjut →")

        if self.current_step == 0:
            self.next_button.setEnabled(self.is_step1_valid(False))
        elif self.current_step == 1:
            self.next_button.setEnabled(self.is_step2_valid(False))
        elif self.current_step == 2:
            self.next_button.setEnabled(self.is_step3_valid(False))

    def set_current_step(self, index):
        self.current_step = index
        self.stack.setCurrentIndex(index)

        if index == 3:
            self.update_review_page()

        self.stepChangedCustom.emit(index, self.step_titles[index])
        self.update_navigation_buttons()

    def show_step_notification(self, index, title):
        if index == 3:
            self.info_bar.setText("Review data sebelum submit.")
        else:
            self.info_bar.setText(
                f"Step {index + 1} dari 4 — {title}. Lengkapi semua field untuk melanjutkan."
            )

    def update_review_page(self):
        gender = "Laki-laki" if self.male_radio.isChecked() else "Perempuan"
        password_mask = "•" * len(self.password_edit.text())

        html = f"""
        <div style="font-family: Segoe UI; font-size: 14px; color: #2f4358;">
            <h3 style="color:#1f3b5b;">Data Pribadi</h3>
            <p><b>Nama:</b> {self.name_edit.text().strip()}</p>
            <p><b>Tanggal Lahir:</b> {self.birth_edit.date().toString("dd MMMM yyyy")}</p>
            <p><b>Jenis Kelamin:</b> {gender}</p>

            <h3 style="color:#1f3b5b; margin-top:18px;">Kontak</h3>
            <p><b>Email:</b> {self.email_edit.text().strip()}</p>
            <p><b>Telepon:</b> {self.phone_edit.text().strip()}</p>
            <p><b>Alamat:</b> {self.address_edit.toPlainText().strip()}</p>

            <h3 style="color:#1f3b5b; margin-top:18px;">Akun</h3>
            <p><b>Username:</b> {self.username_edit.text().strip()}</p>
            <p><b>Password:</b> {password_mask}</p>
        </div>
        """
        self.review_box.setHtml(html)

    def go_next(self):
        if self.current_step == 0:
            if not self.is_step1_valid(True):
                self.update_navigation_buttons()
                return
            self.set_current_step(1)

        elif self.current_step == 1:
            if not self.is_step2_valid(True):
                self.update_navigation_buttons()
                return
            self.set_current_step(2)

        elif self.current_step == 2:
            if not self.is_step3_valid(True):
                self.update_navigation_buttons()
                return
            self.set_current_step(3)

        else:
            self.submit_data()

    def go_back(self):
        if self.current_step > 0:
            self.set_current_step(self.current_step - 1)

    def submit_data(self):
        QMessageBox.information(
            self,
            "Registrasi Berhasil",
            "Data registrasi berhasil dikirim."
        )

        self.info_bar.setText("Registrasi selesai.")
        self.next_button.setEnabled(False)

    def closeEvent(self, event):
        reply = QMessageBox.question(
            self,
            "Konfirmasi Keluar",
            "Yakin ingin menutup form registrasi?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RegistrationWindow()
    window.show()
    sys.exit(app.exec())