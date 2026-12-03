#define MyAppName "Local AI Studio"
#define MyAppVersion "1.0.0"
#define MyAppExeName "LocalAIStudio.GUI.exe"

[Setup]
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\{#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=..\release
OutputBaseFilename=LocalAIStudio-Setup-x64

[Files]
Source: "..\src\LocalAIStudio.GUI\bin\Release\net10.0-windows\win-x64\publish\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
