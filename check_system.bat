@echo off
chcp 65001 >nul
title Проверка системы LabAssistant
color 0A

echo ========================================
echo    ПРОВЕРКА СИСТЕМЫ LabAssistant
echo ========================================
echo.

echo [1/4] Проверка наличия Visual C++ Redistributable...
reg query "HKLM\SOFTWARE\Microsoft\VisualStudio\14.0\VC\Runtimes\x64" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Visual C++ Redistributable установлен
) else (
    echo [WARN] Visual C++ Redistributable не найден
    echo Скачайте: https://aka.ms/vs/17/release/vc_redist.x64.exe
)

echo.
echo [2/4] Проверка русского голоса...
powershell -Command "Add-Type -AssemblyName System.Speech; $synth = New-Object System.Speech.Synthesis.SpeechSynthesizer; $synth.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Name -like '*irina*' -or $_.VoiceInfo.Name -like '*russian*' } | ForEach-Object { Write-Host 'Найден: ' $_.VoiceInfo.Name }"
if %errorlevel% equ 0 (
    echo [OK] Русский голос найден
) else (
    echo [WARN] Русский голос не найден
    echo Установите: Параметры → Время и язык → Речь → Добавить голоса
)

echo.
echo [3/4] Проверка микрофона...
powershell -Command "Get-WmiObject Win32_SoundDevice | Where-Object { $_.Name -like '*микрофон*' -or $_.Name -like '*microphone*' } | ForEach-Object { Write-Host 'Найден: ' $_.Name }"
if %errorlevel% equ 0 (
    echo [OK] Микрофон найден
) else (
    echo [WARN] Микрофон не обнаружен
)

echo.
echo [4/4] Проверка интернета...
ping -n 2 google.com >nul
if %errorlevel% equ 0 (
    echo [OK] Интернет доступен
) else (
    echo [WARN] Нет подключения к интернету
)

echo.
echo ========================================
echo.
echo Нажмите любую клавишу для запуска программы...
pause >nul
start LabAssistant.exe