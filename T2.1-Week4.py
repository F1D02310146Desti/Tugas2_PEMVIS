import sys
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QComboBox,
    QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox
)


class KalkulatorWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Kalkulator Sederhana")
        self.setFixedSize(470, 530)

        self.setup_ui()
        self.setup_shortcuts()
        self.setup_connections()
        self.validate_inputs()

    def setup_ui(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #f2f2f2;
                font-family: Segoe UI;
                font-size: 15px;
            }

            QLabel#titleLabel {
                color: #2c3e50;
                font-size: 15px;
                font-weight: 600;
            }

            QLabel.fieldLabel {
                color: #6c757d;
                font-size: 14px;
                margin-bottom: 4px;
            }

            QLineEdit, QComboBox {
                background-color: white;
                border: 2px solid #bfc5cc;
                border-radius: 8px;
                padding: 10px 12px;
                font-size: 14px;
                min-height: 24px;
            }

            QLineEdit:focus, QComboBox:focus {
                border: 2px solid #3b82f6;
            }

            QLabel.errorLabel {
                color: #e74c3c;
                font-size: 13px;
                margin-top: -2px;
                margin-left: 2px;
            }

            QPushButton {
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-size: 14px;
                font-weight: 500;
            }

            QPushButton#hitungButton {
                background-color: #3b82f6;
                color: white;
            }

            QPushButton#hitungButton:disabled {
                background-color: #b8bec6;
                color: white;
            }

            QPushButton#clearButton {
                background-color: #e74c3c;
                color: white;
            }

            QPushButton#clearButton:hover {
                background-color: #d94235;
            }

            QLabel#resultBox {
                background-color: #ececec;
                border-radius: 8px;
                padding: 14px;
                color: #6c757d;
                font-size: 15px;
            }

            QLabel#statusLabel {
                color: #e74c3c;
                font-size: 13px;
                padding-top: 6px;
            }
        """)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(24, 20, 24, 18)
        main_layout.setSpacing(10)

        # Input 1
        self.label_angka1 = QLabel("Angka Pertama")
        self.label_angka1.setProperty("class", "fieldLabel")

        self.input_angka1 = QLineEdit()
        self.input_angka1.setPlaceholderText("Masukkan angka pertama")

        self.error_angka1 = QLabel("⚠ Input harus berupa angka")
        self.error_angka1.setProperty("class", "errorLabel")
        self.error_angka1.hide()

        # Operasi
        self.label_operasi = QLabel("Operasi")
        self.label_operasi.setProperty("class", "fieldLabel")

        self.combo_operasi = QComboBox()
        self.combo_operasi.addItem("+ Tambah", "+")
        self.combo_operasi.addItem("- Kurang", "-")
        self.combo_operasi.addItem("× Kali", "*")
        self.combo_operasi.addItem("÷ Bagi", "/")

        # Input 2
        self.label_angka2 = QLabel("Angka Kedua")
        self.label_angka2.setProperty("class", "fieldLabel")

        self.input_angka2 = QLineEdit()
        self.input_angka2.setPlaceholderText("Masukkan angka kedua")

        self.error_angka2 = QLabel("⚠ Input harus berupa angka")
        self.error_angka2.setProperty("class", "errorLabel")
        self.error_angka2.hide()

        # Tombol
        tombol_layout = QHBoxLayout()
        tombol_layout.setSpacing(10)

        self.btn_hitung = QPushButton("Hitung (Enter)")
        self.btn_hitung.setObjectName("hitungButton")
        self.btn_hitung.setEnabled(False)

        self.btn_clear = QPushButton("Clear (Esc)")
        self.btn_clear.setObjectName("clearButton")

        tombol_layout.addWidget(self.btn_hitung, 2)
        tombol_layout.addWidget(self.btn_clear, 1)

        # Hasil
        self.result_box = QLabel("Hasil: —")
        self.result_box.setObjectName("resultBox")
        self.result_box.setAlignment(Qt.AlignCenter)

        # Status bawah
        self.status_label = QLabel("")
        self.status_label.setObjectName("statusLabel")

        # Susun layout
        main_layout.addSpacing(12)
        main_layout.addWidget(self.label_angka1)
        main_layout.addWidget(self.input_angka1)
        main_layout.addWidget(self.error_angka1)

        main_layout.addWidget(self.label_operasi)
        main_layout.addWidget(self.combo_operasi)

        main_layout.addWidget(self.label_angka2)
        main_layout.addWidget(self.input_angka2)
        main_layout.addWidget(self.error_angka2)

        main_layout.addSpacing(8)
        main_layout.addLayout(tombol_layout)
        main_layout.addSpacing(8)
        main_layout.addWidget(self.result_box)
        main_layout.addStretch()
        main_layout.addWidget(self.status_label)

        self.setLayout(main_layout)

    def setup_connections(self):
        self.input_angka1.textChanged.connect(self.validate_inputs)
        self.input_angka2.textChanged.connect(self.validate_inputs)
        self.btn_hitung.clicked.connect(self.hitung)
        self.btn_clear.clicked.connect(self.clear_form)

    def setup_shortcuts(self):
        self.shortcut_enter = QShortcut(QKeySequence(Qt.Key_Return), self)
        self.shortcut_enter.activated.connect(self.hitung)

        self.shortcut_enter2 = QShortcut(QKeySequence(Qt.Key_Enter), self)
        self.shortcut_enter2.activated.connect(self.hitung)

        self.shortcut_esc = QShortcut(QKeySequence(Qt.Key_Escape), self)
        self.shortcut_esc.activated.connect(self.clear_form)

    def is_number(self, text):
        try:
            float(text)
            return True
        except ValueError:
            return False

    def set_input_state(self, line_edit, error_label, valid):
        if line_edit.text().strip() == "":
            line_edit.setStyleSheet("""
                QLineEdit {
                    background-color: white;
                    border: 2px solid #bfc5cc;
                    border-radius: 8px;
                    padding: 10px 12px;
                    font-size: 14px;
                    min-height: 24px;
                }
                QLineEdit:focus {
                    border: 2px solid #3b82f6;
                }
            """)
            error_label.hide()
        elif valid:
            line_edit.setStyleSheet("""
                QLineEdit {
                    background-color: white;
                    border: 2px solid #3b82f6;
                    border-radius: 8px;
                    padding: 10px 12px;
                    font-size: 14px;
                    min-height: 24px;
                }
            """)
            error_label.hide()
        else:
            line_edit.setStyleSheet("""
                QLineEdit {
                    background-color: white;
                    border: 2px solid #e74c3c;
                    border-radius: 8px;
                    padding: 10px 12px;
                    font-size: 14px;
                    min-height: 24px;
                }
            """)
            error_label.show()

    def validate_inputs(self):
        text1 = self.input_angka1.text().strip()
        text2 = self.input_angka2.text().strip()

        valid1 = self.is_number(text1) if text1 else False
        valid2 = self.is_number(text2) if text2 else False

        self.set_input_state(self.input_angka1, self.error_angka1, valid1)
        self.set_input_state(self.input_angka2, self.error_angka2, valid2)

        semua_valid = valid1 and valid2
        self.btn_hitung.setEnabled(semua_valid)

        if semua_valid:
            self.status_label.setText("")
        else:
            self.status_label.setText("⚠ Input tidak valid — tombol Hitung dinonaktifkan")

    def hitung(self):
        if not self.btn_hitung.isEnabled():
            return

        angka1 = float(self.input_angka1.text())
        angka2 = float(self.input_angka2.text())
        operasi = self.combo_operasi.currentData()

        try:
            if operasi == "+":
                hasil = angka1 + angka2
            elif operasi == "-":
                hasil = angka1 - angka2
            elif operasi == "*":
                hasil = angka1 * angka2
            elif operasi == "/":
                if angka2 == 0:
                    QMessageBox.warning(self, "Peringatan", "Tidak bisa membagi dengan nol.")
                    self.result_box.setText("Hasil: Tidak terdefinisi")
                    return
                hasil = angka1 / angka2
            else:
                self.result_box.setText("Hasil: Operasi tidak dikenali")
                return

            if hasil.is_integer():
                self.result_box.setText(f"Hasil: {int(hasil)}")
            else:
                self.result_box.setText(f"Hasil: {hasil:.2f}")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Terjadi kesalahan:\n{str(e)}")

    def clear_form(self):
        self.input_angka1.clear()
        self.input_angka2.clear()
        self.combo_operasi.setCurrentIndex(0)
        self.result_box.setText("Hasil: —")
        self.validate_inputs()

    def closeEvent(self, event):
        jawab = QMessageBox.question(
            self,
            "Konfirmasi Keluar",
            "Apakah Anda yakin ingin menutup aplikasi?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if jawab == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = KalkulatorWindow()
    window.show()
    sys.exit(app.exec())