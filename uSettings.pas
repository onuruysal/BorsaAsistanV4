unit uSettings;

interface

uses
  Winapi.Windows, Winapi.Messages, System.SysUtils, System.Variants, System.Classes,
  Vcl.Graphics, Vcl.Controls, Vcl.Forms, Vcl.Dialogs, Vcl.StdCtrls, Vcl.ComCtrls,
  FireDAC.Comp.Client, Vcl.ExtCtrls, Data.DB, Vcl.DBGrids, System.StrUtils;

type
  TfrmSettings = class(TForm)
    pcSettingsTabs: TPageControl;
    tsSystemConfig: TTabSheet;
    tsUserManagement: TTabSheet;
    lblPythonExe: TLabel;
    lblScriptPath: TLabel;
    lblOutputDir: TLabel;
    lblPeriod: TLabel;
    lblTheme: TLabel;
    edtPythonExe: TEdit;
    edtScriptPath: TEdit;
    edtOutputDir: TEdit;
    cbPeriod: TComboBox;
    cbTheme: TComboBox;
    btnSaveSettings: TButton;
    btnBrowsePython: TButton;
    btnBrowseScript: TButton;
    btnBrowseOutput: TButton;
    lblSaveStatus: TLabel;
    lvUsers: TListView;
    lblUserPrompt: TLabel;
    lblPassPrompt: TLabel;
    edtUsername: TEdit;
    edtPassword: TEdit;
    btnAddUser: TButton;
    btnUpdatePass: TButton;
    btnDeleteUser: TButton;
    tsSQL: TTabSheet;
    Panel1: TPanel;
    Panel2: TPanel;
    memSQL: TMemo;
    btnRun: TButton;
    btnClear: TButton;
    procedure FormShow(Sender: TObject);
    procedure btnSaveSettingsClick(Sender: TObject);
    procedure btnBrowsePythonClick(Sender: TObject);
    procedure btnBrowseScriptClick(Sender: TObject);
    procedure btnBrowseOutputClick(Sender: TObject);
    procedure lvUsersClick(Sender: TObject);
    procedure btnAddUserClick(Sender: TObject);
    procedure btnUpdatePassClick(Sender: TObject);
    procedure btnDeleteUserClick(Sender: TObject);
    procedure btnClearClick(Sender: TObject);
    procedure btnRunClick(Sender: TObject);
  private
    FCurrentUserID: Integer;
    FConn: TFDConnection;
    FQuery: TFDQuery;
    FDataSource: TDataSource;
    FDBGrid: TDBGrid;
    procedure LoadSystemPreferences;
    procedure PopulateStylesRegistry;
    procedure RefreshUsersGrid;
    function CreateQuery: TFDQuery;
  public
    property CurrentUserID: Integer read FCurrentUserID write FCurrentUserID;
    property DBConnection: TFDConnection read FConn write FConn;
  end;

var
  frmSettings: TfrmSettings;

implementation

uses Vcl.Themes, System.IOUtils, Vcl.FileCtrl, uCrypto, uLang, uLogger, FireDAC.Stan.Option;

{$R *.dfm}

// ═══════════════════════════════════════════════════════════
// HELPER
// ═══════════════════════════════════════════════════════════

function TfrmSettings.CreateQuery: TFDQuery;
begin
  Result := TFDQuery.Create(nil);
  Result.Connection := FConn;
end;

// ═══════════════════════════════════════════════════════════
// FORM SHOW
// ═══════════════════════════════════════════════════════════

procedure TfrmSettings.FormShow(Sender: TObject);
begin
  FQuery := TFDQuery.Create(Self);
  FQuery.Connection := FConn;
  FDataSource := TDataSource.Create(Self);
  FDataSource.DataSet := FQuery;

  FDBGrid := TDBGrid.Create(Self);
  FDBGrid.Parent := tsSQL;
  FDBGrid.Align := alClient;
  FDBGrid.DataSource := FDataSource;
  FDBGrid.ReadOnly := True;

  pcSettingsTabs.ActivePageIndex := 0;
  PopulateStylesRegistry;
  LoadSystemPreferences;
