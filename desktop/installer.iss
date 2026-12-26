[Setup]
AppId={{68D64B11-BBAB-47FB-92AE-7CACDB7769D9}
AppName=RAINY EXPLAIN 6.0 Commercial
AppVersion=6.0.0
AppPublisher=Boroo Boldkhuu
AppCopyright=Copyright (C) 2026 Boroo Boldkhuu
LicenseFile=..\dist\EULA.txt
VersionInfoVersion=6.0.0.0
DefaultDirName={localappdata}\Programs\RainyVideoStudio
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\release
OutputBaseFilename=Rainy-Explain-6.0-Commercial-Setup-x64
SetupIconFile=..\studio.ico
UninstallDisplayIcon={app}\RAINY-Video-Studio.exe
Compression=lzma2/max
SolidCompression=yes
LZMADictionarySize=32768
LZMAUseSeparateProcess=yes
WizardStyle=modern
DisableProgramGroupPage=yes
[Tasks]
Name: desktopicon; Description: "Create a desktop shortcut"; GroupDescription: "Shortcuts"
[Files]
Source: "..\dist\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autoprograms}\RAINY EXPLAIN"; Filename: "{app}\RAINY-Video-Studio.exe"; WorkingDir: "{userdocs}"
Name: "{autodesktop}\RAINY EXPLAIN"; Filename: "{app}\RAINY-Video-Studio.exe"; WorkingDir: "{userdocs}"; Tasks: desktopicon
Name: "{autoprograms}\RAINY EXPLAIN • Лиценз"; Filename: "{app}\RAINY-Video-Studio.exe"; Parameters: "--license"; WorkingDir: "{userdocs}"
[Run]
Filename: "{app}\RAINY-Video-Studio.exe"; Description: "Open RAINY EXPLAIN"; WorkingDir: "{userdocs}"; Flags: nowait postinstall skipifsilent
