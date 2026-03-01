import speech_recognition as sr
import pyttsx3
import threading
import queue
import platform
import time
import os
import sys
import subprocess
from config import *


class VoiceEngine:
    """Голосовой движок с автоопределением и без эмодзи"""

    def __init__(self):
        print("🔄 Инициализация VoiceEngine...")

        # Настройка кодировки для Windows
        if platform.system() == "Windows":
            self._setup_windows_console()

        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()

        self.recognizer.energy_threshold = SILENCE_THRESHOLD
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8

        self.tts_engine = None
        self._init_tts_engine()

        self.command_queue = queue.Queue()
        self.speak_queue = queue.Queue()
        self.is_listening = False
        self.speak_thread_running = True

        self.speak_thread = threading.Thread(target=self._process_speak_queue, daemon=True)
        self.speak_thread.start()

        print("[OK] Голосовой движок инициализирован")

    def _setup_windows_console(self):
        """Настройка консоли Windows для UTF-8"""
        try:
            # Устанавливаем кодировку UTF-8 для консоли
            os.system("chcp 65001 > nul")
            # Включаем поддержку эмодзи (если есть)
            import ctypes
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
        except:
            pass

    def _init_tts_engine(self):
        """Инициализация TTS с проверкой голосов"""
        try:
            # Пробуем разные драйверы
            if platform.system() == "Windows":
                try:
                    self.tts_engine = pyttsx3.init(driverName='sapi5')
                except:
                    self.tts_engine = pyttsx3.init()
            else:
                self.tts_engine = pyttsx3.init()

            # Проверяем доступные голоса
            voices = self.tts_engine.getProperty('voices')
            print(f"📢 Доступно голосов: {len(voices)}")

            # Ищем русский голос
            russian_voice = None
            for voice in voices:
                voice_name = voice.name.lower()
                if any(word in voice_name for word in ['irina', 'russian', 'ru', 'елена', 'ольга']):
                    russian_voice = voice
                    print(f"✅ Найден русский голос: {voice.name}")
                    break

            if russian_voice:
                self.tts_engine.setProperty('voice', russian_voice.id)
            elif voices:
                # Если русского нет, используем любой голос
                self.tts_engine.setProperty('voice', voices[0].id)
                print(f"⚠️ Русский голос не найден, использую: {voices[0].name}")
                # Предупреждаем пользователя
                self._show_message(
                    "На компьютере не найден русский голос. Установите русский речевой движок в настройках Windows.")
            else:
                print("❌ Голоса не найдены!")
                self._show_message("Системные голоса не найдены. Будет использован только текстовый режим.")

            self.tts_engine.setProperty('rate', SPEECH_RATE)
            self.tts_engine.setProperty('volume', SPEECH_VOLUME)

        except Exception as e:
            print(f"❌ Ошибка TTS: {e}")
            self.tts_engine = None
            self._show_message(f"Ошибка голосового движка: {e}\nПрограмма будет работать в текстовом режиме.")

    def _show_message(self, text):
        """Показать сообщение пользователю (без эмодзи)"""
        print("\n" + "=" * 50)
        print(f"❗ {text}")
        print("=" * 50 + "\n")

        # Пробуем показать MessageBox на Windows
        if platform.system() == "Windows":
            try:
                import ctypes
                ctypes.windll.user32.MessageBoxW(0, text, "LabAssistant", 0)
            except:
                pass

    def _process_speak_queue(self):
        """Обработка очереди с защитой от ошибок"""
        while self.speak_thread_running:
            try:
                text = self.speak_queue.get(timeout=1)

                # Убираем эмодзи из текста
                text = self._remove_emoji(text)

                if self.tts_engine:
                    try:
                        self.tts_engine.say(text)
                        self.tts_engine.runAndWait()
                    except Exception as e:
                        print(f"❌ Ошибка воспроизведения: {e}")
                        print(f"   Текст: {text}")
                else:
                    print(f"🤖: {text}")

            except queue.Empty:
                pass
            except Exception as e:
                print(f"❌ Ошибка в потоке озвучки: {e}")

    def _remove_emoji(self, text):
        """Удаляет эмодзи из текста для совместимости"""
        # Простой способ: заменяем эмодзи на текст
        emoji_map = {
            '⚠️': '[ВНИМАНИЕ]',
            '✅': '[OK]',
            '❌': '[ОШИБКА]',
            '🔊': '[ЗВУК]',
            '🎤': '[МИКРОФОН]',
            '👤': '[ПОЛЬЗОВАТЕЛЬ]',
            '🤖': '[АССИСТЕНТ]',
            '🔥': '[ПОЖАР]',
            '📢': '[ГОЛОС]',
            '⚙️': '[НАСТРОЙКИ]',
            '⏱️': '[ТАЙМЕР]',
        }

        for emoji, replacement in emoji_map.items():
            text = text.replace(emoji, replacement)

        return text

    def speak(self, text):
        """Добавить текст в очередь"""
        # Очищаем от эмодзи для консоли
        clean_text = self._remove_emoji(text)
        print(f"🤖: {clean_text}")
        self.speak_queue.put(text)

    def listen(self):
        """Прослушивание с обработкой ошибок"""
        try:
            with self.microphone as source:
                print("[МИКРОФОН] Слушаю...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)

                try:
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                    print("[МИКРОФОН] Обработка...")

                    text = self.recognizer.recognize_google(audio, language="ru-RU").lower()
                    print(f"[ПОЛЬЗОВАТЕЛЬ]: {text}")
                    return text

                except sr.WaitTimeoutError:
                    print("[МИКРОФОН] Таймаут")
                    return None
                except sr.UnknownValueError:
                    print("[МИКРОФОН] Не удалось распознать")
                    return None
                except sr.RequestError as e:
                    print(f"[МИКРОФОН] Ошибка сервиса: {e}")
                    self._show_message("Ошибка подключения к сервису распознавания. Проверьте интернет.")
                    return None

        except Exception as e:
            print(f"[МИКРОФОН] Критическая ошибка: {e}")
            self._show_message(f"Ошибка микрофона: {e}\nПроверьте подключение микрофона.")
            return None

    def listen_for_wake_word(self):
        """Поиск слова активации"""
        import threading

        def listen_loop():
            try:
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            except:
                print("[ОШИБКА] Не удалось получить доступ к микрофону")
                self._show_message("Не удалось получить доступ к микрофону. Проверьте подключение.")
                return

            while self.is_listening:
                try:
                    with self.microphone as source:
                        audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=2)

                    text = self.recognizer.recognize_google(audio, language="ru-RU").lower()

                    for wake_word in WAKE_WORDS:
                        if wake_word in text:
                            self.speak("Слушаю вас")
                            time.sleep(1)
                            command = self.listen()
                            if command:
                                self.command_queue.put(command)
                            break

                except sr.WaitTimeoutError:
                    pass
                except sr.UnknownValueError:
                    pass
                except Exception as e:
                    print(f"Ошибка в цикле: {e}")
                    time.sleep(1)

        self.is_listening = True
        listener_thread = threading.Thread(target=listen_loop, daemon=True)
        listener_thread.start()
        print("[OK] Поиск слова активации запущен")

    def stop_listening(self):
        """Остановка"""
        self.is_listening = False
        self.speak_thread_running = False