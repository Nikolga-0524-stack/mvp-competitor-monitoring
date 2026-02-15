import os
from PIL import Image
import pytesseract

# Путь к Tesseract (проверь, что установлен)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# АБСОЛЮТНЫЙ путь к скриншоту (ПРАВИЛЬНЫЙ)
project_root = os.path.dirname(os.path.abspath(__file__))
screenshot_path = os.path.join(project_root, "competitor-analyzer", "data", "netology.png")

# Проверка
print(f"Ищем скриншот здесь: {screenshot_path}")
if not os.path.exists(screenshot_path):
    print("\n❌ ОШИБКА: файл не найден!")
    print(f"Проверь, что файл существует по пути: {screenshot_path}")
    
    # Показываем, какие файлы есть в папке
    data_dir = os.path.join(project_root, "competitor-analyzer", "data")
    print("\nСодержимое папки data:")
    if os.path.exists(data_dir):
        for file in os.listdir(data_dir):
            print(f"  - {file}")
    else:
        print(f"Папка не существует: {data_dir}")
    exit(1)

# Распознавание
img = Image.open(screenshot_path)
text = pytesseract.image_to_string(img, lang='rus')

print("\n" + "="*60)
print("РАСПОЗНАННЫЙ ТЕКСТ (первые 500 символов):")
print("="*60)
print(text[:500])