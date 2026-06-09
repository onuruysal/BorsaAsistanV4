unit uLogin;

interface

uses
  Winapi.Windows, Winapi.Messages, System.SysUtils, System.Classes,
  Vcl.Graphics, Vcl.Controls, Vcl.Forms, Vcl.Dialogs, Vcl.StdCtrls,
  Vcl.ExtCtrls, Vcl.Imaging.pngimage;

type
  TfrmLogin = class(TForm)
    pnlMain: TPanel;
    pnlHeader: TPanel;
    lblTitle: TLabel;
    lblSubtitle: TLabel;
    pnlFields: TPanel;
    lblUsername: TLabel;
    lblPassword: TLabel;
    edtUsername: TEdit;
    edtPassword: TEdit;
    btnLogin: TButton;
    btnCancel: TButton;
    lblError: TLabel;
    shpUserIcon: TShape;
    shpPassIcon: TShape;
    chkRemember: TCheckBox;
    procedure FormCreate(Sender: TObject);
    procedure btnLoginClick(Sender: TObject);
    procedure btnCancelClick(Sender: TObject);
    procedure edtPasswordKeyPress(Sender: TObject; var Key: Char);
    procedure FormShow(Sender: TObject);
  private
    FAttempts: Integer;
    FMaxAttempts: Integer;
    FLoggedUserID: Integer;
    FLoggedUsername: string;
    FOnAuthenticate: TFunc<string, string, Integer>;
    procedure ShakeForm;
    procedure ShowError(const Msg: string);
    procedure ClearError;
  public
    property LoggedUserID: Integer read FLoggedUserID;
    property LoggedUsername: string read FLoggedUsername;
    property MaxAttempts: Integer read FMaxAttempts write FMaxAttempts;
    // Dışarıdan doğrulama fonksiyonu atanır — dönen >0 ise UserID, 0 ise başarısız
    property OnAuthenticate: TFunc<string, string, Integer> read FOnAuthenticate write FOnAuthenticate;
  end;

implementation

uses uLang, uLogger, uCredentialStore;

{$R *.dfm}

procedure TfrmLogin.FormCreate(Sender: TObject);
begin
  FAttempts := 0;
  FMaxAttempts := 3;
  FLoggedUserID := 0;
  FLoggedUsername := '';
end;

procedure TfrmLogin.FormShow(Sender: TObject);
var
  lCred: TSavedCredential;
begin
  ClearError;
  FAttempts := 0;

  lCred := LoadSavedCredential;
  if lCred.Remember then
  begin
    edtUsername.Text := lCred.Username;
    edtPassword.Text := lCred.Password;
    chkRemember.Checked := True;
  end
  else
  begin
    edtUsername.Text := '';
    edtPassword.Text := '';
    chkRemember.Checked := False;
  end;

  if edtPassword.Text <> '' then
    btnLogin.SetFocus
  else if edtUsername.Text <> '' then
    edtPassword.SetFocus
  else
    edtUsername.SetFocus;
end;

procedure TfrmLogin.btnLoginClick(Sender: TObject);
var
  lUser, lPass: string;
  lResult: Integer;
begin
  ClearError;

  lUser := Trim(edtUsername.Text);
  lPass := Trim(edtPassword.Text);

  if lUser = '' then
  begin
    ShowError('Username is required.');
    edtUsername.SetFocus;
    Exit;
  end;

  if lPass = '' then
  begin
    ShowError('Password is required.');
    edtPassword.SetFocus;
    Exit;
  end;

  if not Assigned(FOnAuthenticate) then
  begin
    ShowError('Authentication handler not configured.');
    Exit;
  end;

  lResult := FOnAuthenticate(lUser, lPass);

  if lResult > 0 then
  begin
    FLoggedUserID := lResult;
    FLoggedUsername := lUser;
    AppLog.Log(llInfo, 'Login successful: %s (ID=%d)', [lUser, lResult]);
    if chkRemember.Checked then
      SaveCredential(lUser, lPass)
    else
      ClearSavedCredential;

      ModalResult := mrOk;
  end
  else
  begin
    Inc(FAttempts);
    AppLog.Log(llWarn, 'Login failed for: %s (attempt %d/%d)', [lUser, FAttempts, FMaxAttempts]);
    ShakeForm;

    if FAttempts >= FMaxAttempts then
    begin
      ShowError(Format('Account locked after %d failed attempts.', [FMaxAttempts]));
      btnLogin.Enabled := False;
      edtUsername.Enabled := False;
      edtPassword.Enabled := False;
    end
    else
      ShowError(Format('Invalid credentials. (%d/%d attempts)', [FAttempts, FMaxAttempts]));
  end;
end;

procedure TfrmLogin.btnCancelClick(Sender: TObject);
begin
  ModalResult := mrCancel;
end;

procedure TfrmLogin.edtPasswordKeyPress(Sender: TObject; var Key: Char);
begin
  if Key = #13 then
  begin
    Key := #0;
    btnLoginClick(nil);
  end;
end;

procedure TfrmLogin.ShakeForm;
var
  lOrigLeft: Integer;
  lI: Integer;
begin
  lOrigLeft := Left;
  for lI := 1 to 6 do
  begin
    if lI mod 2 = 0 then
      Left := lOrigLeft + 8
    else
      Left := lOrigLeft - 8;
    Application.ProcessMessages;
    Sleep(40);
  end;
  Left := lOrigLeft;
end;

procedure TfrmLogin.ShowError(const Msg: string);
begin
  lblError.Caption := Msg;
  lblError.Visible := True;
  edtPassword.Text := '';
end;

procedure TfrmLogin.ClearError;
begin
  lblError.Caption := '';
  lblError.Visible := False;
end;

end.
