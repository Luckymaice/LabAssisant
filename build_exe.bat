@echo off
chcp 65001 >nul
title ФИНАЛЬНАЯ СБОРКА LabAssistant
color 0A

echo ========================================
echo    ФИНАЛЬНАЯ СБОРКА LabAssistant
echo ========================================
echo.

echo [1/6] Очистка старых файлов...
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul
del *.spec 2>nul

echo [2/6] Создание EXE...
pyinstaller --onefile ^
            --name="LabAssistant" ^
            --console ^
            --hidden-import=pyttsx3 ^
            --hidden-import=pyttsx3.drivers ^
            --hidden-import=pyttsx3.drivers.sapi5 ^
            --hidden-import=speech_recognition ^
            --hidden-import=pyaudio ^
            --collect-all pyttsx3 ^
            --collect-all speech_recognition ^
            --add-data "knowledge_base.py;." ^
            --add-data "emergency_protocols.py;." ^
            --add-data "config.py;." ^
            main.py

echo [3/6] Создание дополнительных файлов...
copy check_system.bat dist\
copy README.txt dist\


echo [5/6] Создание ZIP архива...
powershell -Command "Compress-Archive -Path 'dist\*' -DestinationPath 'LabAssistant_Portable.zip' -Force"

echo [6/6] Готово!
echo.
echo Файлы созданы:
echo   - dist\LabAssistant.exe
echo   - dist\check_system.bat
echo   - dist\README.txt
echo   - LabAssistant_Portable.zip
echo.
pause