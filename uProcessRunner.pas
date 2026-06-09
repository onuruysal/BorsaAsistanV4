unit uProcessRunner;

interface

uses
  Winapi.Windows, System.SysUtils, System.Classes;

type
  TProcessResult = record
    ExitCode: DWORD;
    Success: Boolean;
    StdOutput: string;
    StdError: string;
    TimedOut: Boolean;
  end;

function RunProcess(const CommandLine, WorkDir: string;
  TimeoutMs: DWORD = 180000): TProcessResult;

implementation

uses uLogger;

function ReadPipeToEnd(Pipe: THandle): string;
var
  lBuffer: TBytes;
  lBytesRead, lBytesAvail: DWORD;
begin
  Result := '';
  SetLength(lBuffer, 4096);
  while True do
  begin
    if not PeekNamedPipe(Pipe, nil, 0, nil, @lBytesAvail, nil) then Break;
    if lBytesAvail = 0 then Break;
    if not ReadFile(Pipe, lBuffer[0], Length(lBuffer), lBytesRead, nil) or (lBytesRead = 0) then
      Break;
    Result := Result + TEncoding.UTF8.GetString(lBuffer, 0, lBytesRead);
  end;
end;

function RunProcess(const CommandLine, WorkDir: string; TimeoutMs: DWORD): TProcessResult;
var
  lSI: TStartupInfo;
  lPI: TProcessInformation;
  lSA: TSecurityAttributes;
  lStdOutRead, lStdOutWrite: THandle;
  lStdErrRead, lStdErrWrite: THandle;
  lWait: DWORD;
  lCmd: string;
begin
  Result := Default(TProcessResult);

  lSA.nLength := SizeOf(lSA);
  lSA.bInheritHandle := True;
  lSA.lpSecurityDescriptor := nil;

  if not CreatePipe(lStdOutRead, lStdOutWrite, @lSA, 0) then
  begin
    Result.ExitCode := GetLastError;
    AppLog.Log(llError, 'CreatePipe stdout failed: %d', [Result.ExitCode]);
    Exit;
  end;
  if not CreatePipe(lStdErrRead, lStdErrWrite, @lSA, 0) then
  begin
    Result.ExitCode := GetLastError;
    CloseHandle(lStdOutRead); CloseHandle(lStdOutWrite);
    AppLog.Log(llError, 'CreatePipe stderr failed: %d', [Result.ExitCode]);
    Exit;
  end;

  SetHandleInformation(lStdOutRead, HANDLE_FLAG_INHERIT, 0);
  SetHandleInformation(lStdErrRead, HANDLE_FLAG_INHERIT, 0);

  ZeroMemory(@lSI, SizeOf(lSI));
  lSI.cb := SizeOf(lSI);
  lSI.dwFlags := STARTF_USESHOWWINDOW or STARTF_USESTDHANDLES;
  lSI.wShowWindow := SW_HIDE;
  lSI.hStdOutput := lStdOutWrite;
  lSI.hStdError := lStdErrWrite;
  lSI.hStdInput := 0;

  lCmd := CommandLine; // CreateProcess needs mutable PChar

  if not CreateProcess(nil, PChar(lCmd), nil, nil, True,
     CREATE_NO_WINDOW, nil, PChar(WorkDir), lSI, lPI) then
  begin
    Result.ExitCode := GetLastError;
    AppLog.Log(llError, 'CreateProcess failed (%d): %s', [Result.ExitCode, CommandLine]);
    CloseHandle(lStdOutRead); CloseHandle(lStdOutWrite);
    CloseHandle(lStdErrRead); CloseHandle(lStdErrWrite);
    Exit;
  end;

  // Yazma uçlarını kapat
  CloseHandle(lStdOutWrite);
  CloseHandle(lStdErrWrite);

  try
    lWait := WaitForSingleObject(lPI.hProcess, TimeoutMs);
    if lWait = WAIT_TIMEOUT then
    begin
      TerminateProcess(lPI.hProcess, 999);
      WaitForSingleObject(lPI.hProcess, 5000);
      Result.TimedOut := True;
      AppLog.Log(llWarn, 'Process timed out (%dms): %s', [TimeoutMs, CommandLine]);
    end;

    GetExitCodeProcess(lPI.hProcess, Result.ExitCode);
    Result.StdOutput := ReadPipeToEnd(lStdOutRead);
    Result.StdError  := ReadPipeToEnd(lStdErrRead);
    Result.Success   := (Result.ExitCode = 0) and not Result.TimedOut;

    if not Result.Success then
      AppLog.Log(llError, 'Process exit %d: %s', [Result.ExitCode, Copy(Result.StdError, 1, 500)]);
  finally
    CloseHandle(lPI.hProcess);
    CloseHandle(lPI.hThread);
    CloseHandle(lStdOutRead);
    CloseHandle(lStdErrRead);
  end;
end;

end.
