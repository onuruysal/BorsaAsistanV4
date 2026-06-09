unit uNotification;

interface

uses
  Winapi.Windows, Winapi.ShellAPI, System.SysUtils, Vcl.Forms, WinApi.Messages;

type
  TNotifyIcon = class
  private
    FData: TNotifyIconData;
    FActive: Boolean;
  public
    constructor Create(AOwnerHandle: HWND);
    destructor Destroy; override;
    procedure ShowBalloon(const Title, Msg: string; InfoFlag: DWORD = NIIF_INFO);
    procedure Remove;
  end;

implementation

constructor TNotifyIcon.Create(AOwnerHandle: HWND);
begin
  inherited Create;
  ZeroMemory(@FData, SizeOf(FData));
  FData.cbSize := SizeOf(FData);
  FData.Wnd := AOwnerHandle;
  FData.uID := 1;
  FData.uFlags := NIF_ICON or NIF_TIP or NIF_MESSAGE;
  FData.uCallbackMessage := WM_USER + 100;
  FData.hIcon := Application.Icon.Handle;
  StrPCopy(FData.szTip, 'Analytics Terminal');
  Shell_NotifyIcon(NIM_ADD, @FData);
  FActive := True;
end;

destructor TNotifyIcon.Destroy;
begin
  Remove;
  inherited;
end;

procedure TNotifyIcon.Remove;
begin
  if FActive then
  begin
    Shell_NotifyIcon(NIM_DELETE, @FData);
    FActive := False;
  end;
end;

procedure TNotifyIcon.ShowBalloon(const Title, Msg: string; InfoFlag: DWORD);
begin
  FData.uFlags := NIF_INFO;
  FData.dwInfoFlags := InfoFlag;
  StrPLCopy(FData.szInfoTitle, Title, 63);
  StrPLCopy(FData.szInfo, Msg, 255);
  Shell_NotifyIcon(NIM_MODIFY, @FData);
end;

end.
