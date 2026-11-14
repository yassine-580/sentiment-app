#define MyAppName "sentiment-app"
#ifndef MyAppVersion
#define MyAppVersion "1.0.0"
#endif
#define MyAppPublisher "A. Larhlimi"

[Setup]
AppId={{3B7A70B2-4DD6-48C0-9A25-087F2254DBCB}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\sentiment-app
DefaultGroupName=sentiment-app
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
ChangesEnvironment=yes
UninstallDisplayIcon={app}\python\python.exe
OutputDir=Output
OutputBaseFilename=sentiment-app-{#MyAppVersion}-setup
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
VersionInfoVersion={#MyAppVersion}.0
VersionInfoProductName=sentiment-app

[Tasks]
Name: "addtopath"; Description: "Ajouter sentiment-app au PATH de cet utilisateur"; GroupDescription: "Options supplémentaires :"; Flags: checkedonce

[Files]
Source: "build\app\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Analyser un avis"; Filename: "{cmd}"; Parameters: "/K """"{app}\sentiment.cmd"" --help"""
Name: "{group}\Désinstaller"; Filename: "{uninstallexe}"

[Code]
const
  EnvironmentKey = 'Environment';

function CleanPathItem(Value: string): string;
begin
  Result := Trim(Value);
  while (Length(Result) > 0) and (Result[Length(Result)] = '\') do
    Delete(Result, Length(Result), 1);
end;

function PathContainsItem(PathValue, Item: string): Boolean;
var
  I, StartAt: Integer;
  Segment: string;
begin
  Result := False;
  StartAt := 1;
  for I := 1 to Length(PathValue) + 1 do
  begin
    if (I > Length(PathValue)) or (PathValue[I] = ';') then
    begin
      Segment := CleanPathItem(Copy(PathValue, StartAt, I - StartAt));
      if CompareText(Segment, CleanPathItem(Item)) = 0 then
      begin
        Result := True;
        Exit;
      end;
      StartAt := I + 1;
    end;
  end;
end;

procedure AddAppToPath;
var
  CurrentPath, AppPath: string;
begin
  AppPath := ExpandConstant('{app}');
  if not RegQueryStringValue(HKCU, EnvironmentKey, 'Path', CurrentPath) then
    CurrentPath := '';
  if not PathContainsItem(CurrentPath, AppPath) then
  begin
    if CurrentPath = '' then
      CurrentPath := AppPath
    else
      CurrentPath := CurrentPath + ';' + AppPath;
    if not RegWriteExpandStringValue(HKCU, EnvironmentKey, 'Path', CurrentPath) then
      RaiseException('Impossible de mettre à jour le PATH de cet utilisateur.');
  end;
end;

procedure RemoveAppFromPath;
var
  CurrentPath, NewPath, AppPath, Segment: string;
  I, StartAt: Integer;
begin
  if not RegQueryStringValue(HKCU, EnvironmentKey, 'Path', CurrentPath) then
    Exit;

  AppPath := CleanPathItem(ExpandConstant('{app}'));
  NewPath := '';
  StartAt := 1;
  for I := 1 to Length(CurrentPath) + 1 do
  begin
    if (I > Length(CurrentPath)) or (CurrentPath[I] = ';') then
    begin
      Segment := Trim(Copy(CurrentPath, StartAt, I - StartAt));
      if (Segment <> '') and (CompareText(CleanPathItem(Segment), AppPath) <> 0) then
      begin
        if NewPath = '' then
          NewPath := Segment
        else
          NewPath := NewPath + ';' + Segment;
      end;
      StartAt := I + 1;
    end;
  end;

  if NewPath = '' then
    RegDeleteValue(HKCU, EnvironmentKey, 'Path')
  else if not RegWriteExpandStringValue(HKCU, EnvironmentKey, 'Path', NewPath) then
    Log('Impossible de retirer sentiment-app du PATH de cet utilisateur.');
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if (CurStep = ssPostInstall) and WizardIsTaskSelected('addtopath') then
    AddAppToPath;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usUninstall then
    RemoveAppFromPath;
end;
