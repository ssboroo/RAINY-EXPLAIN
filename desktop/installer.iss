[Setup]
AppId={{68D64B11-BBAB-47FB-92AE-7CACDB7769D9}
AppName=Rainy Video Studio
AppVersion=2.1.0
AppPublisher=Rainy Explain
VersionInfoVersion=2.1.0.0
DefaultDirName={localappdata}\Programs\RainyVideoStudio
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\release
OutputBaseFilename=Rainy-Video-Studio-2.1-Setup-x64
SetupIconFile=..\studio.ico
UninstallDisplayIcon={app}\RAINY-Video-Studio.exe
Compression=lzma2/fast
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes
[Tasks]
Name: desktopicon; Description: "Create a desktop shortcut"; GroupDescription: "Shortcuts"
[Files]
Source: "..\dist\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autoprograms}\Rainy Video Studio"; Filename: "{app}\RAINY-Video-Studio.exe"; WorkingDir: "{userdocs}"
Name: "{autodesktop}\Rainy Video Studio"; Filename: "{app}\RAINY-Video-Studio.exe"; WorkingDir: "{userdocs}"; Tasks: desktopicon
[Run]
Filename: "{app}\RAINY-Video-Studio.exe"; Description: "Open Rainy Video Studio"; WorkingDir: "{userdocs}"; Flags: nowait postinstall skipifsilent
