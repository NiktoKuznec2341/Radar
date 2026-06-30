import asyncio
import os
import random
import time
from pathlib import Path
import edge_tts
from moviepy import VideoFileClip, AudioFileClip, ColorClip, ImageClip, CompositeVideoClip, CompositeAudioClip
from PIL import Image, ImageDraw, ImageFont
from radar.config import DATA_DIR
from radar.music_manager import MusicManager
class VideoCreator:
    """Модуль автоматической сборки AI-видеороликов со звуковым дизайном, уникальным фоном и субтитрами"""
    def __init__(self):
        self.output_dir = DATA_DIR / "videos"
        self.output_dir.mkdir(exist_ok=True)
        self.music_manager = MusicManager()
        self._clean_old_videos()  # Запуск авточистки при старте

    def _clean_old_videos(self):
        """Удаляет видео, которые были созданы более 2 дней назад"""
        now = time.time()
        cutoff = now - (2 * 24 * 60 * 60)  # 2 дня в секундах
        
        for file_path in self.output_dir.glob("*.mp4"):
            if file_path.stat().st_mtime < cutoff:
                try:
                    file_path.unlink()
                    print(f"   ♻️ Удалено старое видео из кэша: {file_path.name}")
                except Exception:
                    pass

    def _parse_ai_analysis(self, ai_analysis: str) -> tuple:
        """Разбивает ответ ИИ на Хук, Текст для озвучки и Музыкальную атмосферу"""
        hook = "ГОРЯЧИЙ ТРЕНД"
        voice_text = "Посмотри на этот крутой проект на GitHub!"
        mood = "CYBERPUNK"
        
        try:
            lines = [line.strip() for line in ai_analysis.split("\n") if line.strip()]
            current_block = None
            hook_lines = []
            voice_lines = []
            mood_lines = []
            
            for line in lines:
                if "ХУК:" in line:
                    current_block = "hook"
                    continue
                elif "ТЕКСТ ДЛЯ ОЗВУЧКИ:" in line:
                    current_block = "voice"
                    continue
                elif "АТМОСФЕРА:" in line:
                    current_block = "mood"
                    continue
                
                if current_block == "hook":
                    hook_lines.append(line)
                elif current_block == "voice":
                    voice_lines.append(line)
                elif current_block == "mood":
                    mood_lines.append(line)
            
            if hook_lines:
                hook = " ".join(hook_lines).replace("[", "").replace("]", "")
            if voice_lines:
                voice_text = " ".join(voice_lines).replace("[", "").replace("]", "")
            if mood_lines:
                raw_mood = "".join(mood_lines).upper()
                for available_mood in ["CYBERPUNK", "BUSINESS", "HYPE"]:
                    if available_mood in raw_mood:
                        mood = available_mood
                        break
        except Exception:
            pass
            
        return hook, voice_text, mood

    def _create_text_banner(self, text: str, output_path: Path):
        """Создает верхнюю графическую плашку с вирусным хуком"""
        img_w, img_h = 1080, 1920
        img = Image.new("RGBA", (img_w, img_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        pad_x, pad_y = 40, 30
        rect_y1, rect_y2 = 250, 420
        draw.rectangle([pad_x, rect_y1, img_w - pad_x, rect_y2], fill=(255, 0, 128, 230))
        
        try:
            font = ImageFont.truetype("arial.ttf", 54)
        except IOError:
            font = ImageFont.load_default()
            
        text_box = draw.textbbox((0, 0), text, font=font)
        text_w = text_box[2] - text_box[0]
        text_h = text_box[3] - text_box[1]
        
        x = (img_w - text_w) // 2
        y = rect_y1 + (rect_y2 - rect_y1 - text_h) // 2 - 5
        
        draw.text((x, y), text, fill=(255, 255, 255), font=font)
        img.save(output_path)

    async def _generate_speech(self, text: str, audio_path: Path):
        """Синтезирует голос робота во временный файл"""
        communicate = edge_tts.Communicate(text, "ru-RU-DmitryNeural")
        await communicate.save(audio_path)

    def _create_subtitles_clips(self, text: str, duration: float):
        """Создает динамические субтитры, разбивая текст по 3-4 слова по центру экрана"""
        words = text.split()
        clips = []
        words_per_frame = 3
        
        time_per_word = duration / max(len(words), 1)
        
        for i in range(0, len(words), words_per_frame):
            phrase = " ".join(words[i:i+words_per_frame]).upper()
            start_t = i * time_per_word
            end_t = min(start_t + (words_per_frame * time_per_word), duration)
            
            img_w, img_h = 1080, 1920
            img = Image.new("RGBA", (img_w, img_h), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            try:
                font = ImageFont.truetype("arial.ttf", 68)
            except IOError:
                font = ImageFont.load_default()
                
            text_box = draw.textbbox((0, 0), phrase, font=font)
            text_w = text_box[2] - text_box[0]
            text_h = text_box[3] - text_box[1]
            
            x = (img_w - text_w) // 2
            y = (img_h - text_h) // 2  # Строго по центру экрана
            
            # Отрисовка жирной черной обводки текста для читаемости на любом фоне
            for adj in [(-3,-3), (-3,3), (3,-3), (3,3), (-3,0), (3,0), (0,-3), (0,3)]:
                draw.text((x+adj[0], y+adj[1]), phrase, fill=(0, 0, 0), font=font)
                
            # Основной текст неонового желтого цвета
            draw.text((x, y), phrase, fill=(255, 230, 0), font=font)
            
            temp_img_path = self.output_dir / f"temp_sub_{i}.png"
            img.save(temp_img_path)
            
            txt_clip = (ImageClip(str(temp_img_path))
                        .with_start(start_t)
                        .with_duration(end_t - start_t))
            clips.append((txt_clip, temp_img_path))
            
        return clips

    def create_shorts(self, project: dict):
        name = project["name"]
        ai_analysis = project.get("ai_analysis", "")
        
        hook_text, voice_text, mood = self._parse_ai_analysis(ai_analysis)
        
        audio_path = self.output_dir / f"{name}_voice.mp3"
        banner_path = self.output_dir / f"{name}_banner.png"
        video_path = self.output_dir / f"{name}_shorts.mp4"
        
        if audio_path.exists(): os.remove(audio_path)
        
        voice_clip = None
        music_clip = None
        final_audio = None
        base_video = None
        text_clip = None
        final_clip = None
        sub_info_list = []
        
        try:
            print(f"   [Голос] Озвучиваем текст для {name}...")
            asyncio.run(self._generate_speech(voice_text, audio_path))
            
            print(f"   [Музыка] ИИ подобрал звуковую атмосферу: {mood}")
            music_track_path = self.music_manager.get_track_for_mood(mood)
            
            self._create_text_banner(hook_text, banner_path)
            
            voice_clip = AudioFileClip(str(audio_path))
            duration = voice_clip.duration
            
            audio_layers = [voice_clip]
            if music_track_path and music_track_path.exists():
                raw_music = AudioFileClip(str(music_track_path))
                start_time = random.uniform(0, max(0, raw_music.duration - duration - 2))
                music_clip = raw_music.subclipped(start_time, start_time + duration).with_volume_scaled(0.15)
                audio_layers.append(music_clip)
                
            final_audio = CompositeAudioClip(audio_layers)
            
            # --- УНИКАЛЬНЫЙ ЦВЕТНОЙ ФОН В ЗАВИСИМОСТИ ОТ НАСТРОЕНИЯ ПРОЕКТА ---
            mood_colors = {
                "CYBERPUNK": (25, 12, 43),   # Глубокий темно-фиолетовый неоновый тон
                "BUSINESS": (12, 28, 51),    # Строгий темно-синий IT тон
                "HYPE": (54, 8, 22)          # Взрывной бордово-красный
            }
            bg_color = mood_colors.get(mood.upper(), (20, 20, 20))
            
            # Создаем чистый холст нужной длины
            base_video = ColorClip(size=(1080, 1920), color=bg_color, duration=duration)
            base_video = base_video.with_audio(final_audio)
            
            # Добавляем верхний баннер-хук
            text_clip = ImageClip(str(banner_path)).with_duration(base_video.duration)
            
            # Генерируем субтитры посередине
            sub_info_list = self._create_subtitles_clips(voice_text, duration)
            sub_clips = [item[0] for item in sub_info_list]
            
            # Накладываем слои: Базовое видео + Баннер + Все субтитры
            final_clip = CompositeVideoClip([base_video, text_clip] + sub_clips)
            
            print(f"   [Рендер] Кодируем финальный AI-Shorts со звуковым дизайном...")
            final_clip.write_videofile(
                str(video_path),
                fps=24,
                codec="libx264",
                audio_codec="aac",
                logger=None
            )
            print(f"   ✅ Видео полностью готово: {video_path}\n")
            return video_path
            
        except Exception as e:
            print(f"   ❌ Критическая ошибка при сборке ролика {name}: {e}")
            raise e
            
        finally:
            if voice_clip: voice_clip.close()
            if music_clip: music_clip.close()
            if final_audio: final_audio.close()
            if base_video: base_video.close()
            if text_clip: text_clip.close()
            if final_clip: final_clip.close()
            
            # Удаляем временные png-картинки сгенерированных субтитров
            for _, img_p in sub_info_list:
                if img_p.exists():
                    try: os.remove(img_p)
                    except: pass
                    
            if audio_path.exists():
                try: os.remove(audio_path)
                except: pass
            if banner_path.exists():
                try: os.remove(banner_path)
                except: pass