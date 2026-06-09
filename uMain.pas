unit uMain;

interface

uses
  Winapi.Windows, Winapi.Messages, System.SysUtils, System.Variants, System.Classes, Vcl.Graphics,
  Vcl.Controls, Vcl.Forms, Vcl.Dialogs, PythonEngine, Vcl.PythonGUIInputOutput, System.SyncObjs,
  Vcl.StdCtrls, Vcl.ExtCtrls, Vcl.ComCtrls, Vcl.Imaging.pngimage, Vcl.Menus,
  FireDAC.Comp.Client, FireDAC.Stan.Def, FireDAC.Stan.Async, FireDAC.DApt,
  FireDAC.Phys.SQLite, FireDAC.Phys.SQLiteDef, FireDAC.Stan.ExprFuncs,
  FireDAC.Stan.Intf, FireDAC.Stan.Option, FireDAC.Stan.Error, FireDAC.UI.Intf,
  FireDAC.Phys.Intf, FireDAC.Stan.Pool, FireDAC.Phys, FireDAC.VCLUI.Wait,
  FireDAC.Stan.Param, FireDAC.DatS, FireDAC.DApt.Intf, System.Generics.Collections,
  FireDAC.Phys.SQLiteWrapper.Stat, Data.DB, FireDAC.Comp.DataSet;

type
  TAddRemoveAction = (Add, Remove);
  TfrmMain = class(TForm)
    PythonGUIInputOutput1: TPythonGUIInputOutput;
    pnlMain: TPanel;
    pnlStock: TPanel;
    pnlClient: TPanel;
    pnlData: TPanel;
    pnlGraphic: TPanel;
    imgAnalysisChart: TImage;
    pcMainTabs: TPageControl;
    tsHistory: TTabSheet;
    lvHistory: TListView;
    tsSummary: TTabSheet;
    tsTechnical: TTabSheet;
    tsFundamental: TTabSheet;
    lvSummary: TListView;
    lvTechnical: TListView;
    lvFundamentalAndBacktest: TListView;
    Splitter1: TSplitter;
    FDConnection1: TFDConnection;
    FDQuery1: TFDQuery;
    FDPhysSQLiteDriverLink1: TFDPhysSQLiteDriverLink;
    PythonEngine1: TPythonEngine;
    MainMenu1: TMainMenu;
    mndTerminal: TMenuItem;
    miThemeToggle: TMenuItem;
    miExit: TMenuItem;
    mndActions: TMenuItem;
    miSettings: TMenuItem;
    miExportCSV: TMenuItem;
    miAbout: TMenuItem;
    pmHistory: TPopupMenu;
    DeleteSelected1: TMenuItem;
    DeleteAll1: TMenuItem;
    pnlInfo: TPanel;
    mmInfo: TMemo;
    pnlStatus: TPanel;
    pbProgress: TProgressBar;
    lblStatus: TLabel;
    mndStocks: TMenuItem;
    miAddStock: TMenuItem;
    miDeleteStock: TMenuItem;
    N1: TMenuItem;
    N2: TMenuItem;
    N3: TMenuItem;
    N4: TMenuItem;
    miCancelScan: TMenuItem;
    pcMain: TPageControl;
    tsMainStocks: TTabSheet;
    tsAllStocks: TTabSheet;
    lvStocks: TListView;
    Panel6: TPanel;
    btnLiveSignal: TButton;
    Panel1: TPanel;
    btnBISTScan: TButton;
    lvAllStocks: TListView;
    miScanAll: TMenuItem;
    mndExport: TMenuItem;
    miExportAll: TMenuItem;
    btnRemoveFromFavorites: TButton;
    btnAddToFavorites: TButton;
    procedure FormCreate(Sender: TObject);
    procedure lvStocksDblClick(Sender: TObject);
    procedure imgAnalysisChartDblClick(Sender: TObject);
    procedure lvStocksClick(Sender: TObject);
    procedure lvSummaryDrawItem(Sender: TCustomListView; Item: TListItem; Rect: TRect; State: TOwnerDrawState);
    procedure lvHistoryDrawItem(Sender: TCustomListView; Item: TListItem; Rect: TRect; State: TOwnerDrawState);
    procedure lvStocksDrawItem(Sender: TCustomListView; Item: TListItem; Rect: TRect; State: TOwnerDrawState);
    procedure lvTechnicalDrawItem(Sender: TCustomListView; Item: TListItem; Rect: TRect; State: TOwnerDrawState);
    procedure miThemeToggleClick(Sender: TObject);
    procedure miSettingsClick(Sender: TObject);
    procedure miExitClick(Sender: TObject);
    procedure miScanAllClick(Sender: TObject);
    procedure miExportCSVClick(Sender: TObject);
    procedure miAboutClick(Sender: TObject);
    procedure DeleteSelected1Click(Sender: TObject);
    procedure DeleteAll1Click(Sender: TObject);
    procedure FormDestroy(Sender: TObject);
    procedure lvStocksKeyDown(Sender: TObject; var Key: Word;
      Shift: TShiftState);
    procedure btnLiveSignalClick(Sender: TObject);
    procedure miAddStockClick(Sender: TObject);
    procedure miDeleteStockClick(Sender: TObject);
    procedure miCancelScanClick(Sender: TObject);
    procedure lvAllStocksDrawItem(Sender: TCustomListView; Item: TListItem;
      Rect: TRect; State: TOwnerDrawState);
    procedure btnBISTScanClick(Sender: TObject);
    procedure miExportAllClick(Sender: TObject);
    procedure btnRemoveFromFavoritesClick(Sender: TObject);
    procedure btnAddToFavoritesClick(Sender: TObject);
    procedure lvFundamentalAndBacktestDrawItem(Sender: TCustomListView;
      Item: TListItem; Rect: TRect; State: TOwnerDrawState);
    procedure FormClose(Sender: TObject; var Action: TCloseAction);
  private
    FDBLock: TCriticalSection;
    FLoggedUserID: Integer;
    FLoggedUser: string;
    FActivePeriod: string;
    FActivePythonExe: string;
    FActiveScriptPath: string;
    FActiveOutputDir: string;
    FCancelScan: Boolean;
    FAllStocksList: TList<TPair<string, string>>;

    procedure GlobalExceptionHandler(Sender: TObject; E: Exception);
    procedure HandleAnalysisResult(const Ticker, OutputDir: string;
      out Price, Rsi, Score, Verdict, PE, Ebitda, Target, Valuation, AnalystUpside: string);
    procedure PopulateMultiColumnTablesFromJSON(const FilePath: string; const Ticker: string;
      out OutPrice, OutRsi, OutScore, OutVerdict, OutPE, OutEbitda, OutTarget, OutValuation, OutAnalystUpside: string);
    procedure PopulateBISTResults(const JsonPath: string);
    procedure CheckPythonDependencies;

    function GetDatabaseFilePath: string;
    procedure InitializeDatabase;
    procedure BackupDB;
    procedure LoadHistoryFromDB(const FilterTicker: string = '');
    procedure LogAnalysisToDB(const Ticker, Price, RSI, Score, Verdict, PE, Ebitda, Target, Valuation, AnalystUpside: string);
    function ParseLiveVerdict(const AJsonPath: string): string;
    function RunProcessHidden(const ACmd: string): Integer;
    function ShowLoginDialog: Boolean;
    procedure UpdateStatus(const Msg: string; Progress: Integer = -1);
    procedure LoadUserStocks;
    procedure LoadUserSettings;
    procedure LoadAllStocksFromDB;
    procedure UpdateVerdictInDB(const ATicker, AVerdict: string);
    procedure ShowNotification(const Title, Msg: string);
    procedure CheckAlerts;
    function CreateQuery: TFDQuery;
    procedure AddRemoveToFavorites(const AAction : TAddRemoveAction; ATicker: String; const AUserID : Integer);
  public
    { Public declarations }
  end;

var
  frmMain: TfrmMain;

implementation

uses System.IOUtils, Winapi.ActiveX, Winapi.ShellAPI, Vcl.Themes, System.JSON,
     System.Threading, uProcessRunner, uBackup, uDrawHelper,
     uCrypto, uExport, uVersion, uLang, uLogin, uChartZoom, uSettings, uLogger;

{$R *.dfm}

// ═══════════════════════════════════════════════════════════
// HELPER
// ═══════════════════════════════════════════════════════════

function TfrmMain.CreateQuery: TFDQuery;
begin
  Result := TFDQuery.Create(nil);
  Result.Connection := FDConnection1;
end;

// ═══════════════════════════════════════════════════════════
// LOGIN
// ═══════════════════════════════════════════════════════════

function TfrmMain.ShowLoginDialog: Boolean;
var
  lLoginForm: TfrmLogin;
