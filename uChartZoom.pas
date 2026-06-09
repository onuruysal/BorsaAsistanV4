unit uChartZoom;

interface

uses
  Winapi.Windows, Winapi.Messages, System.SysUtils, System.Variants, System.Classes,
  Vcl.Graphics, Vcl.Controls, Vcl.Forms, Vcl.Dialogs, Vcl.ExtCtrls, Vcl.StdCtrls;

type
  TfrmChartZoom = class(TForm)
    ScrollBox1: TScrollBox;
    Panel1: TPanel;
    cbxFit: TCheckBox;
    imgZoom: TImage;
    procedure FormMouseWheel(Sender: TObject; Shift: TShiftState; WheelDelta: Integer;
      MousePos: TPoint; var Handled: Boolean);
    procedure FormCreate(Sender: TObject);
    procedure cbxFitClick(Sender: TObject);
    procedure imgZoomMouseDown(Sender: TObject; Button: TMouseButton;
      Shift: TShiftState; X, Y: Integer);
    procedure imgZoomMouseMove(Sender: TObject; Shift: TShiftState; X,
      Y: Integer);
    procedure imgZoomMouseUp(Sender: TObject; Button: TMouseButton;
      Shift: TShiftState; X, Y: Integer);
  private
    FDown: Boolean;
    FMousePos: TPoint;
  public
    { Public declarations }
  end;

var
  frmChartZoom: TfrmChartZoom;

implementation

{$R *.dfm}

procedure TfrmChartZoom.cbxFitClick(Sender: TObject);
begin
  if cbxFit.Checked then
  begin
    imgZoom.AutoSize := False;
    imgZoom.Stretch := True;
    imgZoom.Proportional := True;
    imgZoom.Align := alClient;
  end
  else
  begin
    imgZoom.Align := alNone;
    imgZoom.Stretch := False;
    imgZoom.AutoSize := True;
  end;
end;

procedure TfrmChartZoom.FormCreate(Sender: TObject);
begin
  cbxFit.Checked := False;
  cbxFitClick(nil);
end;

procedure TfrmChartZoom.FormMouseWheel(Sender: TObject; Shift: TShiftState;
  WheelDelta: Integer; MousePos: TPoint; var Handled: Boolean);
var
  Factor: Double;
  NewW, NewH: Integer;
begin
  if cbxFit.Checked then Exit;

  if WheelDelta > 0 then
    Factor := 1.1
  else
    Factor := 0.9;

  NewW := Round(imgZoom.Width * Factor);
  NewH := Round(imgZoom.Height * Factor);

  if (NewW < 100) or (NewH < 100) then Exit;

  imgZoom.AutoSize := False;
  imgZoom.Stretch := True;
  imgZoom.Proportional := True;
  imgZoom.Width := NewW;
  imgZoom.Height := NewH;

  Handled := True;
end;

procedure TfrmChartZoom.imgZoomMouseDown(Sender: TObject; Button: TMouseButton;
  Shift: TShiftState; X, Y: Integer);
begin
  if Button = mbLeft then
  begin
    FDown := True;
    FMousePos := Mouse.CursorPos;
  end;
end;

procedure TfrmChartZoom.imgZoomMouseMove(Sender: TObject; Shift: TShiftState; X,
  Y: Integer);
begin
  if FDown then
  begin
    ScrollBox1.HorzScrollBar.Position := ScrollBox1.HorzScrollBar.Position + (FMousePos.X - Mouse.CursorPos.X);
    ScrollBox1.VertScrollBar.Position := ScrollBox1.VertScrollBar.Position + (FMousePos.Y - Mouse.CursorPos.Y);
    FMousePos := Mouse.CursorPos;
  end;
end;

procedure TfrmChartZoom.imgZoomMouseUp(Sender: TObject; Button: TMouseButton;
  Shift: TShiftState; X, Y: Integer);
begin
  FDown := False;
end;

end.
