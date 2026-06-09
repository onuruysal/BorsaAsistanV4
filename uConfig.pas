unit uConfig;

interface

uses System.SysUtils, System.IOUtils, System.JSON, System.Generics.Collections;

type
  TAppConfig = class
  private
    FPath: string;
    FData: TJSONObject;
    procedure EnsureLoaded;
  public
    constructor Create(const ConfigPath: string);
    destructor Destroy; override;
    function GetStr(const Key, Default: string): string;
    function GetInt(const Key: string; Default: Integer): Integer;
    procedure SetValue(const Key, Value: string);
    procedure Save;
  end;

implementation

constructor TAppConfig.Create(const ConfigPath: string);
begin
  FPath := ConfigPath;
  FData := nil;
end;

destructor TAppConfig.Destroy;
begin
  FreeAndNil(FData);
  inherited;
end;

procedure TAppConfig.EnsureLoaded;
var
  lContent: string;
begin
  if Assigned(FData) then Exit;
  if TFile.Exists(FPath) then
  begin
    lContent := TFile.ReadAllText(FPath, TEncoding.UTF8);
    FData := TJSONObject.ParseJSONValue(lContent) as TJSONObject;
  end;
  if not Assigned(FData) then
    FData := TJSONObject.Create;
end;

function TAppConfig.GetStr(const Key, Default: string): string;
begin
  EnsureLoaded;
  if not FData.TryGetValue<string>(Key, Result) then
    Result := Default;
end;

function TAppConfig.GetInt(const Key: string; Default: Integer): Integer;
begin
  EnsureLoaded;
  if not FData.TryGetValue<Integer>(Key, Result) then
    Result := Default;
end;

procedure TAppConfig.SetValue(const Key, Value: string);
begin
  EnsureLoaded;
  FData.RemovePair(Key);
  FData.AddPair(Key, Value);
end;

procedure TAppConfig.Save;
begin
  if Assigned(FData) then
    TFile.WriteAllText(FPath, FData.Format(2), TEncoding.UTF8);
end;

end.
