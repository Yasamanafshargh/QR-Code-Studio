import sys
import os
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QLineEdit, QPushButton, QColorDialog, QFileDialog, QMessageBox)
from PyQt6.QtGui import QPixmap, QColor, QFont, QIcon, QImage
from PyQt6.QtCore import Qt
import qrcode
from PIL import Image

class QRStudio(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QR Code Studio V2 - با قابلیت لوگو")
        self.setGeometry(100, 100, 500, 750) # ارتفاع رو کمی زیاد کردم
        self.setStyleSheet("background-color: #2b2b2b; color: white;")
        
        self.fill_color = "#000000"
        self.back_color = "#ffffff"
        self.logo_path = None # متغیر برای ذخیره مسیر لوگو
        
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        # تیتر
        title = QLabel("ساخت QR Code اختصاصی")
        title.setFont(QFont("Tahoma", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #03DAC6;")
        layout.addWidget(title)

        # ورودی
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("لینک یا متن را وارد کنید...")
        self.input_field.setStyleSheet("padding: 12px; border-radius: 8px; background: #444; font-size: 14px;")
        layout.addWidget(self.input_field)

        # دکمه‌های رنگ
        color_layout = QHBoxLayout()
        self.btn_fill = QPushButton("🎨 رنگ کد")
        self.btn_fill.clicked.connect(lambda: self.choose_color("fill"))
        self.style_button(self.btn_fill)
        
        self.btn_back = QPushButton("⬜ رنگ زمینه")
        self.btn_back.clicked.connect(lambda: self.choose_color("back"))
        self.style_button(self.btn_back)
        
        color_layout.addWidget(self.btn_fill)
        color_layout.addWidget(self.btn_back)
        layout.addLayout(color_layout)

        # --- دکمه جدید: انتخاب لوگو ---
        self.btn_logo = QPushButton("🖼️ افزودن لوگو (اختیاری)")
        self.btn_logo.clicked.connect(self.choose_logo)
        self.style_button(self.btn_logo, bg="#333", text_col="#03DAC6")
        layout.addWidget(self.btn_logo)

        # دکمه ساخت
        btn_generate = QPushButton("ساختن QR Code ✨")
        btn_generate.setStyleSheet("background-color: #6200EE; color: white; padding: 15px; border-radius: 10px; font-weight: bold; font-size: 16px;")
        btn_generate.clicked.connect(self.generate_qr)
        layout.addWidget(btn_generate)

        # نمایشگر
        self.qr_label = QLabel()
        self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr_label.setMinimumHeight(300)
        self.qr_label.setStyleSheet("border: 2px dashed #555; border-radius: 15px;")
        layout.addWidget(self.qr_label)

        # ذخیره
        self.btn_save = QPushButton("💾 ذخیره فایل")
        self.btn_save.setEnabled(False)
        self.style_button(self.btn_save, bg="#03DAC6", text_col="black")
        self.btn_save.clicked.connect(self.save_image)
        layout.addWidget(self.btn_save)

        self.setLayout(layout)

    def style_button(self, btn, bg="#444", text_col="white"):
        btn.setStyleSheet(f"background-color: {bg}; color: {text_col}; padding: 10px; border-radius: 8px;")

    def choose_color(self, target):
        color = QColorDialog.getColor()
        if color.isValid():
            if target == "fill":
                self.fill_color = color.name()
                self.btn_fill.setStyleSheet(f"background-color: {self.fill_color}; color: white; padding: 10px; border-radius: 8px;")
            else:
                self.back_color = color.name()
                self.btn_back.setStyleSheet(f"background-color: {self.back_color}; color: black; padding: 10px; border-radius: 8px;")

    def choose_logo(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "انتخاب لوگو", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            self.logo_path = file_path
            self.btn_logo.setText(f"✅ لوگو انتخاب شد: {os.path.basename(file_path)}")
            self.btn_logo.setStyleSheet("background-color: #2e7d32; color: white; padding: 10px; border-radius: 8px;")

    def generate_qr(self):
        text = self.input_field.text()
        if not text:
            QMessageBox.warning(self, "خطا", "متن خالی است!")
            return

        try:
            # 1. ساخت QR خام
            qr = qrcode.QRCode(version=3, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=10, border=2)
            qr.add_data(text)
            qr.make(fit=True)
            
            # تبدیل به تصویر رنگی
            self.img = qr.make_image(fill_color=self.fill_color, back_color=self.back_color).convert("RGBA")

            # 2. اضافه کردن لوگو (اگر انتخاب شده بود)
            if self.logo_path:
                logo = Image.open(self.logo_path)
                
                # محاسبه سایز لوگو (20 درصد از کل QR)
                qr_width, qr_height = self.img.size
                logo_size = int(qr_width * 0.25) 
                
                logo = logo.resize((logo_size, logo_size), Image.Resampling.LANCZOS)
                
                # محاسبه مختصات وسط
                pos = ((qr_width - logo_size) // 2, (qr_height - logo_size) // 2)
                
                # چسباندن لوگو روی QR
                self.img.paste(logo, pos, mask=logo if logo.mode=='RGBA' else None)

            # 3. نمایش در برنامه (بدون کشیدگی)
            data = self.img.tobytes("raw", "RGBA")
            qim = QImage(data, self.img.size[0], self.img.size[1], QImage.Format.Format_RGBA8888)
            pixmap = QPixmap.fromImage(qim)
            
            # فیکس کردن کشیدگی
            scaled_pixmap = pixmap.scaled(
                300, 300, 
                Qt.AspectRatioMode.KeepAspectRatio, 
                Qt.TransformationMode.SmoothTransformation
            )
            
            self.qr_label.setPixmap(scaled_pixmap)
            self.qr_label.setStyleSheet("border: none;")
            self.btn_save.setEnabled(True)
            
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"ارور: {e}")

    def save_image(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "ذخیره", "", "PNG Files (*.png)")
        if file_path:
            self.img.save(file_path)
            QMessageBox.information(self, "موفق", "ذخیره شد!")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = QRStudio()
    window.show()
    sys.exit(app.exec())