end;

// ═══════════════════════════════════════════════════════════
// SYSTEM CONFIG
// ═══════════════════════════════════════════════════════════

procedure TfrmSettings.PopulateStylesRegistry;
var
  lName: string;
begin
  cbTheme.Items.Clear;
  for lName in TStyleManager.StyleNames do
    cbTheme.Items.Add(lName);
end;

procedure TfrmSettings.LoadSystemPreferences;
var
  lQ: TFDQuery;
begin
  if FConn = nil then Exit;

  lQ := CreateQuery;
  try
    lQ.SQL.Text := 'SELECT * FROM UserSettings WHERE UserID = :UID';
    lQ.ParamByName('UID').AsInteger := FCurrentUserID;
    lQ.Open;
    if not lQ.Eof then
    begin
      edtPythonExe.Text  := lQ.FieldByName('PythonExe').AsString;
      edtScriptPath.Text := lQ.FieldByName('ScriptPath').AsString;
      edtOutputDir.Text  := lQ.FieldByName('OutputDir').AsString;
      cbPeriod.ItemIndex := cbPeriod.Items.IndexOf(lQ.FieldByName('AnalysisPeriod').AsString);
      cbTheme.ItemIndex  := cbTheme.Items.IndexOf(lQ.FieldByName('ThemeName').AsString);
    end
    else
    begin
      // Varsayılan değerler — henüz ayar kaydedilmemiş
      edtPythonExe.Text  := TPath.Combine(ExtractFilePath(Application.ExeName), 'python.exe');
      edtScriptPath.Text := TPath.Combine(ExtractFilePath(Application.ExeName), 'borsa.py');
      edtOutputDir.Text  := TPath.Combine(ExtractFilePath(Application.ExeName), 'Arsiv');
      cbPeriod.ItemIndex  := 2; // 1y
      cbTheme.Text       := TStyleManager.ActiveStyle.Name;
    end;
  finally
    lQ.Free;
  end;

  // User management sekmesi sadece admin için
  if FCurrentUserID = 1 then
  begin
    tsUserManagement.TabVisible := True;
    RefreshUsersGrid;
  end
  else
    tsUserManagement.TabVisible := False;
end;

procedure TfrmSettings.btnSaveSettingsClick(Sender: TObject);
var
  lQ: TFDQuery;
begin
  if FConn = nil then Exit;

  // Validasyon
  if not TFile.Exists(edtPythonExe.Text) then
  begin
    ShowMessage('Python exe not found: ' + edtPythonExe.Text);
    edtPythonExe.SetFocus;
    Exit;
  end;

  if not TFile.Exists(edtScriptPath.Text) then
  begin
    ShowMessage('Script file not found: ' + edtScriptPath.Text);
    edtScriptPath.SetFocus;
    Exit;
  end;

  // Output dizini yoksa oluştur
  if not TDirectory.Exists(edtOutputDir.Text) then
    TDirectory.CreateDirectory(edtOutputDir.Text);

  lQ := CreateQuery;
  try
    lQ.SQL.Text :=
      'INSERT OR REPLACE INTO UserSettings (UserID, PythonExe, ScriptPath, OutputDir, AnalysisPeriod, ThemeName) ' +
      'VALUES (:UID, :PExe, :SPath, :ODir, :Per, :Thm)';
    lQ.ParamByName('UID').AsInteger  := FCurrentUserID;
    lQ.ParamByName('PExe').AsString  := edtPythonExe.Text;
    lQ.ParamByName('SPath').AsString := edtScriptPath.Text;
    lQ.ParamByName('ODir').AsString  := edtOutputDir.Text;
    lQ.ParamByName('Per').AsString   := cbPeriod.Items[cbPeriod.ItemIndex];
    lQ.ParamByName('Thm').AsString   := cbTheme.Items[cbTheme.ItemIndex];
    lQ.ExecSQL;

    if cbTheme.Text <> '' then
      TStyleManager.SetStyle(cbTheme.Text);

    lblSaveStatus.Caption := '✓ Saved';
    AppLog.Log(llInfo, 'Settings saved for UserID=%d', [FCurrentUserID]);
    Close;
  finally
    lQ.Free;
  end;
