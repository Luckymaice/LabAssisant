[Setup]
AppName=LabAssistant
AppVersion=1.0
DefaultDirName={pf}\LabAssistant
DefaultGroupName=LabAssistant
UninstallDisplayIcon={app}\LabAssistant.exe
Compression=lzma2
SolidCompression=yes
OutputDir=installer
OutputBaseFilename=LabAssistant_Setup

[Files]
Source: "dist\LabAssistant.exe"; DestDir: "{app}"
Source: "check_system.bat"; DestDir: "{app}"
Source: "README.txt"; DestDir: "{app}"
Source: "vc_redist.x64.exe"; DestDir: "{tmp}"; Flags: deleteafterinstall

[Icons]
Name: "{group}\LabAssistant"; Filename: "{app}\LabAssistant.exe"
Name: "{group}\Проверка системы"; Filename: "{app}\check_system.bat"
Name: "{group}\Uninstall LabAssistant"; Filename: "{uninstallexe}"
Name: "{commondesktop}\LabAssistant"; Filename: "{app}\LabAssistant.exe"

[Run]
Filename: "{tmp}\vc_redist.x64.exe"; Parameters: "/quiet /norestart"; StatusMsg: "Установка Visual C++ Redistributable..."; Flags: skipifdoesntexist
Filename: "{app}\LabAssistant.exe"; Description: "Запустить LabAssistant"; Flags: postinstall nowait skipifsilent

[Code]
procedure InitializeWizard();
begin
  MsgBox('LabAssistant будет установлен на ваш компьютер.' + #13#10 +
         'Убедитесь, что:' + #13#10 +
         '1. Микрофон подключен и работает' + #13#10 +
         '2. Есть доступ к интернету' + #13#10 +
         '3. Windows обновлена до последней версии',
         mbInformation, MB_OK);
end;