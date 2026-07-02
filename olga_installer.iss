; Olga English Coach — Inno Setup Installer Script
; Compile with Inno Setup (https://jrsoftware.org/isinfo.php)
; This creates a professional Windows installer.
; The app's built-in wizard handles Ollama + AI model download on first launch.
; Python is bundled inside the EXE by PyInstaller — no pre-install needed.

#define MyAppName "Olga English Coach"
#define MyAppVersion "2.1.1"
#define MyAppPublisher "Olga English Coach"
#define MyAppURL "https://olga-english-coach.com"
#define MyAppExeName "OlgaEnglishCoach.exe"

[Setup]
AppId={{OLGA-ENGLISH-COACH-2024}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
DefaultDirName={autopf}\OlgaEnglishCoach
DefaultGroupName=Olga English Coach
DisableProgramGroupPage=yes
OutputDir=installer_output
OutputBaseFilename=OlgaEnglishCoach-Setup-{#MyAppVersion}
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
ArchitecturesAllowed=x64
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
SetupIconFile=assets\icon.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
DisableWelcomePage=no
DisableReadyPage=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; Single-file EXE (Python + all deps bundled inside by PyInstaller)
Source: "dist\OlgaEnglishCoach.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Olga English Coach"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{commondesktop}\Olga English Coach"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
; Launch app after install — built-in wizard downloads Ollama + model automatically
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"

[Code]
function InitializeSetup(): Boolean;
begin
  Result := True;
end;
