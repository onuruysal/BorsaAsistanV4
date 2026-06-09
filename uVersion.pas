unit uVersion;

interface

uses System.SysUtils;

function GetAppVersion: string;
function GetAppBuildDate: string;

implementation

uses Winapi.Windows;

function GetAppVersion: string;
var
  lSize, lHandle: DWORD;
  lBuffer: TBytes;
  lFileInfo: PVSFixedFileInfo;
  lLen: UINT;
begin
  Result := '0.0.0.0';
  lSize := GetFileVersionInfoSize(PChar(ParamStr(0)), lHandle);
  if lSize = 0 then Exit;

  SetLength(lBuffer, lSize);
  if not GetFileVersionInfo(PChar(ParamStr(0)), 0, lSize, @lBuffer[0]) then Exit;
  if not VerQueryValue(@lBuffer[0], '\', Pointer(lFileInfo), lLen) then Exit;

  Result := Format('%d.%d.%d.%d', [
    HiWord(lFileInfo.dwFileVersionMS),
    LoWord(lFileInfo.dwFileVersionMS),
    HiWord(lFileInfo.dwFileVersionLS),
    LoWord(lFileInfo.dwFileVersionLS)
  ]);
end;

function GetAppBuildDate: string;
begin
  Result := FormatDateTime('yyyy-mm-dd', FileDateToDateTime(FileAge(ParamStr(0))));
end;

end.