end;

// ═══════════════════════════════════════════════════════════
// BROWSE BUTTONS
// ═══════════════════════════════════════════════════════════

procedure TfrmSettings.btnBrowsePythonClick(Sender: TObject);
var
  lDlg: TOpenDialog;
begin
  lDlg := TOpenDialog.Create(nil);
  try
    lDlg.Title := 'Select Python Executable';
    lDlg.Filter := 'Python Exe (*.exe)|*.exe|All Files (*.*)|*.*';
    lDlg.InitialDir := ExtractFilePath(edtPythonExe.Text);
    if lDlg.Execute then
      edtPythonExe.Text := lDlg.FileName;
  finally
    lDlg.Free;
  end;
end;

procedure TfrmSettings.btnBrowseScriptClick(Sender: TObject);
var
  lDlg: TOpenDialog;
begin
  lDlg := TOpenDialog.Create(nil);
  try
    lDlg.Title := 'Select Python Script';
    lDlg.Filter := 'Python Files (*.py)|*.py|All Files (*.*)|*.*';
    lDlg.InitialDir := ExtractFilePath(edtScriptPath.Text);
    if lDlg.Execute then
      edtScriptPath.Text := lDlg.FileName;
  finally
    lDlg.Free;
  end;
end;

procedure TfrmSettings.btnBrowseOutputClick(Sender: TObject);
var
  lDir: string;
begin
  lDir := edtOutputDir.Text;
  if SelectDirectory('Select Archive Output Directory', '', lDir) then
    edtOutputDir.Text := lDir;
end;

// ═══════════════════════════════════════════════════════════
// USER MANAGEMENT
// ═══════════════════════════════════════════════════════════

procedure TfrmSettings.RefreshUsersGrid;
var
  lQ: TFDQuery;
  lItem: TListItem;
begin
  lvUsers.Items.BeginUpdate;
  try
    lvUsers.Items.Clear;
    lQ := CreateQuery;
    try
      lQ.SQL.Text := 'SELECT UserID, Username FROM Users ORDER BY Username ASC';
      lQ.Open;
      while not lQ.Eof do
      begin
        lItem := lvUsers.Items.Add;
        lItem.Caption := lQ.FieldByName('Username').AsString;
        lItem.SubItems.Add(lQ.FieldByName('UserID').AsString);
        lQ.Next;
      end;
    finally
      lQ.Free;
    end;
  finally
    lvUsers.Items.EndUpdate;
  end;
end;

procedure TfrmSettings.lvUsersClick(Sender: TObject);
begin
  if lvUsers.Selected <> nil then
    edtUsername.Text := lvUsers.Selected.Caption;
  edtPassword.Clear;
end;

procedure TfrmSettings.btnAddUserClick(Sender: TObject);
var
  lQ: TFDQuery;
  lSalt, lHash: string;
begin
  if Trim(edtUsername.Text) = '' then
  begin
    ShowMessage(SUsernameRequired);
    Exit;
  end;
  if Trim(edtPassword.Text) = '' then
  begin
    ShowMessage('Password is required.');
    Exit;
  end;

  lQ := CreateQuery;
  try
    lQ.SQL.Text := 'SELECT UserID FROM Users WHERE Username = :User';
    lQ.ParamByName('User').AsString := Trim(edtUsername.Text);
    lQ.Open;
    if not lQ.Eof then
    begin
      ShowMessage(SUsernameExists);
      Exit;
    end;
    lQ.Close;

    lSalt := GenerateSalt;
    lHash := HashPassword(Trim(edtPassword.Text), lSalt);

    lQ.SQL.Text := 'INSERT INTO Users (Username, PasswordHash, PasswordSalt) VALUES (:User, :Hash, :Salt)';
    lQ.ParamByName('User').AsString := Trim(edtUsername.Text);
    lQ.ParamByName('Hash').AsString := lHash;
    lQ.ParamByName('Salt').AsString := lSalt;
    lQ.ExecSQL;

    RefreshUsersGrid;
    edtUsername.Clear;
    edtPassword.Clear;
    ShowMessage(SAccountCreated);
    AppLog.Log(llInfo, 'User created: %s', [Trim(edtUsername.Text)]);
  finally
    lQ.Free;
  end;
