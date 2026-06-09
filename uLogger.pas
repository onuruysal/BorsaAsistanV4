unit uLogger;

interface

uses
  System.SysUtils, System.IOUtils, System.SyncObjs;

type
  TLogLevel = (llDebug, llInfo, llWarn, llError, llFatal);

  TAppLogger = class
  private
    FLock: TCriticalSection;
    FLogDir: string;
    function GetLogFilePath: string;
  public
    constructor Create;
    destructor Destroy; override;
    procedure Log(Level: TLogLevel; const Msg: string); overload;
    procedure Log(Level: TLogLevel; const Fmt: string; const Args: array of const); overload;
  end;

var
  AppLog: TAppLogger;

implementation

const
  LOG_PREFIX: array[TLogLevel] of string = ('DBG', 'INF', 'WRN', 'ERR', 'FTL');

constructor TAppLogger.Create;
begin
  inherited;
  FLock := TCriticalSection.Create;
  FLogDir := TPath.Combine(ExtractFilePath(ParamStr(0)), 'Logs');
  ForceDirectories(FLogDir);
end;

destructor TAppLogger.Destroy;
begin
  FreeAndNil(FLock);
  inherited;
end;

function TAppLogger.GetLogFilePath: string;
begin
  Result := TPath.Combine(FLogDir, FormatDateTime('yyyy-mm-dd', Now) + '.log');
end;

procedure TAppLogger.Log(Level: TLogLevel; const Msg: string);
var
  lLine: string;
begin
  lLine := Format('[%s] [%s] %s', [
    FormatDateTime('hh:nn:ss.zzz', Now), LOG_PREFIX[Level], Msg]);
  FLock.Enter;
  try
    TFile.AppendAllText(GetLogFilePath, lLine + sLineBreak, TEncoding.UTF8);
  finally
    FLock.Leave;
  end;
end;

procedure TAppLogger.Log(Level: TLogLevel; const Fmt: string; const Args: array of const);
begin
  Log(Level, Format(Fmt, Args));
end;

initialization
  AppLog := TAppLogger.Create;

finalization
  FreeAndNil(AppLog);

end.
