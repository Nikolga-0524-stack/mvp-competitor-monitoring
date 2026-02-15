"""
Сервис анализа текста через GigaChat API
Использует ваши ключи из .env: GIGACHAT_CLIENT_ID, GIGACHAT_CLIENT_SECRET
"""
import os
import base64
import json
import requests
from dotenv import load_dotenv
import urllib3
import uuid

# Отключаем предупреждения SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
load_dotenv()

class GigaChatService:
    def __init__(self):
        self.client_id = os.getenv("GIGACHAT_CLIENT_ID")
        self.client_secret = os.getenv("GIGACHAT_CLIENT_SECRET")
        self.auth_url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
        self.api_url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"
        self.access_token = None

        if not self.client_id or not self.client_secret:
            raise ValueError("❌ Не найдены GIGACHAT_CLIENT_ID или GIGACHAT_CLIENT_SECRET в .env")
        
        print("✅ GigaChat сервис инициализирован")
        print(f"  • Client ID: {self.client_id[:4]}...{self.client_id[-4:]}")
        print(f"  • Client Secret: {'*' * 10}...{self.client_secret[-4:]}")
    
    def get_access_token(self):
        """Получение токена доступа к GigaChat API"""
        rq_uid = str(uuid.uuid4())
        credentials = f"{self.client_id}:{self.client_secret}"
        auth_header = base64.b64encode(credentials.encode('utf-8')).decode('utf-8')
        
        headers = {
            "Authorization": f"Basic {auth_header}",
            "RqUID": rq_uid,
            "Content-Type": "application/x-www-form-urlencoded"
        }
        
        data = {"scope": "GIGACHAT_API_PERS"}
        
        try:
            response = requests.post(
                self.auth_url,
                headers=headers,
                data=data,
                verify=False,
                timeout=10
            )
            
            if response.status_code == 200:
                self.access_token = response.json()["access_token"]
                return self.access_token
            else:
                raise Exception(f"Статус {response.status_code}: {response.text}")
                
        except Exception as e:
            raise Exception(f"❌ Не удалось авторизоваться. Ошибка: {str(e)}")
    
    def analyze_text(self, text: str, niche: str = "онлайн-курсы"):
        """Анализ распознанного текста через GigaChat"""
        if not self.access_token:
            self.get_access_token()
        
        prompt = f"""
Проанализируй сайт конкурента в нише "{niche}" на основе текста:
{{
  "content": {text[:3000]}
}}

Оцени по шкалам 1-10:
- Дизайн и визуальная привлекательность
- Удобство навигации
- Качество контента
- Призывы к действию

Верни краткий анализ на русском языке.
"""
        
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": "GigaChat",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 2000
        }
        
        try:
            response = requests.post(
                self.api_url,
                headers=headers,
                json=data,
                verify=False,
                timeout=30
            )
            
            if response.status_code == 401:
                self.get_access_token()
                headers["Authorization"] = f"Bearer {self.access_token}"
                response = requests.post(
                    self.api_url,
                    headers=headers,
                    json=data,
                    verify=False,
                    timeout=30
                )
            
            if response.status_code != 200:
                return f"❌ Ошибка API ({response.status_code}): {response.text}"
            
            return response.json()["choices"][0]["message"]["content"]
            
        except Exception as e:
            return f"❌ Ошибка запроса: {str(e)}"

# Глобальный экземпляр
giga_service = GigaChatService()