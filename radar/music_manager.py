import os
import random
from pathlib import Path
import urllib.request
from radar.config import DATA_DIR

class MusicManager:
    """Модуль автономной загрузки, кэширования и подбора фоновой музыки"""
    def __init__(self):
        self.music_dir = DATA_DIR / "music"
        self.music_dir.mkdir(exist_ok=True)
        
        # База прямых качественных URL-ссылок на треки без авторских прав (Creative Commons)
        self.ONLINE_LIBRARY = {
            "CYBERPUNK": [
                "https://actions.google.com/sounds/v1/science_fiction/industrial_cinematic.ogg",
                "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-4.mp3"
            ],
            "BUSINESS": [
                "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
                "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-8.mp3"
            ],
            "HYPE": [
                "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3",
                "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-6.mp3"
            ]
        }

    def get_track_for_mood(self, mood: str) -> Path:
        """Возвращает путь к треку. Если трека нет локально — качает его из сети"""
        # Приводим к верхнему регистру и проверяем на валидность
        mood = mood.upper().strip()
        if mood not in self.ONLINE_LIBRARY:
            mood = "CYBERPUNK" # Защита от сбоев ИИ
            
        mood_folder = self.music_dir / mood.lower()
        mood_folder.mkdir(exist_ok=True)
        
        # Смотрим, есть ли уже скачанные треки в этой папке
        local_tracks = list(mood_folder.glob("*.mp3")) + list(mood_folder.glob("*.ogg"))
        
        # Если локально пусто — качаем случайный трек для этого настроения из интернета
        if not local_tracks:
            print(f"   [Музыка] В Кэше нет треков для жанра {mood}. Качаем из сети...")
            url = random.choice(self.ONLINE_LIBRARY[mood])
            
            # Извлекаем расширение файла из ссылки
            ext = ".mp3" if url.endswith(".mp3") else ".ogg"
            filename = f"track_{random.randint(100, 999)}{ext}"
            output_path = mood_folder / filename
            
            try:
                # Настройка юзер-агента, чтобы сервера не блокировали бота
                req = urllib.request.Request(
                    url, 
                    headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
                )
                with urllib.request.urlopen(req) as response, open(output_path, 'wb') as out_file:
                    out_file.write(response.read())
                print(f"   [Музыка] Успешно скачано и кэшировано: {filename}")
                return output_path
            except Exception as e:
                print(f"   ⚠️ Ошибка скачивания музыки: {e}. Видео соберется без фона.")
                return None
                
        # Если треки уже есть в кэше — берем случайный из них
        chosen_track = random.choice(local_tracks)
        print(f"   [Музыка] Взят трек из локального кэша: {chosen_track.name}")
        return chosen_track