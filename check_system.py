import sys
import platform
import subprocess
import ctypes


def check_windows_compatibility():
    """Проверка системных требований"""

    print("\n" + "=" * 50)
    print("ПРОВЕРКА СИСТЕМЫ ДЛЯ LabAssistant")
    print("=" * 50)

    # Проверка ОС
    print(f"\n🖥️ Операционная система: {platform.system()} {platform.release()}")

    # Проверка архитектуры
    print(f"📐 Архитектура: {platform.architecture()[0]}")

    # Проверка прав администратора
    try:
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
        print(f"👑 Права администратора: {'Да' if is_admin else 'Нет (некоторые функции могут не работать)'}")
    except:
        pass

    # Проверка русского голоса
    print("\n🔊 Проверка голосового движка...")
    try:
        import pyttsx3
        engine = pyttsx3.init()
        voices = engine.getProperty('voices')

        russian_voice = False
        for voice in voices:
            if 'irina' in voice.name.lower() or 'russian' in voice.name.lower():
                russian_voice = True
                print(f"✅ Найден русский голос: {voice.name}")
                break

        if not russian_voice:
            print("❌ Русский голос не найден!")
            print("   Установите: Параметры → Время и язык → Речь → Добавить голоса")
    except Exception as e:
        print(f"❌ Ошибка проверки голоса: {e}")

    # Проверка микрофона
    print("\n🎤 Проверка микрофона...")
    try:
        import speech_recognition as sr
        r = sr.Recognizer()
        with sr.Microphone() as source:
            print("   Микрофон доступен")
            r.adjust_for_ambient_noise(source, duration=1)
            print("   Уровень шума: ok")
    except Exception as e:
        print(f"❌ Ошибка микрофона: {e}")

    # Проверка интернета
    print("\n🌐 Проверка интернета...")
    import socket
    try:
        socket.create_connection(("8.8.8.8", 53), timeout=3)
        print("✅ Интернет доступен")
    except OSError:
        print("❌ Нет подключения к интернету")
        print("   Распознавание голоса не будет работать!")

    print("\n" + "=" * 50)
    print("РЕКОМЕНДАЦИИ:")
    print("=" * 50)
    print("1. Установите русский голос в настройках Windows")
    print("2. Подключите микрофон")
    print("3. Убедитесь в наличии интернета")
    print("4. При проблемах запустите от имени администратора")
    print("=" * 50 + "\n")

    input("Нажмите Enter для продолжения...")


if __name__ == "__main__":
    check_windows_compatibility()