end;

procedure TfrmSettings.btnUpdatePassClick(Sender: TObject);
var
  lQ: TFDQuery;
  lSalt, lHash: string;
begin
  if lvUsers.Selected = nil then Exit;
  if Trim(edtPassword.Text) = '' then
  begin
    ShowMessage('New password is required.');
    Exit;
  end;

  lSalt := GenerateSalt;
  lHash := HashPassword(Trim(edtPassword.Text), lSalt);

  lQ := CreateQuery;
  try
    lQ.SQL.Text := 'UPDATE Users SET PasswordHash = :Hash, PasswordSalt = :Salt WHERE Username = :User';
    lQ.ParamByName('Hash').AsString := lHash;
    lQ.ParamByName('Salt').AsString := lSalt;
    lQ.ParamByName('User').AsString := lvUsers.Selected.Caption;
    lQ.ExecSQL;
    edtPassword.Clear;
    ShowMessage(SPasswordUpdated);
    AppLog.Log(llInfo, 'Password updated: %s', [lvUsers.Selected.Caption]);
  finally
    lQ.Free;
  end;
end;

procedure TfrmSettings.btnClearClick(Sender: TObject);
begin
  memSQL.Clear;
end;

procedure TfrmSettings.btnDeleteUserClick(Sender: TObject);
var
  lQ: TFDQuery;
  lUser, lID: string;
begin
  if lvUsers.Selected = nil then Exit;
  lUser := lvUsers.Selected.Caption;
  lID   := lvUsers.Selected.SubItems[0];

  if SameText(lUser, 'admin') or (lID = '1') then
  begin
    ShowMessage(SCannotDeleteAdmin);
    Exit;
  end;

  if MessageDlg(Format('Delete user "%s" and all associated data?', [lUser]),
     mtConfirmation, [mbYes, mbNo], 0) = mrYes then
  begin
    lQ := CreateQuery;
    try
      lQ.SQL.Text := 'DELETE FROM UserStocks WHERE UserID = :UID';
      lQ.ParamByName('UID').AsInteger := StrToInt(lID);
      lQ.ExecSQL;

      lQ.SQL.Text := 'DELETE FROM UserSettings WHERE UserID = :UID';
      lQ.ParamByName('UID').AsInteger := StrToInt(lID);
      lQ.ExecSQL;

      lQ.SQL.Text := 'DELETE FROM AnalysisLog WHERE UserID = :UID';
      lQ.ParamByName('UID').AsInteger := StrToInt(lID);
      lQ.ExecSQL;

      lQ.SQL.Text := 'DELETE FROM Users WHERE UserID = :UID';
      lQ.ParamByName('UID').AsInteger := StrToInt(lID);
      lQ.ExecSQL;

      RefreshUsersGrid;
      edtUsername.Clear;
      edtPassword.Clear;
      ShowMessage(SAccountDeleted);
      AppLog.Log(llInfo, 'User deleted: %s', [lUser]);
    finally
      lQ.Free;
    end;
  end;
end;

procedure TfrmSettings.btnRunClick(Sender: TObject);
begin
  if Trim(memSQL.Text) = '' then Exit;

  FQuery.Close;
  FQuery.SQL.Text := memSQL.Text;

  try
    if StartsText('SELECT', Trim(UpperCase(memSQL.Text))) then
    begin
      FQuery.Open;
      FQuery.FetchOptions.Mode := fmAll;
      FQuery.FieldDefs.Update;
    end
    else
    begin
      FQuery.ExecSQL;
      ShowMessage('Success');
      RefreshUsersGrid;
    end;
  except
    on E: Exception do ShowMessage('Error: ' + E.Message);
  end;
end;

end.