begin
  if FindCmdLineSwitch('TEST', True) then
  begin
    FLoggedUserID := 1;
    FLoggedUser   := 'admin';
    AppLog.Log(llWarn, 'TEST mode — auto-login as admin');
    Result := True;
    Exit;
  end;

  Result := False;

  lLoginForm := TfrmLogin.Create(nil);
  try
    lLoginForm.MaxAttempts := 5;
    lLoginForm.OnAuthenticate :=
      function(AUser, APass: string): Integer
      var
        lQ: TFDQuery;
        lSalt, lStoredHash: string;
      begin
        Result := 0;
        lQ := TFDQuery.Create(nil);
        try
          lQ.Connection := FDConnection1;
          lQ.SQL.Text := 'SELECT UserID, PasswordHash, PasswordSalt FROM Users WHERE Username = :User';
          lQ.ParamByName('User').AsString := AUser;
          lQ.Open;
          if not lQ.Eof then
          begin
            lSalt       := lQ.FieldByName('PasswordSalt').AsString;
            lStoredHash := lQ.FieldByName('PasswordHash').AsString;
            if VerifyPassword(APass, lSalt, lStoredHash) then
              Result := lQ.FieldByName('UserID').AsInteger;
          end;
        finally
          lQ.Free;
        end;
      end;

    if lLoginForm.ShowModal = mrOk then
    begin
      FLoggedUserID := lLoginForm.LoggedUserID;
      FLoggedUser   := lLoginForm.LoggedUsername;
      Result := True;
    end;
  finally
    lLoginForm.Free;
  end;
end;

// ═══════════════════════════════════════════════════════════
// GLOBAL EXCEPTION HANDLER
// ═══════════════════════════════════════════════════════════

procedure TfrmMain.GlobalExceptionHandler(Sender: TObject; E: Exception);
begin
  AppLog.Log(llFatal, 'Unhandled: %s — %s', [E.ClassName, E.Message]);
  mmInfo.Lines.Add('❌ ' + E.Message);
end;

// ═══════════════════════════════════════════════════════════
// DATABASE (SQLite)
// ═══════════════════════════════════════════════════════════

function TfrmMain.GetDatabaseFilePath: string;
begin
  Result := TPath.Combine(ExtractFilePath(Application.ExeName), 'Borsa.db');
end;

procedure TfrmMain.InitializeDatabase;
var
  lQ: TFDQuery;
  lSalt, lHash: string;
begin
  FDConnection1.Params.Values['Database'] := TPath.Combine(ExtractFilePath(Application.ExeName), 'borsa.db');
  FDConnection1.Params.Values['CharacterSet'] := 'UTF8';
  FDConnection1.Connected := True;

  // Admin hesabı yoksa oluştur
  lQ := TFDQuery.Create(nil);
  try
    lQ.Connection := FDConnection1;
    lQ.SQL.Text := 'SELECT COUNT(*) AS Cnt FROM Users';
    lQ.Open;
    if lQ.FieldByName('Cnt').AsInteger = 0 then
    begin
      lQ.Close;
      lSalt := GenerateSalt;
      lHash := HashPassword('admin', lSalt);
      lQ.SQL.Text := 'INSERT INTO Users (Username, PasswordHash, PasswordSalt) VALUES (:User, :Hash, :Salt)';
      lQ.ParamByName('User').AsString := 'admin';
      lQ.ParamByName('Hash').AsString := lHash;
      lQ.ParamByName('Salt').AsString := lSalt;
      lQ.ExecSQL;
    end;
    lQ.Close;
  finally
    lQ.Free;
  end;

  mmInfo.Lines.Add('✓ ' + SDbOperational);
  AppLog.Log(llInfo, 'SQLite connected: borsa.db');
end;

procedure TfrmMain.LogAnalysisToDB(const Ticker, Price, RSI, Score, Verdict,
  PE, Ebitda, Target, Valuation, AnalystUpside: string);
var
  lQ: TFDQuery;
begin
  lQ := CreateQuery;
  try
    lQ.SQL.Text :=
      'INSERT INTO AnalysisLog (UserID, Ticker, Price, RSI, SignalScore, Verdict, ' +
      'PERatio, EbitdaRatio, Target, Valuation, AnalystUpside) ' +
      'VALUES (:UID, :Ticker, :Price, :RSI, :Score, :Verdict, :PE, :Ebitda, :Target, ' +
      ':Valuation, :AnalystUpside)';
    lQ.ParamByName('UID').AsInteger         := FLoggedUserID;
    lQ.ParamByName('Ticker').AsString       := Ticker;
    lQ.ParamByName('Price').AsString        := Price;
    lQ.ParamByName('RSI').AsString          := RSI;
    lQ.ParamByName('Score').AsString        := Score;
    lQ.ParamByName('Verdict').AsWideString  := Verdict;
    lQ.ParamByName('PE').AsString           := PE;
    lQ.ParamByName('Ebitda').AsString       := Ebitda;
    lQ.ParamByName('Target').AsString       := Target;
    lQ.ParamByName('Valuation').AsString    := Valuation;
    lQ.ParamByName('AnalystUpside').AsString := AnalystUpside;
    lQ.ExecSQL;
  finally
    lQ.Free;
  end;
end;

procedure TfrmMain.LoadHistoryFromDB(const FilterTicker: string);
var
  lQ: TFDQuery;
  lNewItem: TListItem;
  lFS: TFormatSettings;
  lPrice, lTarget, lPercent: Double;
begin
  lvHistory.Items.BeginUpdate;
  try
    lvHistory.Items.Clear;
    lQ := CreateQuery;
    try
      if FilterTicker <> '' then
      begin
        lQ.SQL.Text := 'SELECT * FROM AnalysisLog WHERE UserID = :UID AND Ticker = :Tick ORDER BY AnalysisDate DESC';
        lQ.ParamByName('UID').AsInteger := FLoggedUserID;
        lQ.ParamByName('Tick').AsString := FilterTicker;
      end
      else
      begin
        lQ.SQL.Text := 'SELECT * FROM AnalysisLog WHERE UserID = :UID ORDER BY AnalysisDate DESC';
        lQ.ParamByName('UID').AsInteger := FLoggedUserID;
      end;
      lQ.Open;

      lFS := TFormatSettings.Create;
      lFS.DecimalSeparator := '.';

      while not lQ.Eof do
      begin
        lNewItem := lvHistory.Items.Add;
        lNewItem.Caption := lQ.FieldByName('AnalysisDate').AsString;
        lNewItem.SubItems.Add(lQ.FieldByName('Ticker').AsString);        // [0]
        lNewItem.SubItems.Add(lQ.FieldByName('Price').AsString);         // [1]
        lNewItem.SubItems.Add(lQ.FieldByName('RSI').AsString);           // [2]
        lNewItem.SubItems.Add(lQ.FieldByName('SignalScore').AsString);   // [3]
        lNewItem.SubItems.Add(lQ.FieldByName('Verdict').AsWideString);   // [4]
        lNewItem.SubItems.Add(lQ.FieldByName('PERatio').AsString);       // [5]
        lNewItem.SubItems.Add(lQ.FieldByName('EbitdaRatio').AsString);   // [6]
        lNewItem.SubItems.Add(lQ.FieldByName('Target').AsString);        // [7]

        try
          lPrice  := StrToFloat(lQ.FieldByName('Price').AsString, lFS);
          lTarget := StrToFloat(lQ.FieldByName('Target').AsString, lFS);
          if lPrice > 0 then
            lPercent := ((lTarget - lPrice) / lPrice) * 100
          else
            lPercent := 0;
          lNewItem.SubItems.Add(FormatFloat('0.00', lPercent));           // [8]
        except
          lNewItem.SubItems.Add('');
        end;

        lNewItem.SubItems.Add(lQ.FieldByName('Valuation').AsString);     // [9]
        lNewItem.SubItems.Add(lQ.FieldByName('AnalystUpside').AsString); // [10]

        lQ.Next;
      end;
    finally
      lQ.Free;
    end;
  finally
    lvHistory.Items.EndUpdate;
  end;
end;

// ═══════════════════════════════════════════════════════════
// STARTUP
// ═══════════════════════════════════════════════════════════

procedure TfrmMain.FormClose(Sender: TObject; var Action: TCloseAction);
begin
  FCancelScan := True;
  Sleep(200);
end;

procedure TfrmMain.FormCreate(Sender: TObject);
begin
  Application.OnException := GlobalExceptionHandler;
  FAllStocksList := TList<TPair<string, string>>.Create;
  FCancelScan := False;

  FDBLock := TCriticalSection.Create;

  pcMain.ActivePageIndex := 0;
  InitializeDatabase;
  TStyleManager.SetStyle('Carbon');

  if not ShowLoginDialog then
  begin
    Application.Terminate;
    Exit;
  end;

  Caption := Format('%s v%s — %s', [SAppTitle, GetAppVersion, FLoggedUser]);

  PythonEngine1.UseLastKnownVersion := False;
  PythonEngine1.DllName    := 'python314.dll';
  PythonEngine1.RegVersion := '3.14';

  try
    PythonEngine1.LoadDll;
    mmInfo.Lines.Clear;
    mmInfo.Lines.Add('✓ ' + SPythonLinked);
  except
    on E: Exception do
      mmInfo.Lines.Add('⚠️ ' + Format(SPythonWarning, [E.Message]));
  end;

  LoadUserSettings;
  LoadUserStocks;
  LoadAllStocksFromDB;
  BackupDB;
  pcMainTabs.ActivePageIndex := 0;
  CheckPythonDependencies;
  UpdateStatus('Ready | Build: ' + GetAppBuildDate);
  AppLog.Log(llInfo, 'App started v%s', [GetAppVersion]);
