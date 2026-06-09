unit uBackup;

interface

uses
  System.SysUtils, System.IOUtils, FireDAC.Comp.Client, FireDAC.Phys.SQLite;

type
  TBackupResult = record
    Success: Boolean;
    FilePath: string;
    Message: string;
  end;

function BackupDatabase(AConnection: TFDConnection; const BackupDir: string = ''): TBackupResult;
function BackupDatabaseFile(const SourceDB, BackupDir: string): TBackupResult;
procedure CleanOldBackups(const BackupDir: string; KeepCount: Integer = 5);

implementation

uses uLogger, System.Generics.Collections;

function BackupDatabase(AConnection: TFDConnection; const BackupDir: string): TBackupResult;
begin
  Result := BackupDatabaseFile(AConnection.Params.Values['Database'], BackupDir);
end;

function BackupDatabaseFile(const SourceDB, BackupDir: string): TBackupResult;
var
  lDir, lFileName, lDestPath: string;
  lBackup: TFDSQLiteBackup;
  lDriver: TFDPhysSQLiteDriverLink;
begin
  Result.Success := False;
  Result.FilePath := '';
  Result.Message := '';

  lDir := BackupDir;
  if lDir = '' then
    lDir := TPath.Combine(ExtractFilePath(ParamStr(0)), 'Backups');

  if not TDirectory.Exists(lDir) then
    TDirectory.CreateDirectory(lDir);

  lFileName := Format('borsa_backup_%s.db', [FormatDateTime('yyyy-mm-dd_HHnnss', Now)]);
  lDestPath := TPath.Combine(lDir, lFileName);

  lDriver := TFDPhysSQLiteDriverLink.Create(nil);
  try
    lBackup := TFDSQLiteBackup.Create(nil);
    try
      lBackup.DriverLink   := lDriver;
      lBackup.Database     := SourceDB;
      lBackup.DestDatabase := lDestPath;
      try
        lBackup.Backup;
        Result.Success  := True;
        Result.FilePath := lDestPath;
        Result.Message  := Format('Backup: %s', [lFileName]);
      except
        on E: Exception do
          Result.Message := 'Backup failed: ' + E.Message;
      end;
    finally
      lBackup.Free;
    end;
  finally
    lDriver.Free;
  end;
end;

procedure CleanOldBackups(const BackupDir: string; KeepCount: Integer);
var
  lDir: string;
  lFiles: TArray<string>;
  lI: Integer;
begin
  lDir := BackupDir;
  if lDir = '' then
    lDir := TPath.Combine(ExtractFilePath(ParamStr(0)), 'Backups');

  if not TDirectory.Exists(lDir) then Exit;

  lFiles := TDirectory.GetFiles(lDir, 'borsa_backup_*.db');
  TArray.Sort<string>(lFiles);

  for lI := 0 to Length(lFiles) - KeepCount - 1 do
  begin
    try
      TFile.Delete(lFiles[lI]);
    except
    end;
  end;
end;

end.
