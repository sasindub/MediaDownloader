; Inno Setup script. Build with packaging\build_windows.ps1, which passes
; the version in.
#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
AppId={{5B0C7C0E-6D0B-4C5B-9B5E-7E1B6B1F2A77}
AppName=TrendyKey
AppVersion={#AppVersion}
AppPublisher=Sasindu Bandara
AppPublisherURL=https://sasindubandara.online/trendykey
DefaultDirName={autopf}\TrendyKey
DisableProgramGroupPage=yes
OutputDir=..\dist
OutputBaseFilename=TrendyKey-Windows-Setup
SetupIconFile=..\assets\icon.ico
UninstallDisplayIcon={app}\TrendyKey.exe
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
; Per user install, so no administrator prompt
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=no

[Tasks]
Name: "startup"; Description: "Start TrendyKey when I sign in"
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Files]
Source: "..\dist\TrendyKey.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\TrendyKey"; Filename: "{app}\TrendyKey.exe"
Name: "{autodesktop}\TrendyKey"; Filename: "{app}\TrendyKey.exe"; Tasks: desktopicon

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "TrendyKey"; ValueData: """{app}\TrendyKey.exe"""; Tasks: startup
; The app can switch this on later by itself, so always clean it up.
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: none; ValueName: "TrendyKey"; Flags: uninsdeletevalue

[Run]
Filename: "{app}\TrendyKey.exe"; Description: "Start TrendyKey now"; Flags: nowait postinstall skipifsilent

[UninstallRun]
Filename: "{sys}\taskkill.exe"; Parameters: "/F /IM TrendyKey.exe"; Flags: runhidden; RunOnceId: "StopTrendyKey"

[Code]
{ The tray app has no window to close, so stop it before replacing it. }
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Code: Integer;
begin
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /IM TrendyKey.exe', '', SW_HIDE, ewWaitUntilTerminated, Code);
  Sleep(500);
  Result := '';
end;