end;

procedure TfrmMain.miAddStockClick(Sender: TObject);
var
  lCode: string;
  lI: Integer;
  lQ: TFDQuery;
begin
  if not InputQuery('Add Stock', 'Ticker Symbol:', lCode) then Exit;
  lCode := Trim(lCode).ToUpper;
  if lCode = '' then Exit;

  for lI := 0 to lvStocks.Items.Count - 1 do
    if SameText(lvStocks.Items[lI].Caption, lCode) then
    begin
      ShowMessage(SDuplicateStock);
      Exit;
    end;

  lQ := CreateQuery;
  try
    lQ.SQL.Text := 'INSERT INTO BISTSymbols(Ticker, IsActive) VALUES (:Ticker, 1)';
    lQ.ParamByName('Ticker').AsString := lCode;
    lQ.ExecSQL;
    var lNewItem := lvAllStocks.Items.Add;
    lNewItem.Caption := lCode;
    lNewItem.SubItems.Add('');
    mmInfo.Lines.Add('➕ ' + Format(SStockAdded, [lCode]));
  finally
    lQ.Free;
  end;
end;

procedure TfrmMain.miCancelScanClick(Sender: TObject);
begin
  FCancelScan := True;
  mmInfo.Lines.Add('⛔ Scan cancelled by user.');
end;

procedure TfrmMain.miDeleteStockClick(Sender: TObject);
var
  lTicker: string;
  lQ: TFDQuery;
begin
  if lvAllStocks.Selected = nil then Exit;
  lTicker := lvAllStocks.Selected.Caption;

  if MessageDlg(Format(SRemoveConfirm, [lTicker]), mtConfirmation, [mbYes, mbNo], 0) = mrYes then
  begin
    lQ := CreateQuery;
    try
      lQ.SQL.Text := 'DELETE FROM BISTSymbols WHERE Ticker = :Ticker';
      lQ.ParamByName('Ticker').AsString := lTicker;
      lQ.ExecSQL;
      lvAllStocks.Selected.Delete;
      AddRemoveToFavorites(Remove, lTicker, FLoggedUserID);
      lvSummary.Items.Clear;
      lvTechnical.Items.Clear;
      lvFundamentalAndBacktest.Items.Clear;
      imgAnalysisChart.Picture := nil;
      LoadHistoryFromDB('');
    finally
      lQ.Free;
    end;
  end;
end;

procedure TfrmMain.AddRemoveToFavorites(const AAction: TAddRemoveAction;
  ATicker: String; const AUserID: Integer);
begin
  if AAction = Add then
  begin
    for var lI := 0 to lvStocks.Items.Count - 1 do
      if SameText(lvStocks.Items[lI].Caption, ATicker) then
      begin
        ShowMessage(SDuplicateStock);
        Exit;
      end;

    var lQ := CreateQuery;
    try
      lQ.SQL.Text := 'INSERT INTO UserStocks (UserID, Ticker) VALUES (:UID, :Tick)';
      lQ.ParamByName('UID').AsInteger := AUserID;
      lQ.ParamByName('Tick').AsString := ATicker;
      lQ.ExecSQL;
      var lNewItem := lvStocks.Items.Add;
      lNewItem.Caption := ATicker;
      lNewItem.SubItems.Add('');
      mmInfo.Lines.Add('➕ ' + Format(SStockAdded, [ATicker]));
    finally
      lQ.Free;
    end;
  end
  else
  begin
    if lvStocks.Selected = nil then Exit;
    if MessageDlg(Format(SRemoveConfirm, [ATicker]), mtConfirmation, [mbYes, mbNo], 0) = mrYes then
    begin
      var lQ := CreateQuery;
      try
        lQ.SQL.Text := 'DELETE FROM UserStocks WHERE UserID = :UID AND Ticker = :Tick';
        lQ.ParamByName('UID').AsInteger := AUserID;
        lQ.ParamByName('Tick').AsString := ATicker;
        lQ.ExecSQL;
        lvStocks.Selected.Delete;
        lvSummary.Items.Clear;
        lvTechnical.Items.Clear;
        lvFundamentalAndBacktest.Items.Clear;
        imgAnalysisChart.Picture := nil;
        LoadHistoryFromDB('');
      finally
        lQ.Free;
      end;
    end;
  end;
end;

procedure TfrmMain.BackupDB;
var
  lDBPath, lBackupDir: string;
begin
  lDBPath   := FDConnection1.Params.Values['Database'];
  lBackupDir := TPath.Combine(ExtractFilePath(Application.ExeName), 'Backups');

  TTask.Run(procedure
  var
    lResult: TBackupResult;
  begin
    lResult := BackupDatabaseFile(lDBPath, lBackupDir);
    if lResult.Success then
      CleanOldBackups(lBackupDir, 5);
  end);
end;

procedure TfrmMain.FormDestroy(Sender: TObject);
begin
  FreeAndNil(FAllStocksList);
  FDConnection1.Connected := False;
  FreeAndNil(FDBLock);
  AppLog.Log(llInfo, 'App closed');
end;

// ═══════════════════════════════════════════════════════════
// AUTO-UPDATE: Python dependencies
// ═══════════════════════════════════════════════════════════

procedure TfrmMain.CheckPythonDependencies;
begin
  TTask.Run(procedure
  var
    lReqFile, lCmd: string;
    lResult: TProcessResult;
  begin
    lReqFile := TPath.Combine(ExtractFilePath(FActiveScriptPath), 'requirements.txt');
    if not TFile.Exists(lReqFile) then Exit;

    lCmd := Format('"%s" -m pip install -r "%s" --quiet --disable-pip-version-check',
      [FActivePythonExe, lReqFile]);
    lResult := RunProcess(lCmd, ExtractFilePath(FActiveScriptPath), 60000);

    TThread.Synchronize(nil, procedure
    begin
      if lResult.Success then
        mmInfo.Lines.Add('✓ ' + SPipCheckOk)
      else
        mmInfo.Lines.Add('⚠ ' + SPipCheckFail);
    end);
  end);
end;

// ═══════════════════════════════════════════════════════════
// SETTINGS
// ═══════════════════════════════════════════════════════════

procedure TfrmMain.LoadUserStocks;
var
  lQ: TFDQuery;
  lNewItem: TListItem;
begin
  lvStocks.Items.BeginUpdate;
  try
    lvStocks.Items.Clear;
    lQ := CreateQuery;
    try
      lQ.SQL.Text :=
        'SELECT us.Ticker, ' +
        '  (SELECT al.Verdict FROM AnalysisLog al WHERE al.Ticker = us.Ticker AND al.UserID = us.UserID ORDER BY al.AnalysisDate DESC LIMIT 1) AS LastVerdict ' +
        'FROM UserStocks us WHERE us.UserID = :UID ORDER BY us.Ticker ASC';
      lQ.ParamByName('UID').AsInteger := FLoggedUserID;
      lQ.Open;
      while not lQ.Eof do
      begin
        lNewItem := lvStocks.Items.Add;
        lNewItem.Caption := lQ.FieldByName('Ticker').AsString;
        lNewItem.SubItems.Add(lQ.FieldByName('LastVerdict').AsString);
        lQ.Next;
      end;
    finally
      lQ.Free;
    end;
  finally
    lvStocks.Items.EndUpdate;
  end;
end;

procedure TfrmMain.LoadUserSettings;
var
  lQ: TFDQuery;
  lThemeName: string;
begin
  lQ := CreateQuery;
  try
    lQ.SQL.Text := 'SELECT * FROM UserSettings WHERE UserID = :UID';
    lQ.ParamByName('UID').AsInteger := FLoggedUserID;
    lQ.Open;
    if not lQ.Eof then
    begin
      FActivePythonExe  := lQ.FieldByName('PythonExe').AsString;
      FActiveScriptPath := lQ.FieldByName('ScriptPath').AsString;
      FActiveOutputDir  := lQ.FieldByName('OutputDir').AsString;
      FActivePeriod     := lQ.FieldByName('AnalysisPeriod').AsString;
      lThemeName        := Trim(lQ.FieldByName('ThemeName').AsString);
      if (lThemeName <> '') and (TStyleManager.Style[lThemeName] <> nil) then
        TStyleManager.SetStyle(lThemeName);
    end
    else
    begin
      FActivePythonExe  := 'python';
      FActivePeriod     := '1y';
      FActiveScriptPath := TPath.Combine(ExtractFilePath(Application.ExeName), 'borsa.py');
      FActiveOutputDir  := TPath.Combine(ExtractFilePath(Application.ExeName), 'Arsiv');
    end;
  finally
    lQ.Free;
  end;
end;

procedure TfrmMain.miSettingsClick(Sender: TObject);
var
  lSettingsForm: TfrmSettings;
