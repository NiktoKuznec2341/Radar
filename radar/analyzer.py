import os
from google import genai
from radar.config import GEMINI_API_KEY

class ProjectAnalyzer:
    """Модуль анализа проектов и генерации контента через официальный Gemini API"""
    def __init__(self):
        # Принудительная проверка ключа
        if not GEMINI_API_KEY or len(GEMINI_API_KEY) < 30:
            raise ValueError(f"❌ Ключ выглядит неверно! Длина: {len(GEMINI_API_KEY)}")
        
        # Передаем ключ напрямую, без использования глобальной переменной, 
        # чтобы исключить любые проблемы с загрузкой окружения
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        
        # Важно: используем только существующую модель
        self.model_name = "gemini-2.5-flash" 
        print(f"✅ Анализатор инициализирован с моделью {self.model_name}")
    def analyze_project(self, project: dict) -> dict:
        """Формирует точечный промпт для создания вирусного сценария ролика"""
        
       prompt = f"""
        Ты — топовый продюсер ИИ-контента в TikTok и Reels. Твоя задача — превратить сухой IT-проект в массовый хайп.
        Напиши сценарий для ролика до 30 секунд по проекту: {project['name']}.
        Описание проекта: {project['description']}
        
        Дополнительная информация:
        {project.get("opportunity", "")}
        
        Текст должен быть максимально кликабельным, вызывающим эмоции (шок, любопытство, жажда заработка).
        
        Ответь строго в таком формате, не меняя заголовки блоков и не добавляя ничего лишнего:
        
        ХУК:
        [Здесь 2-4 слова крупным капсом. Самая жесткая зацепка. Например: СЕКРЕТНЫЙ СОФТ ХАКЕРОВ]
        
        ТЕКСТ ДЛЯ ОЗВУЧКИ:
        [Динамичный текст для начитки голосом на 3-4 предложения. Начни с проблемы, дай решение через этот софт]
        
        АТМОСФЕРА:
        [Укажи строго ОДНО слово из трех на выбор, которое лучше всего подходит под тему проекта: CYBERPUNK, BUSINESS или HYPE]
        """
        
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            project["ai_analysis"] = response.text
        except Exception as e:
            print(f"   ⚠️ Ошибка Gemini API: {e}")
            project["ai_analysis"] = "ХУК:\nКРУТОЙ ИНСТРУМЕНТ\n\nТЕКСТ ДЛЯ ОЗВУЧКИ:\nПосмотри на этот репозиторий на гитхаб. Он точно упростит твою работу.\n\nАТМОСФЕРА:\nCYBERPUNK"
            
        return project