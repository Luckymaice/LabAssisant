#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
LabAssist - Умный голосовой помощник для лаборатории
Версия: MVP 1.0
"""

import time
import sys
from voice_engine import VoiceEngine
from commands import CommandProcessor
from config import ASSISTANT_NAME


def print_banner():
    """Вывод приветственного баннера"""
    banner = f"""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║     🤖 {ASSISTANT_NAME} v1.0                             ║
    ║     Умный голосовой помощник для лаборатории             ║
    ║                                                          ║
    ║     Команды:                                             ║
    ║     • Скажите "лаба" или "ассистент" для активации       ║
    ║     • "помощь" - список всех команд                      ║
    ║     • "пока" - завершение работы                         ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    """
    print(banner)


def check_dependencies():
    """Проверка установленных библиотек"""
    required = ['speech_recognition', 'pyttsx3', 'pyaudio']
    missing = []

    for package in required:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing.append(package)

    if missing:
        print("❌ Отсутствуют необходимые библиотеки:")
        for package in missing:
            print(f"   - {package}")
        print("\nУстановите их командой:")
        print(f"pip install {' '.join(missing)}")
        return False

    return True


def main():
    """Главная функция"""

    print_banner()

    # Проверка зависимостей
    if not check_dependencies():
        input("\nНажмите Enter для выхода...")
        sys.exit(1)

    print("\n🔄 Инициализация системы...")

    try:
        # Создаем экземпляры классов
        voice = VoiceEngine()
        processor = CommandProcessor(voice)

        # Приветствие
        voice.speak(f"{ASSISTANT_NAME} запущен. Я помогу вам в работе с лабораторией.")
        voice.speak("Скажите 'помощь' для списка команд, или назовите моё имя для активации.")

        # Запускаем прослушивание фонового слова
        voice.listen_for_wake_word()

        print("\n✅ Система готова к работе. Ожидаю команд...\n")
        print("─" * 50)

        # Основной цикл обработки команд
        while voice.is_listening:
            try:
                # Проверяем очередь команд
                if not voice.command_queue.empty():
                    command = voice.command_queue.get()
                    processor.process(command)

                time.sleep(0.1)  # Небольшая задержка для снижения нагрузки

            except KeyboardInterrupt:
                print("\n\n🛑 Получен сигнал остановки...")
                break
            except Exception as e:
                print(f"❌ Ошибка: {e}")
                continue

        voice.speak("Завершение работы.")
        print("\n👋 Программа завершена.")

    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
        input("\nНажмите Enter для выхода...")


if __name__ == "__main__":
    main()