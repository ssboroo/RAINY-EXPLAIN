[Setup]
AppId=RainyExplainStudio5
AppName=Rainy Explain Studio
AppPublisher=Rainy Studio
AppVersion=5.0.0
DefaultDirName={localappdata}\Programs\Rainy Explain Studio 5
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DisableProgramGroupPage=yes
OutputDir=..\release
OutputBaseFilename=Rainy-Explain-Studio-5.0-x64-Setup
WizardStyle=modern
Compression=lzma2/fast
SolidCompression=yes
UninstallDisplayIcon={app}\Rainy-Explain.exe
[Files]
Source: "..\package\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autoprograms}\Rainy Explain Studio 5"; Filename: "{app}\Rainy-Explain.exe"
Name: "{autodesktop}\Rainy Explain Studio 5"; Filename: "{app}\Rainy-Explain.exe"
[Run]
Filename: "{app}\Rainy-Explain.exe"; Flags: nowait postinstall skipifsilent
