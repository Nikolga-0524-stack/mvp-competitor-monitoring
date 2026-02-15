"""
Десктопное приложение для анализа конкурентов через GigaChat
"""
import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, 
    QPushButton, QLabel, QFileDialog, QTextEdit, QComboBox,
    QMessageBox, QProgressBar
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont
from giga_service import giga_service
from PIL import Image
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


class AnalysisWorker(QThread):
    finished = pyqtSignal(str)
    error = pyqtSignal(str)
    progress = pyqtSignal(int)

    def __init__(self, screenshot_path, competitor_name):
        super().__init__()
        self.screenshot_path = screenshot_path
        self.competitor_name = competitor_name

    def run(self):
        try:
            self.progress.emit(20)
            img = Image.open(self.screenshot_path)
            extracted_text = pytesseract.image_to_string(img, lang='rus').strip()
            if not extracted_text:
                raise Exception("Не удалось распознать текст. Проверьте качество скриншота и наличие русского языка в Tesseract.")
            self.progress.emit(60)
            # ВАЖНО: вызываем ПРАВИЛЬНЫЙ метод analyze_text (не analyze_screenshot!)
            result = giga_service.analyze_text(extracted_text, self.competitor_name)
            self.progress.emit(100)
            self.finished.emit(str(result))
        except Exception as e:
            self.error.emit(str(e))


class CompetitorAnalyzer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🤖 AI-Анализатор конкурентов")
        self.resize(900, 700)
        self.current_image = None
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        title = QLabel("AI-АНАЛИЗАТОР КОНКУРЕНТОВ")
        title.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        subtitle = QLabel("Загрузите скриншот сайта конкурента → получите детальный анализ через GigaChat")
        subtitle.setFont(QFont("Arial", 12))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #666;")
        layout.addWidget(subtitle)
        niche_layout = QVBoxLayout()
        niche_layout.addWidget(QLabel("Выберите нишу конкурента:"))
        self.niche_combo = QComboBox()
        self.niche_combo.addItems([
            "онлайн-курсы",
            "доставка еды",
            "интернет-магазины",
            "мобильные приложения",
            "финансовые услуги"
        ])
        niche_layout.addWidget(self.niche_combo)
        layout.addLayout(niche_layout)
        self.btn_select = QPushButton("📁 Выбрать скриншот конкурента")
        self.btn_select.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-size: 16px;
                padding: 15px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.btn_select.clicked.connect(self.select_file)
        layout.addWidget(self.btn_select)
        self.file_label = QLabel("Скриншот не выбран")
        self.file_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.file_label.setStyleSheet("color: #888; font-style: italic;")
        layout.addWidget(self.file_label)
        self.btn_analyze = QPushButton("🚀 Проанализировать через GigaChat")
        self.btn_analyze.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                font-size: 16px;
                padding: 15px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:disabled {
                background-color: #ccc;
            }
        """)
        self.btn_analyze.clicked.connect(self.start_analysis)
        self.btn_analyze.setEnabled(False)
        layout.addWidget(self.btn_analyze)
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)
        layout.addWidget(QLabel("Результат анализа:"))
        self.result_area = QTextEdit()
        self.result_area.setReadOnly(True)
        self.result_area.setFont(QFont("Courier New", 11))
        self.result_area.setStyleSheet("""
            QTextEdit {
                background-color: #f8f9fa;
                border: 1px solid #ddd;
                border-radius: 6px;
                padding: 10px;
            }
        """)
        layout.addWidget(self.result_area)
        self.status_label = QLabel("Готов к анализу")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
        layout.addWidget(self.status_label)
    
    def select_file(self):
        initial_dir = "competitor-analyzer/data/"
        if not os.path.exists(initial_dir):
            initial_dir = "data/"
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            "Выберите скриншот", 
            initial_dir,
            "Изображения (*.png *.jpg *.jpeg *.webp)"
        )
        if file_path:
            self.current_image = os.path.abspath(file_path)
            self.file_label.setText(f"Выбрано: {os.path.basename(file_path)}")
            self.btn_analyze.setEnabled(True)
            self.result_area.clear()
            self.status_label.setText("Файл готов к анализу")
    
    def start_analysis(self):
        if not self.current_image:
            return
        self.btn_analyze.setEnabled(False)
        self.btn_select.setEnabled(False)
        self.progress.setVisible(True)
        self.progress.setRange(0, 0)
        self.status_label.setText("⏳ Анализ через GigaChat...")
        self.worker = AnalysisWorker(self.current_image, self.niche_combo.currentText())
        self.worker.finished.connect(self.on_analysis_finished)
        self.worker.error.connect(self.on_analysis_error)
        self.worker.start()
    
    def on_analysis_finished(self, result):
        self.progress.setVisible(False)
        self.btn_analyze.setEnabled(True)
        self.btn_select.setEnabled(True)
        self.result_area.setText(result)
        self.status_label.setText("✅ Анализ завершён!")
        QMessageBox.information(self, "Анализ завершён", "Результат отображён в окне ниже.")
    
    def on_analysis_error(self, error_msg):
        self.progress.setVisible(False)
        self.btn_analyze.setEnabled(True)
        self.btn_select.setEnabled(True)
        self.result_area.setText(f"❌ Ошибка:\n{error_msg}")
        self.status_label.setText("❌ Ошибка анализа")
        QMessageBox.critical(self, "Ошибка", f"Не удалось проанализировать изображение:\n{error_msg}")


if __name__ == "__main__":
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    app = QApplication(sys.argv)
    app.setStyleSheet("""
        QMainWindow {
            background-color: #ffffff;
        }
        QLabel {
            font-size: 14px;
        }
    """)
    window = CompetitorAnalyzer()
    window.show()
    sys.exit(app.exec())