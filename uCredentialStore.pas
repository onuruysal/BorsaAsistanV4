unit uCredentialStore;

interface

uses System.SysUtils;

type
  TSavedCredential = record
    Username: string;
    Password: string;   // DPAPI ile şifrelenmiş, çözülmüş hali
    Remember: Boolean;
  end;

function LoadSavedCredential: TSavedCredential;
procedure SaveCredential(const Username, Password: string);
procedure ClearSavedCredential;

implementation

uses
  Winapi.Windows, System.IOUtils, System.NetEncoding, System.Classes;

// ─── Windows DPAPI ───────────────────────────────────────

type
  DATA_BLOB = record
    cbData: DWORD;
    pbData: PByte;
  end;
  PDATA_BLOB = ^DATA_BLOB;

function CryptProtectData(pDataIn: PDATA_BLOB; szDataDescr: LPCWSTR;
  pOptionalEntropy: PDATA_BLOB; pvReserved: Pointer; pPromptStruct: Pointer;
  dwFlags: DWORD; pDataOut: PDATA_BLOB): BOOL; stdcall;
  external 'Crypt32.dll' name 'CryptProtectData';

function CryptUnprotectData(pDataIn: PDATA_BLOB; ppszDataDescr: PLPWSTR;
  pOptionalEntropy: PDATA_BLOB; pvReserved: Pointer; pPromptStruct: Pointer;
  dwFlags: DWORD; pDataOut: PDATA_BLOB): BOOL; stdcall;
  external 'Crypt32.dll' name 'CryptUnprotectData';

function GetCredFilePath: string;
begin
  Result := TPath.Combine(ExtractFilePath(ParamStr(0)), '.credentials');
end;

function EncryptString(const Plain: string): string;
var
  lIn, lOut: DATA_BLOB;
  lBytes: TBytes;
begin
  Result := '';
  lBytes := TEncoding.UTF8.GetBytes(Plain);
  lIn.cbData := Length(lBytes);
  lIn.pbData := @lBytes[0];
  lOut.cbData := 0;
  lOut.pbData := nil;

  if CryptProtectData(@lIn, nil, nil, nil, nil, 0, @lOut) then
  begin
    SetLength(lBytes, lOut.cbData);
    Move(lOut.pbData^, lBytes[0], lOut.cbData);
    Result := TNetEncoding.Base64.EncodeBytesToString(lBytes);
    LocalFree(HLOCAL(lOut.pbData));
  end;
end;

function DecryptString(const Encrypted: string): string;
var
  lIn, lOut: DATA_BLOB;
  lBytes: TBytes;
begin
  Result := '';
  if Encrypted = '' then Exit;

  lBytes := TNetEncoding.Base64.DecodeStringToBytes(Encrypted);
  lIn.cbData := Length(lBytes);
  lIn.pbData := @lBytes[0];
  lOut.cbData := 0;
  lOut.pbData := nil;

  if CryptUnprotectData(@lIn, nil, nil, nil, nil, 0, @lOut) then
  begin
    Result := TEncoding.UTF8.GetString(TBytes(@lOut.pbData^), 0, lOut.cbData);
    // Proper copy
    SetLength(lBytes, lOut.cbData);
    Move(lOut.pbData^, lBytes[0], lOut.cbData);
    Result := TEncoding.UTF8.GetString(lBytes);
    LocalFree(HLOCAL(lOut.pbData));
  end;
end;

function LoadSavedCredential: TSavedCredential;
var
  lSL: TStringList;
  lPath: string;
begin
  Result.Username := '';
  Result.Password := '';
  Result.Remember := False;

  lPath := GetCredFilePath;
  if not TFile.Exists(lPath) then Exit;

  lSL := TStringList.Create;
  try
    lSL.LoadFromFile(lPath);
    if lSL.Count >= 2 then
    begin
      Result.Username := lSL[0];
      Result.Password := DecryptString(lSL[1]);
      Result.Remember := True;
    end;
  finally
    lSL.Free;
  end;
end;

procedure SaveCredential(const Username, Password: string);
var
  lSL: TStringList;
begin
  lSL := TStringList.Create;
  try
    lSL.Add(Username);
    lSL.Add(EncryptString(Password));
    lSL.SaveToFile(GetCredFilePath);
  finally
    lSL.Free;
  end;
end;

procedure ClearSavedCredential;
var
  lPath: string;
begin
  lPath := GetCredFilePath;
  if TFile.Exists(lPath) then
    TFile.Delete(lPath);
end;

end.
