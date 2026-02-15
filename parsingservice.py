import os
import time
from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from config import COMPETITORS

class ParsingService:
    def __init__(self):
        self.output_dir = "data"
        os.makedirs(self.output_dir, exist_ok=True)
        
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        
        print("Запускаю браузер Microsoft Edge...")
        self.driver = webdriver.Edge(
            service=Service(EdgeChromiumDriverManager().install()),
            options=options
        )
        self.driver.set_page_load_timeout(30)
    
    def take_screenshot(self, competitor):
        try:
            print(f"\n📸 Парсинг: {competitor['name']}")
            print(f"   URL: {competitor['url']}")
            self.driver.get(competitor["url"])
            
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            time.sleep(3)
            
            filename = f"{competitor['name'].lower().replace(' ', '_').replace('.', '')}.png"
            filepath = os.path.join(self.output_dir, filename)
            
            self.driver.save_screenshot(filepath)
            print(f"   ✅ Скриншот сохранён: {filename}")
            
            title = self.driver.title
            meta_desc = ""
            try:
                meta = self.driver.find_element(By.CSS_SELECTOR, "meta[name='description']")
                meta_desc = meta.get_attribute("content")
            except:
                pass
            
            return {
                "name": competitor["name"],
                "url": competitor["url"],
                "niche": competitor["niche"],
                "screenshot": filepath,
                "title": title,
                "description": meta_desc[:100] + "..." if meta_desc else ""
            }
            
        except Exception as e:
            print(f"   ❌ Ошибка: {str(e)[:80]}")
            return None
    
    def parse_all(self):
        print("\n" + "="*50)
        print("🚀 ЗАПУСК ПАРСИНГА КОНКУРЕНТОВ")
        print("="*50)
        
        results = []
        for competitor in COMPETITORS:
            result = self.take_screenshot(competitor)
            if result:
                results.append(result)
            time.sleep(2)
        
        self.driver.quit()
        
        print("\n" + "="*50)
        print(f"✅ ЗАВЕРШЕНО! Обработано сайтов: {len(results)}/{len(COMPETITORS)}")
        print("="*50)
        return results