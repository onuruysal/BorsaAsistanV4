unit uCrypto;

interface

uses System.SysUtils;

function HashPassword(const PlainText, Salt: string): string;
function GenerateSalt: string;
function VerifyPassword(const PlainText, Salt, StoredHash: string): Boolean;

implementation

uses System.Hash, System.NetEncoding;

function GenerateSalt: string;
var
  lBytes: TBytes;
  lI: Integer;
begin
  SetLength(lBytes, 16);
  Randomize;
  for lI := 0 to High(lBytes) do
    lBytes[lI] := Random(256);
  Result := TNetEncoding.Base64.EncodeBytesToString(lBytes);
end;

function HashPassword(const PlainText, Salt: string): string;
begin
  // SHA-256 + salt — yeterli güvenlik seviyesi
  Result := THashSHA2.GetHashString(Salt + PlainText + Salt, SHA256);
end;

function VerifyPassword(const PlainText, Salt, StoredHash: string): Boolean;
begin
  Result := SameStr(HashPassword(PlainText, Salt), StoredHash);
end;

end.