begin
  if FLoggedUserID <> 1 then
  begin
    ShowMessage(SAccessRestricted);
    Exit;
  end;

  lSettingsForm := TfrmSettings.Create(Self);
  try
    lSettingsForm.CurrentUserID := FLoggedUserID;
    lSettingsForm.DBConnection  := FDConnection1;
    lSettingsForm.ShowModal;
    LoadUserSettings;
    LoadUserStocks;
  finally
    lSettingsForm.Free;
  end;
end;

// ═══════════════════════════════════════════════════════════
// ANALYSIS
// ═══════════════════════════════════════════════════════════

procedure TfrmMain.HandleAnalysisResult(const Ticker, OutputDir: string;
  out Price, Rsi, Score, Verdict, PE, Ebitda, Target,
      Valuation, AnalystUpside: string);
var
  lJsonFile, lImgPath: string;
begin
  Price := ''; Rsi := ''; Score := ''; Verdict := '';
  PE := ''; Ebitda := ''; Target := '';
  Valuation := ''; AnalystUpside := '';

  lJsonFile := TPath.Combine(ExtractFilePath(FActiveScriptPath), 'json_results\' + Ticker + '.json');

  if TFile.Exists(lJsonFile) then
  begin
    PopulateMultiColumnTablesFromJSON(lJsonFile, Ticker,
      Price, Rsi, Score, Verdict, PE, Ebitda, Target,
      Valuation, AnalystUpside);
    try TFile.Delete(lJsonFile); except end;

    FDBLock.Enter;
    try
      LogAnalysisToDB(Ticker, Price, Rsi, Score, Verdict, PE, Ebitda, Target,
        Valuation, AnalystUpside);
      LoadHistoryFromDB(Ticker);
    finally
      FDBLock.Leave;
    end;

    AppLog.Log(llInfo, '%s: %s (Score=%s)', [Ticker, Verdict, Score]);
  end
  else
    mmInfo.Lines.Add('⚠ ' + Format(SJsonNotFound, [Ticker]));

  lImgPath := TPath.Combine(OutputDir,
    Format('%s_%s_terminal.png', [FormatDateTime('yyyy-mm-dd', Now), Ticker]));
  if TFile.Exists(lImgPath) then
    imgAnalysisChart.Picture.LoadFromFile(lImgPath)
  else
  begin
    imgAnalysisChart.Picture := nil;
    mmInfo.Lines.Add('⚠ ' + SChartNotFound);
  end;
end;

procedure TfrmMain.PopulateMultiColumnTablesFromJSON(const FilePath: string; const Ticker: string;
  out OutPrice, OutRsi, OutScore, OutVerdict, OutPE, OutEbitda, OutTarget, OutValuation, OutAnalystUpside: string);
var
  lJSONValue, lVal: TJSONValue;
  lRoot, lSignal, lMetrics, lBacktest, lRegime, lExtended: TJSONObject;
  lDetails: TJSONArray;
  lI: Integer;
  lSummaryItem, lNewGridItem: TListItem;
  lDetail: TJSONObject;
  lTarget, lStopLoss, lADX, lZScore, lConfidence, lRegimeStr: string;

  function SafeVal(AObj: TJSONObject; const AKey: string): string;
  var
    v: TJSONValue;
  begin
    Result := '';
    if AObj = nil then Exit;
    v := AObj.GetValue(AKey);
    if v <> nil then Result := v.Value;
  end;

begin
  OutPrice := ''; OutRsi := ''; OutScore := ''; OutVerdict := '';
  OutPE := ''; OutEbitda := ''; OutTarget := ''; OutValuation := ''; OutAnalystUpside  := '';
  if not TFile.Exists(FilePath) then Exit;

  lJSONValue := TJSONObject.ParseJSONValue(TFile.ReadAllText(FilePath, TEncoding.UTF8));
  if not (lJSONValue is TJSONObject) then
  begin
    lJSONValue.Free;
    Exit;
  end;

  try
    lRoot := lJSONValue as TJSONObject;

    lVal := lRoot.GetValue('signal');
    if not (lVal is TJSONObject) then Exit;
    lSignal := lVal as TJSONObject;

    lVal := lRoot.GetValue('metrics');
    if lVal is TJSONObject then lMetrics := lVal as TJSONObject else lMetrics := nil;

    lVal := lRoot.GetValue('backtest');
    if lVal is TJSONObject then lBacktest := lVal as TJSONObject else lBacktest := nil;

    lVal := lRoot.GetValue('regime');
    if lVal is TJSONObject then lRegime := lVal as TJSONObject else lRegime := nil;

    lVal := lRoot.GetValue('extended');
    if lVal is TJSONObject then lExtended := lVal as TJSONObject else lExtended := nil;

    lVal := lRoot.GetValue('details');
    if lVal is TJSONArray then lDetails := lVal as TJSONArray else lDetails := nil;

    OutPrice    := SafeVal(lSignal, 'close');
    OutRsi      := SafeVal(lSignal, 'rsi');
    OutScore    := SafeVal(lSignal, 'score');
    OutVerdict  := SafeVal(lSignal, 'verdict');
    lTarget     := SafeVal(lSignal, 'target');
    lStopLoss   := SafeVal(lSignal, 'stop_loss');
    lADX        := SafeVal(lSignal, 'adx');
    lZScore     := SafeVal(lSignal, 'z_score');
    lConfidence := SafeVal(lSignal, 'confidence');
    OutPE       := SafeVal(lMetrics, 'pe_ratio');
    OutEbitda   := SafeVal(lMetrics, 'ev_ebitda');
    OutTarget   := SafeVal(lSignal, 'target');
    lRegimeStr  := SafeVal(lRegime, 'regime');
    OutValuation     := SafeVal(lMetrics, 'valuation_status');
    OutAnalystUpside := SafeVal(lExtended, 'analyst_upside_pct');

    // ── SUMMARY ──────────────────────────────────────
    lvSummary.Items.BeginUpdate;
    try
      lvSummary.Items.Clear;
      lSummaryItem := lvSummary.Items.Add;
      lSummaryItem.Caption := FormatDateTime('yyyy-mm-dd hh:nn', Now);
      lSummaryItem.SubItems.Add(Ticker);          // [0]
      lSummaryItem.SubItems.Add(OutPrice);        // [1]
      lSummaryItem.SubItems.Add(OutRsi);          // [2]
      lSummaryItem.SubItems.Add(OutScore);        // [3]
      lSummaryItem.SubItems.Add(OutVerdict);      // [4]
      lSummaryItem.SubItems.Add(OutPE);           // [5]
      lSummaryItem.SubItems.Add(OutEbitda);       // [6]
      lSummaryItem.SubItems.Add(lTarget);         // [7]
      lSummaryItem.SubItems.Add(UpperCase(lRegimeStr)); // [8] Regime
      lSummaryItem.SubItems.Add(lConfidence + '%');     // [9] Confidence
    finally
      lvSummary.Items.EndUpdate;
    end;

    // ── FUNDAMENTAL & BACKTEST & EXTENDED ────────────
    lvFundamentalAndBacktest.Items.BeginUpdate;
    try
      lvFundamentalAndBacktest.Items.Clear;

      lNewGridItem := lvFundamentalAndBacktest.Items.Add;
      lNewGridItem.Caption := 'Yabancı Oranı %';
      lNewGridItem.SubItems.Add(SafeVal(lMetrics, 'yabanci_orani'));
      lNewGridItem.SubItems.Add('Fundamental');

      lNewGridItem := lvFundamentalAndBacktest.Items.Add;
      lNewGridItem.Caption := 'Halka Açıklık %';
      lNewGridItem.SubItems.Add(SafeVal(lMetrics, 'halka_aciklik'));
      lNewGridItem.SubItems.Add('Fundamental');

      // Signal
      lNewGridItem := lvFundamentalAndBacktest.Items.Add;
      lNewGridItem.Caption := 'Target';
      lNewGridItem.SubItems.Add(lTarget);
      lNewGridItem.SubItems.Add('Signal');

      lNewGridItem := lvFundamentalAndBacktest.Items.Add;
      lNewGridItem.Caption := 'Stop Loss';
      lNewGridItem.SubItems.Add(lStopLoss);
      lNewGridItem.SubItems.Add('Signal');

      lNewGridItem := lvFundamentalAndBacktest.Items.Add;
      lNewGridItem.Caption := 'Confidence';
      lNewGridItem.SubItems.Add(lConfidence + '%');
      lNewGridItem.SubItems.Add('Signal');

      lNewGridItem := lvFundamentalAndBacktest.Items.Add;
      lNewGridItem.Caption := 'ADX';
      lNewGridItem.SubItems.Add(lADX);
      lNewGridItem.SubItems.Add('Signal');

      lNewGridItem := lvFundamentalAndBacktest.Items.Add;
      lNewGridItem.Caption := 'Z-Score';
      lNewGridItem.SubItems.Add(lZScore);
      lNewGridItem.SubItems.Add('Signal');

      // Fundamental
      lNewGridItem := lvFundamentalAndBacktest.Items.Add;
      lNewGridItem.Caption := 'F/K';
      lNewGridItem.SubItems.Add(OutPE);
      lNewGridItem.SubItems.Add('Fundamental');

      lNewGridItem := lvFundamentalAndBacktest.Items.Add;
      lNewGridItem.Caption := 'FD/FAVÖK';
      lNewGridItem.SubItems.Add(OutEbitda);
      lNewGridItem.SubItems.Add('Fundamental');

      // Regime
      if lRegime <> nil then
      begin
        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Market Regime';
        lNewGridItem.SubItems.Add(UpperCase(SafeVal(lRegime, 'regime')));
        lNewGridItem.SubItems.Add('Regime');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Hurst Exponent';
        lNewGridItem.SubItems.Add(SafeVal(lRegime, 'hurst'));
        lNewGridItem.SubItems.Add('Regime');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Choppiness';
        lNewGridItem.SubItems.Add(SafeVal(lRegime, 'choppiness'));
        lNewGridItem.SubItems.Add('Regime');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'ATR Percentile';
        lNewGridItem.SubItems.Add(SafeVal(lRegime, 'atr_percentile') + '%');
        lNewGridItem.SubItems.Add('Regime');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'XU100 Regime';
        lNewGridItem.SubItems.Add(UpperCase(SafeVal(lRegime, 'xu100_regime')));
        lNewGridItem.SubItems.Add('Regime');
      end;

      // Extended
      if lExtended <> nil then
      begin
        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Weekly Trend';
        lNewGridItem.SubItems.Add(SafeVal(lExtended, 'weekly_trend'));
        lNewGridItem.SubItems.Add('Extended');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Analyst Upside';
        lNewGridItem.SubItems.Add(SafeVal(lExtended, 'analyst_upside_pct') + '%');
        lNewGridItem.SubItems.Add('Extended');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Analyst Target';
        lNewGridItem.SubItems.Add(SafeVal(lExtended, 'analyst_target'));
        lNewGridItem.SubItems.Add('Extended');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Insider Action';
        lNewGridItem.SubItems.Add(SafeVal(lExtended, 'insider_action'));
        lNewGridItem.SubItems.Add('Extended');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Revenue Growth';
        lNewGridItem.SubItems.Add(SafeVal(lExtended, 'revenue_growth') + '%');
        lNewGridItem.SubItems.Add('Extended');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Debt/Equity';
        lNewGridItem.SubItems.Add(SafeVal(lExtended, 'debt_to_equity'));
        lNewGridItem.SubItems.Add('Extended');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'FCF Positive';
        lNewGridItem.SubItems.Add(SafeVal(lExtended, 'fcf_positive'));
        lNewGridItem.SubItems.Add('Extended');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Seasonality';
        lNewGridItem.SubItems.Add(SafeVal(lExtended, 'seasonality'));
        lNewGridItem.SubItems.Add('Extended');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Volatility Regime';
        lNewGridItem.SubItems.Add(SafeVal(lExtended, 'volatility_regime'));
        lNewGridItem.SubItems.Add('Extended');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Squeeze';
        lNewGridItem.SubItems.Add(SafeVal(lExtended, 'squeeze'));
        lNewGridItem.SubItems.Add('Extended');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Kelly (Half%)';
        lNewGridItem.SubItems.Add(SafeVal(lExtended, 'kelly_half_pct') + '%');
        lNewGridItem.SubItems.Add('Extended');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'RRG Quadrant';
        lNewGridItem.SubItems.Add(UpperCase(SafeVal(lExtended, 'rrg_quadrant')));
        lNewGridItem.SubItems.Add('Extended');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Probability WR';
        lNewGridItem.SubItems.Add(SafeVal(lExtended, 'probability_wr') + '%');
        lNewGridItem.SubItems.Add('Extended');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Prob. Sample';
        lNewGridItem.SubItems.Add(SafeVal(lExtended, 'probability_sample'));
        lNewGridItem.SubItems.Add('Extended');
      end;

      // Backtest
      if lBacktest <> nil then
      begin
        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Return %';
        lNewGridItem.SubItems.Add(SafeVal(lBacktest, 'total_return'));
        lNewGridItem.SubItems.Add('Backtest');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Trades';
        lNewGridItem.SubItems.Add(SafeVal(lBacktest, 'total_trades'));
        lNewGridItem.SubItems.Add('Backtest');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Win Rate %';
        lNewGridItem.SubItems.Add(SafeVal(lBacktest, 'win_rate'));
        lNewGridItem.SubItems.Add('Backtest');

        lNewGridItem := lvFundamentalAndBacktest.Items.Add;
        lNewGridItem.Caption := 'Max DD %';
        lNewGridItem.SubItems.Add(SafeVal(lBacktest, 'max_drawdown'));
        lNewGridItem.SubItems.Add('Backtest');
      end;
    finally
      lvFundamentalAndBacktest.Items.EndUpdate;
    end;

    // ── TECHNICAL DETAILS ────────────────────────────
    lvTechnical.Items.BeginUpdate;
    try
      lvTechnical.Items.Clear;
      if lDetails <> nil then
        for lI := 0 to lDetails.Count - 1 do
        begin
          if not (lDetails.Items[lI] is TJSONObject) then Continue;
          lDetail := lDetails.Items[lI] as TJSONObject;
          lNewGridItem := lvTechnical.Items.Add;
          lNewGridItem.Caption := SafeVal(lDetail, 'points');
          lNewGridItem.SubItems.Add(SafeVal(lDetail, 'name'));
          lNewGridItem.SubItems.Add(SafeVal(lDetail, 'desc'));
        end;
    finally
      lvTechnical.Items.EndUpdate;
    end;
  finally
    lJSONValue.Free;
  end;
end;

// ═══════════════════════════════════════════════════════════
// SINGLE ANALYSIS
// ═══════════════════════════════════════════════════════════

procedure TfrmMain.lvStocksDblClick(Sender: TObject);
var
  lSelectedTicker, lPExe, lSPath, lODir, lPeriod: string;
  lSelectedIndex: Integer;
begin
  if lvStocks.Selected = nil then Exit;
  lSelectedTicker := lvStocks.Selected.Caption;
  lSelectedIndex := lvStocks.Selected.Index;

  lPExe   := FActivePythonExe;
  lSPath  := FActiveScriptPath;
  lODir   := FActiveOutputDir;
  lPeriod := FActivePeriod;

  mmInfo.Lines.Add('⏳ ' + Format(SAnalyzing, [lSelectedTicker]));
  UpdateStatus(Format(SAnalyzing, [lSelectedTicker]));
  lvSummary.Items.Clear;
  lvTechnical.Items.Clear;
  lvFundamentalAndBacktest.Items.Clear;

  TTask.Run(procedure
  var
    lCmd: string;
    lResult: TProcessResult;
    lPrice, lRsi, lScore, lVerdict, lPE, lEbitda, lTarget, lValuation, lAnalystUpside: string;
  begin
    lCmd := Format('"%s" "%s" %s --period %s', [lPExe, lSPath, lSelectedTicker, LowerCase(lPeriod)]);
    lResult := RunProcess(lCmd, ExtractFilePath(lSPath), 180000);

    TThread.Synchronize(nil, procedure
    begin
      if Application.Terminated or (csDestroying in ComponentState) then Exit;

      if lResult.Success then
      begin
        HandleAnalysisResult(lSelectedTicker, lODir, lPrice, lRsi, lScore, lVerdict, lPE, lEbitda, lTarget, lValuation, lAnalystUpside);

        // lvStocks verdict güncelle
        if (lVerdict <> '') and (lSelectedIndex < lvStocks.Items.Count) and
           SameText(lvStocks.Items[lSelectedIndex].Caption, lSelectedTicker) then
        begin
          while lvStocks.Items[lSelectedIndex].SubItems.Count < 1 do
            lvStocks.Items[lSelectedIndex].SubItems.Add('');
          lvStocks.Items[lSelectedIndex].SubItems[0] := lVerdict;
        end;

        mmInfo.Lines.Add('✓ ' + Format(SAnalysisComplete, [lSelectedTicker]));
        ShowNotification(lSelectedTicker, lVerdict + ' | Score: ' + lScore);
      end
      else if lResult.TimedOut then
        mmInfo.Lines.Add('⏰ ' + Format(STimeout, [lSelectedTicker]))
      else
      begin
        mmInfo.Lines.Add('❌ ' + Format(SAnalysisFailed, [lSelectedTicker]));
        if lResult.StdError <> '' then
          mmInfo.Lines.Add('   ' + Copy(lResult.StdError, 1, 300));
      end;

      UpdateStatus('Ready');
    end);
  end);
end;

// ═══════════════════════════════════════════════════════════
// BULK SCAN
// ═══════════════════════════════════════════════════════════

procedure TfrmMain.miScanAllClick(Sender: TObject);
var
  lTickerList: TStringList;
  lI: Integer;
  lPExe, lSPath, lODir, lPeriod: string;
begin
  if lvStocks.Items.Count = 0 then
  begin
    ShowMessage(SNoStocks);
    Exit;
  end;
  FCancelScan := False;
  mmInfo.Lines.Add('⚡ ' + Format(SBulkScanStarted, [lvStocks.Items.Count]));

  lTickerList := TStringList.Create;
  for lI := 0 to lvStocks.Items.Count - 1 do
    lTickerList.Add(lvStocks.Items[lI].Caption);

  lPExe   := FActivePythonExe;
  lSPath  := FActiveScriptPath;
  lODir   := FActiveOutputDir;
  lPeriod := FActivePeriod;

  lvSummary.Items.Clear;
  lvTechnical.Items.Clear;
  lvFundamentalAndBacktest.Items.Clear;

  TTask.Run(procedure
  var
    lIdx: Integer;
    lTicker, lCmd: string;
    lResult: TProcessResult;
    lPrice, lRsi, lScore, lVerdict, lPE, lEbitda, lTarget, lValuation, lAnalystUpside : string;
  begin
    try
      for lIdx := 0 to lTickerList.Count - 1 do
      begin
        if FCancelScan then Break;
        lTicker := lTickerList[lIdx];
        lCmd := Format('"%s" "%s" %s --period %s', [lPExe, lSPath, lTicker, LowerCase(lPeriod)]);
        lResult := RunProcess(lCmd, ExtractFilePath(lSPath), 180000);

        TThread.Synchronize(nil, procedure
        begin
          if Application.Terminated or (csDestroying in ComponentState) then Exit;
          UpdateStatus(Format(SScanProgress, [lIdx + 1, lTickerList.Count, lTicker]),
            Round((lIdx + 1) / lTickerList.Count * 100));
          if lResult.Success then
          begin
            HandleAnalysisResult(lTicker, lODir, lPrice, lRsi, lScore, lVerdict, lPE, lEbitda, lTarget, lValuation, lAnalystUpside);
            mmInfo.Lines.Add('  ✓ ' + lTicker + ': ' + lVerdict);
          end
          else
            mmInfo.Lines.Add('  ❌ ' + lTicker);
        end);
      end;

      TThread.Synchronize(nil, procedure
      begin
        if Application.Terminated or (csDestroying in ComponentState) then Exit;
        LoadHistoryFromDB('');
        mmInfo.Lines.Add('✓ ' + SBulkScanDone);
        UpdateStatus('Ready');
        if FCancelScan then
          mmInfo.Lines.Add('⛔ Bulk scan cancelled.')
        else
        begin
          mmInfo.Lines.Add('✓ ' + SBulkScanDone);
          ShowNotification('Scan Complete', Format('%d symbols analyzed', [lTickerList.Count]));
        end;
      end);
    finally
      lTickerList.Free;
    end;
  end);
end;

// ═══════════════════════════════════════════════════════════
// NOTIFICATION
// ═══════════════════════════════════════════════════════════

procedure TfrmMain.ShowNotification(const Title, Msg: string);
var
  lNID: TNotifyIconData;
begin
  Exit; // Test sürecinde devre dışı bırakıldı.
  ZeroMemory(@lNID, SizeOf(lNID));
  lNID.cbSize := SizeOf(lNID);
  lNID.Wnd    := Self.Handle;
  lNID.uID    := 1;
  lNID.uFlags := NIF_INFO or NIF_ICON;
  lNID.hIcon  := Application.Icon.Handle;
  lNID.dwInfoFlags := NIIF_INFO;
  StrPLCopy(lNID.szInfoTitle, Title, 63);
  StrPLCopy(lNID.szInfo, Msg, 255);
  Shell_NotifyIcon(NIM_ADD, @lNID);
  Shell_NotifyIcon(NIM_MODIFY, @lNID);
  Shell_NotifyIcon(NIM_DELETE, @lNID);
end;

// ═══════════════════════════════════════════════════════════
// EXPORT
// ═══════════════════════════════════════════════════════════

procedure TfrmMain.miExportAllClick(Sender: TObject);
var
  lSD: TSaveDialog;
begin
  lSD := TSaveDialog.Create(nil);
  try
    lSD.Filter := 'CSV Files (*.csv)|*.csv';
    lSD.DefaultExt := 'csv';
    lSD.FileName := 'history_' + FormatDateTime('yyyymmdd', Now) + '.csv';
    if lSD.Execute then
    begin
      if ExportListViewToCSV(lvHistory, lSD.FileName) then
        mmInfo.Lines.Add('✓ ' + Format(SExportSuccess, [lSD.FileName]))
      else
        mmInfo.Lines.Add('⚠ ' + SExportFailed);
    end;
  finally
    lSD.Free;
  end;
end;

procedure TfrmMain.miExportCSVClick(Sender: TObject);
var
  lSD: TSaveDialog;
begin
  lSD := TSaveDialog.Create(nil);
  try
    lSD.Filter := 'CSV Files (*.csv)|*.csv';
    lSD.DefaultExt := 'csv';
    lSD.FileName := 'history_' + FormatDateTime('yyyymmdd', Now) + '.csv';
    if lSD.Execute then
    begin
      if ExportListViewToCSV(lvHistory, lSD.FileName) then
        mmInfo.Lines.Add('✓ ' + Format(SExportSuccess, [lSD.FileName]))
      else
        mmInfo.Lines.Add('⚠ ' + SExportFailed);
    end;
  finally
    lSD.Free;
  end;
end;

// ═══════════════════════════════════════════════════════════
// ABOUT
// ═══════════════════════════════════════════════════════════

procedure TfrmMain.miAboutClick(Sender: TObject);
begin
  ShowMessage(Format('%s%sVersion: %s%sBuild: %s%sUser: %s%sDB: SQLite',
    [SAppTitle, sLineBreak, GetAppVersion, sLineBreak, GetAppBuildDate, sLineBreak, FLoggedUser, sLineBreak]));
end;

// ═══════════════════════════════════════════════════════════
// UI EVENTS
// ═══════════════════════════════════════════════════════════

procedure TfrmMain.lvStocksClick(Sender: TObject);
var
  lClickedTicker: string;
  lFiles: TArray<string>;
begin
  if lvStocks.Selected = nil then Exit;
  lClickedTicker := lvStocks.Selected.Caption;
  LoadHistoryFromDB(lClickedTicker);

  if TDirectory.Exists(FActiveOutputDir) then
  begin
    lFiles := TDirectory.GetFiles(FActiveOutputDir, '*' + lClickedTicker + '*_terminal.png');
    if Length(lFiles) > 0 then
    begin
      TArray.Sort<string>(lFiles);
      imgAnalysisChart.Picture.LoadFromFile(lFiles[Length(lFiles) - 1]);
      mmInfo.Lines.Add('✓ ' + Format(SChartLoaded, [TPath.GetFileName(lFiles[Length(lFiles) - 1])]));
    end
    else
    begin
      imgAnalysisChart.Picture := nil;
      mmInfo.Lines.Add('⚠ ' + Format(SNoChartArchive, [lClickedTicker]));
    end;
  end;
end;

procedure TfrmMain.btnLiveSignalClick(Sender: TObject);
var
  lTotal: Integer;
begin
  FCancelScan := False;
  lTotal := lvStocks.Items.Count;
  if lTotal = 0 then Exit;

  btnLiveSignal.Enabled := False;
  btnLiveSignal.Caption := '⏳ Scanning...';
  mmInfo.Lines.Add(Format('⚡ Live scan başladı (%d hisse)...', [lTotal]));

  pbProgress.Position := 0;
  pbProgress.Max := lTotal;
  pbProgress.Visible := True;

  TTask.Run(procedure
  var
    lI: Integer;
    lTicker, lCmd, lJsonPath, lContent: string;
    lJson: TJSONObject;
    lSignal: TJSONObject;
    lVerdict: string;
    lExitCode: Integer;
    lCurrentIndex: Integer;
  begin
    for lI := 0 to lTotal - 1 do
    begin
      if FCancelScan then Break;

      lCurrentIndex := lI;

      TThread.Synchronize(nil, procedure
      begin
        if Application.Terminated or (csDestroying in ComponentState) then Exit;
        lTicker := lvStocks.Items[lCurrentIndex ].Caption;
        pbProgress.Position := lCurrentIndex ;
        UpdateStatus(Format('[%d/%d] %s...', [lCurrentIndex  + 1, lTotal, lTicker]));
      end);

      lCmd := Format('"%s" "%s" %s --period %s', [
        FActivePythonExe, FActiveScriptPath, lTicker, LowerCase(FActivePeriod)
      ]);

      lExitCode := RunProcessHidden(lCmd);

      if lExitCode < 0 then
      begin
        TThread.Synchronize(nil, procedure
        begin
          mmInfo.Lines.Add(Format('  ❌ %s — hata (code:%d)', [lTicker, lExitCode]));
        end);
        Continue;
      end;

      // JSON dosyasını oku (single analiz ticker.json üretir)
      lJsonPath := TPath.Combine(ExtractFilePath(FActiveScriptPath), 'json_results\' + lTicker + '.json');

      TThread.Synchronize(nil, procedure
      var
        lSignalVal, lVerdictVal: TJSONValue;
      begin
        if Application.Terminated or (csDestroying in ComponentState) then Exit;
        if not TFile.Exists(lJsonPath) then
        begin
          mmInfo.Lines.Add(Format('  ⚠ %s — JSON bulunamadı', [lTicker]));
          Exit;
        end;

        try
          lContent := TFile.ReadAllText(lJsonPath, TEncoding.UTF8);
          lJson := TJSONObject.ParseJSONValue(lContent) as TJSONObject;
          try
            if lJson = nil then Exit;

            lSignalVal := lJson.GetValue('signal');
            if (lSignalVal <> nil) and (lSignalVal is TJSONObject) then
            begin
              lVerdictVal := (lSignalVal as TJSONObject).GetValue('verdict');
              if lVerdictVal <> nil then
                lVerdict := lVerdictVal.Value
              else
                lVerdict := '?';
            end
            else
            begin
              // signal objesi yoksa doğrudan verdict ara
              lVerdictVal := lJson.GetValue('verdict');
              if lVerdictVal <> nil then
                lVerdict := lVerdictVal.Value
              else
                lVerdict := '?';
            end;

            // lvStocks güncelle
            for var lM := 0 to lvStocks.Items.Count - 1 do
            begin
              if SameText(lvStocks.Items[lM].Caption, lTicker) then
              begin
                while lvStocks.Items[lM].SubItems.Count < 1 do
                  lvStocks.Items[lM].SubItems.Add('');
                lvStocks.Items[lM].SubItems[0] := lVerdict;
                Break;
              end;
            end;

            mmInfo.Lines.Add(Format('  ✓ %s → %s', [lTicker, lVerdict]));
          finally
            lJson.Free;
          end;
        except
          on E: Exception do
            mmInfo.Lines.Add(Format('  ⚠ %s — parse: %s', [lTicker, E.Message]));
        end;
      end);
    end;

    // Bitti
    TThread.Synchronize(nil, procedure
    begin
      lvStocks.Invalidate;
      btnLiveSignal.Enabled := True;
      btnLiveSignal.Caption := '⚡ Live Signal Scan';
      pbProgress.Visible := False;
      UpdateStatus('Ready');

      if FCancelScan then
        mmInfo.Lines.Add('⛔ Scan iptal edildi.')
      else
        mmInfo.Lines.Add(Format('✓ Live scan tamamlandı (%d hisse).', [lTotal]));
    end);
  end);
end;

procedure TfrmMain.btnRemoveFromFavoritesClick(Sender: TObject);
begin
  AddRemoveToFavorites(Remove, lvStocks.Selected.Caption, FLoggedUserID);
end;

procedure TfrmMain.btnAddToFavoritesClick(Sender: TObject);
begin
  AddRemoveToFavorites(Add, lvAllStocks.Selected.Caption, FLoggedUserID);
end;

procedure TfrmMain.btnBISTScanClick(Sender: TObject);
var
  lI: Integer;
  lBatchCSV: string;
begin
  if lvAllStocks.Items.Count = 0 then
  begin
    ShowMessage('BIST listesi boş.');
    Exit;
  end;

  // CSV oluştur
  lBatchCSV := '';
  for lI := 0 to lvAllStocks.Items.Count - 1 do
  begin
    if lBatchCSV <> '' then lBatchCSV := lBatchCSV + ',';
    lBatchCSV := lBatchCSV + lvAllStocks.Items[lI].Caption;
  end;

  FCancelScan := False;
  btnBISTScan.Enabled := False;
  btnBISTScan.Caption := '⏳ BIST Scanning...';
  mmInfo.Lines.Add(Format('🏛️ BIST batch scan — %d hisse', [lvAllStocks.Items.Count]));

  pbProgress.Position := 0;
  pbProgress.Max := 100;
  pbProgress.Visible := True;

  TTask.Run(procedure
  var
    lCmd, lJsonPath: string;
  begin
    lCmd := Format('"%s" "%s" --batch "%s" --period %s', [
      FActivePythonExe, FActiveScriptPath, lBatchCSV, LowerCase(FActivePeriod)
    ]);

    RunProcessHidden(lCmd);

    lJsonPath := TPath.Combine(ExtractFilePath(FActiveScriptPath), 'json_results\batch_result.json');

    TThread.Synchronize(nil, procedure
    begin
      if Application.Terminated or (csDestroying in ComponentState) then Exit;
      PopulateBISTResults(lJsonPath);

      lvAllStocks.Invalidate;
      btnBISTScan.Enabled := True;
      btnBISTScan.Caption := '🏛️ BIST Full Scan';
      pbProgress.Visible := False;

      if FCancelScan then
        mmInfo.Lines.Add('⛔ BIST scan cancelled.')
      else
        mmInfo.Lines.Add('✓ BIST scan complete.');
    end);
  end);
end;

procedure TfrmMain.PopulateBISTResults(const JsonPath: string);
var
  lContent: string;
  lJsonVal: TJSONValue;
  lJson: TJSONObject;
  lResults: TJSONArray;
  lItemVal: TJSONValue;
  lItem: TJSONObject;
  lI, lK: Integer;
  lTicker, lVerdict: string;
  lTickerVal, lVerdictVal: TJSONValue;
  lFound: Boolean;
begin
  if not TFile.Exists(JsonPath) then
  begin
    mmInfo.Lines.Add('⚠ batch_result.json bulunamadı.');
    Exit;
  end;

  try
    lContent := TFile.ReadAllText(JsonPath, TEncoding.UTF8);
    lJsonVal := TJSONObject.ParseJSONValue(lContent);
    if not (lJsonVal is TJSONObject) then
    begin
      lJsonVal.Free;
      mmInfo.Lines.Add('⚠ JSON geçersiz format.');
      Exit;
    end;

    lJson := lJsonVal as TJSONObject;
    try
      // 'results' anahtarı var mı?
      lItemVal := lJson.GetValue('results');
      if not (lItemVal is TJSONArray) then
      begin
        mmInfo.Lines.Add('⚠ JSON''da "results" dizisi bulunamadı.');
        Exit;
      end;
      lResults := lItemVal as TJSONArray;

      lvAllStocks.Items.BeginUpdate;
      try
        for lI := 0 to lResults.Count - 1 do
        begin
          if not (lResults.Items[lI] is TJSONObject) then Continue;
          lItem := lResults.Items[lI] as TJSONObject;

          // Güvenli okuma
          lTickerVal  := lItem.GetValue('ticker');
          lVerdictVal := lItem.GetValue('verdict');

          if (lTickerVal = nil) or (lVerdictVal = nil) then Continue;

          lTicker  := lTickerVal.Value;
          lVerdict := lVerdictVal.Value;

          lFound := False;
          for lK := 0 to lvAllStocks.Items.Count - 1 do
          begin
            if SameText(lvAllStocks.Items[lK].Caption, lTicker) then
            begin
              while lvAllStocks.Items[lK].SubItems.Count < 1 do
                lvAllStocks.Items[lK].SubItems.Add('');
              lvAllStocks.Items[lK].SubItems[0] := lVerdict;
              lFound := True;
              Break;
            end;
          end;

          UpdateVerdictInDB(lTicker, lVerdict);

          if lFound then
            mmInfo.Lines.Add(Format('  %s → %s', [lTicker, lVerdict]));
        end;
      finally
        lvAllStocks.Items.EndUpdate;
      end;
    finally
      lJson.Free;
    end;
  except
    on E: Exception do
      mmInfo.Lines.Add('⚠ BIST parse error: ' + E.Message);
  end;

  try TFile.Delete(JsonPath); except end;
  CheckAlerts;
end;

function TfrmMain.ParseLiveVerdict(const AJsonPath: string): string;
var
  lContent: string;
  lJson, lSignal: TJSONObject;
begin
  Result := '—';
  if not TFile.Exists(AJsonPath) then Exit;

  try
    lContent := TFile.ReadAllText(AJsonPath, TEncoding.UTF8);
    lJson := TJSONObject.ParseJSONValue(lContent) as TJSONObject;
    try
      if lJson = nil then Exit;
      lSignal := lJson.GetValue<TJSONObject>('signal');
      if lSignal <> nil then
        Result := lSignal.GetValue<string>('verdict');  // sadece verdict, skor yok
    finally
      lJson.Free;
    end;
  except
    Result := 'Error';
  end;
end;

function TfrmMain.RunProcessHidden(const ACmd: string): Integer;
var
  lSI: TStartupInfo;
  lPI: TProcessInformation;
begin
  Result := -1;
  ZeroMemory(@lSI, SizeOf(lSI));
  lSI.cb := SizeOf(lSI);
  lSI.dwFlags := STARTF_USESHOWWINDOW;
  lSI.wShowWindow := SW_HIDE;
  ZeroMemory(@lPI, SizeOf(lPI));

  if CreateProcess(nil, PChar(ACmd), nil, nil, False,
     CREATE_NO_WINDOW, nil, PChar(ExtractFilePath(FActiveScriptPath)),
     lSI, lPI) then
  begin
    WaitForSingleObject(lPI.hProcess, INFINITE);
    GetExitCodeProcess(lPI.hProcess, DWORD(Result));
    CloseHandle(lPI.hProcess);
    CloseHandle(lPI.hThread);
  end;
end;

procedure TfrmMain.DeleteAll1Click(Sender: TObject);
var
  lQ: TFDQuery;
begin
  if MessageDlg(SDeleteAllConfirm, mtConfirmation, [mbYes, mbNo], 0) = mrYes then
  begin
    lQ := CreateQuery;
    try
      lQ.SQL.Text := 'DELETE FROM AnalysisLog WHERE UserID = :UID';
      lQ.ParamByName('UID').AsInteger := FLoggedUserID;
      lQ.ExecSQL;
      lvHistory.Items.Clear;
      mmInfo.Lines.Add('✓ ' + SAllHistoryCleared);
    finally
      lQ.Free;
    end;
  end;
end;

procedure TfrmMain.DeleteSelected1Click(Sender: TObject);
var
  lQ: TFDQuery;
begin
  if lvHistory.Selected = nil then Exit;
  if MessageDlg(SDeleteHistoryConfirm, mtConfirmation, [mbYes, mbNo], 0) = mrYes then
  begin
    lQ := CreateQuery;
    try
      lQ.SQL.Text := 'DELETE FROM AnalysisLog WHERE UserID = :UID AND Ticker = :Tick AND AnalysisDate = :ADate';
      lQ.ParamByName('UID').AsInteger   := FLoggedUserID;
      lQ.ParamByName('Tick').AsString   := lvHistory.Selected.SubItems[0];
      lQ.ParamByName('ADate').AsString  := lvHistory.Selected.Caption;
      lQ.ExecSQL;
      lvHistory.Selected.Delete;
      mmInfo.Lines.Add('✓ ' + SRecordDeleted);
    finally
      lQ.Free;
    end;
  end;
end;

procedure TfrmMain.imgAnalysisChartDblClick(Sender: TObject);
var
  lZoomForm: TfrmChartZoom;
begin
  if (imgAnalysisChart.Picture = nil) or (imgAnalysisChart.Picture.Graphic = nil) then Exit;
  lZoomForm := TfrmChartZoom.Create(Self);
  try
    lZoomForm.imgZoom.Picture.Assign(imgAnalysisChart.Picture);
    lZoomForm.Caption     := 'Chart Zoom';
    lZoomForm.Position    := poMainFormCenter;
    lZoomForm.WindowState := wsMaximized;
    lZoomForm.ShowModal;
  finally
    lZoomForm.Free;
  end;
end;

procedure TfrmMain.LoadAllStocksFromDB;
var
  lQuery: TFDQuery;
  lItem: TListItem;
begin
  lQuery := TFDQuery.Create(nil);
  try
    lQuery.Connection := FDConnection1;

    // Tablo var mı kontrol et
    lQuery.SQL.Text := 'SELECT COUNT(*) FROM sqlite_master WHERE type=''table'' AND name=''BISTSymbols''';
    lQuery.Open;
    if lQuery.Fields[0].AsInteger = 0 then
    begin
      mmInfo.Lines.Add('⚠ BISTSymbols tablosu bulunamadı — önce DB script çalıştırın.');
      lQuery.Free;
      Exit;
    end;
    lQuery.Close;

    lQuery.SQL.Text := 'SELECT Ticker, LastVerdict FROM BISTSymbols WHERE IsActive = 1 ORDER BY Ticker';
    lQuery.Open;

    lvAllStocks.Items.BeginUpdate;
    try
      lvAllStocks.Items.Clear;
      FAllStocksList.Clear;

      while not lQuery.Eof do
      begin
        lItem := lvAllStocks.Items.Add;
        lItem.Caption := lQuery.FieldByName('Ticker').AsString;
        lItem.SubItems.Add(lQuery.FieldByName('LastVerdict').AsWideString);

        FAllStocksList.Add(
          TPair<string, string>.Create(
            lQuery.FieldByName('Ticker').AsString,
            lQuery.FieldByName('LastVerdict').AsWideString
          )
        );
        lQuery.Next;
      end;
    finally
      lvAllStocks.Items.EndUpdate;
    end;
  finally
    lQuery.Free;
  end;

  mmInfo.Lines.Add(Format('🏛️ %d BIST hissesi yüklendi.', [lvAllStocks.Items.Count]));
end;

procedure TfrmMain.UpdateVerdictInDB(const ATicker, AVerdict: string);
var
  lQuery: TFDQuery;
begin
  lQuery := TFDQuery.Create(nil);
  try
    lQuery.Connection := FDConnection1;
    lQuery.SQL.Text :=
      'UPDATE BISTSymbols SET LastVerdict = :verdict, ' +
      'LastScanDate = datetime(''now'',''localtime'') WHERE Ticker = :ticker';
    lQuery.ParamByName('verdict').AsWideString := AVerdict;
    lQuery.ParamByName('ticker').AsString := ATicker;
    lQuery.ExecSQL;
  finally
    lQuery.Free;
  end;
end;

procedure TfrmMain.miThemeToggleClick(Sender: TObject);
begin
  if TStyleManager.ActiveStyle.Name = 'Carbon' then
    TStyleManager.SetStyle('Windows')
  else
    TStyleManager.SetStyle('Carbon');
  mmInfo.Lines.Add('🎨 ' + Format(SThemeChanged, [TStyleManager.ActiveStyle.Name]));
end;

procedure TfrmMain.CheckAlerts;
var
  lPath, lContent: string;
  lJson: TJSONObject;
  lChanges: TJSONArray;
  lChange: TJSONObject;
  lI: Integer;
  lMsg: string;
begin
  lPath := TPath.Combine(ExtractFilePath(FActiveScriptPath), 'json_results\alerts.json');
  if not TFile.Exists(lPath) then Exit;

  try
    lContent := TFile.ReadAllText(lPath, TEncoding.UTF8);
    lJson := TJSONObject.ParseJSONValue(lContent) as TJSONObject;
    try
      if lJson = nil then Exit;
      lChanges := lJson.GetValue<TJSONArray>('changes');
      if (lChanges = nil) or (lChanges.Count = 0) then Exit;

      lMsg := Format('🔔 %d hissede sinyal değişti:' + sLineBreak, [lChanges.Count]);
      for lI := 0 to lChanges.Count - 1 do
      begin
        lChange := lChanges.Items[lI] as TJSONObject;
        lMsg := lMsg + Format('  ⚡ %s: %s → %s' + sLineBreak, [
          lChange.GetValue<string>('ticker'),
          lChange.GetValue<string>('old_verdict'),
          lChange.GetValue<string>('new_verdict')
        ]);
      end;

      mmInfo.Lines.Add(lMsg);
      ShowNotification('BIST Sinyal Değişimi',
        Format('%d hissede verdict değişti!', [lChanges.Count]));
    finally
      lJson.Free;
    end;
  except end;

  try TFile.Delete(lPath); except end;
end;

procedure TfrmMain.miExitClick(Sender: TObject);
begin
  Close;
end;

procedure TfrmMain.UpdateStatus(const Msg: string; Progress: Integer);
begin
  lblStatus.Caption := Msg;
  if Progress >= 0 then
  begin
    pbProgress.Visible := True;
    pbProgress.Position := Progress;
  end
  else
  begin
    pbProgress.Visible := False;
    pbProgress.Position := 0;
  end;
end;

procedure TfrmMain.lvStocksKeyDown(Sender: TObject; var Key: Word;
  Shift: TShiftState);
begin
  lvStocksClick(Sender);
end;

procedure TfrmMain.lvStocksDrawItem(Sender: TCustomListView; Item: TListItem;
  Rect: TRect; State: TOwnerDrawState);
begin
  DrawListViewItem(Sender, Item, Rect, State, ConfigStocks);
end;

procedure TfrmMain.lvSummaryDrawItem(Sender: TCustomListView; Item: TListItem;
  Rect: TRect; State: TOwnerDrawState);
begin
  DrawListViewItem(Sender, Item, Rect, State, ConfigSummary);
end;

procedure TfrmMain.lvAllStocksDrawItem(Sender: TCustomListView; Item: TListItem;
  Rect: TRect; State: TOwnerDrawState);
begin
  DrawListViewItem(Sender, Item, Rect, State, ConfigBIST);
end;

procedure TfrmMain.lvFundamentalAndBacktestDrawItem(Sender: TCustomListView;
  Item: TListItem; Rect: TRect; State: TOwnerDrawState);
begin
  DrawListViewItem(Sender, Item, Rect, State, ConfigFundamental);
end;

procedure TfrmMain.lvHistoryDrawItem(Sender: TCustomListView; Item: TListItem;
  Rect: TRect; State: TOwnerDrawState);
begin
  DrawListViewItem(Sender, Item, Rect, State, ConfigHistory);
end;

procedure TfrmMain.lvTechnicalDrawItem(Sender: TCustomListView; Item: TListItem;
  Rect: TRect; State: TOwnerDrawState);
begin
  DrawListViewItem(Sender, Item, Rect, State, ConfigTechnical);
end;

end.
