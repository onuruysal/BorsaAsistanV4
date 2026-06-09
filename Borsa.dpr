program Borsa;

uses
  Vcl.Forms,
  uMain in 'Units\uMain.pas' {frmMain},
  Vcl.Themes,
  Vcl.Styles,
  uChartZoom in 'Units\uChartZoom.pas' {frmChartZoom},
  uSettings in 'Units\uSettings.pas' {frmSettings},
  uLogger in 'Units\uLogger.pas',
  uProcessRunner in 'Units\uProcessRunner.pas',
  uConfig in 'Units\uConfig.pas',
  uCrypto in 'Units\uCrypto.pas',
  uExport in 'Units\uExport.pas',
  uNotification in 'Units\uNotification.pas',
  uVersion in 'Units\uVersion.pas',
  uLang in 'Units\uLang.pas',
  uDrawHelper in 'Units\uDrawHelper.pas',
  uLogin in 'Units\uLogin.pas' {Form1},
  uCredentialStore in 'Units\uCredentialStore.pas',
  uBackup in 'Units\uBackup.pas';

{$R *.res}

begin
  Application.Initialize;
  Application.MainFormOnTaskbar := True;
  Application.CreateForm(TfrmMain, frmMain);
  Application.Run;
end.
