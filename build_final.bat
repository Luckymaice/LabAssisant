@echo off
chcp 65001 >nul
title СБОРКА LabAssistant
color 0A

echo ========================================
echo    СБОРКА LabAssistant В EXE
echo ========================================
echo.

echo [1/4] Проверка наличия виртуального окружения...
if not exist "venv_for_exe" (
    echo Создаю виртуальное окружение...
    python -m venv venv_for_exe
)

echo [2/4] Активация виртуального окружения...
call venv_for_exe\Scripts\activate.bat

echo [3/4] Установка библиотек...
pip install --upgrade pip
pip install pyttsx3
pip install SpeechRecognition
pip install PyAudio
pip install pyinstaller

echo [4/4] Создание EXE файла...
echo Очистка старых файлов...
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul
del *.spec 2>nul

echo Запуск PyInstaller...
pyinstaller --onefile ^
            --name="LabAssistant" ^
            --console ^
            --hidden-import=pyttsx3 ^
            --hidden-import=pyttsx3.drivers ^
            --hidden-import=pyttsx3.drivers.sapi5 ^
            --hidden-import=speech_recognition ^
            --hidden-import=pyaudio ^
            main.py

echo.
echo ========================================
if exist "dist\LabAssistant.exe" (
    echo ✅ УСПЕХ! EXE файл создан!
    echo.
    echo 📁 Расположение: dist\LabAssistant.exe
    echo 📦 Размер:
    dir dist\LabAssistant.exe
) else (
    echo ❌ ОШИБКА: EXE файл не создан!
    echo Проверь сообщения об ошибках выше.
)
echo ========================================
pause