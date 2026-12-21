[Setup]
AppId={{68D64B11-BBAB-47FB-92AE-7CACDB7769D9}
AppName=Rainy Explain
AppVersion=1.1.0
AppPublisher=Rainy Explain
DefaultDirName={localappdata}\Programs\RainyExplain
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\release
OutputBaseFilename=Rainy-Explain-Setup-x64
SetupIconFile=rainy.ico
UninstallDisplayIcon={app}\RainyExplain.exe
Compression=lzma2/fast
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes
[Files]
Source: "..\dist\RainyExplain\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autoprograms}\Rainy Explain"; Filename: "{app}\RainyExplain.exe"
Name: "{autodesktop}\Rainy Explain"; Filename: "{app}\RainyExplain.exe"
[Run]
Filename: "{app}\RainyExplain.exe"; Description: "Open Rainy Explain"; Flags: nowait postinstall skipifsilent
