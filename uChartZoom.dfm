object frmChartZoom: TfrmChartZoom
  Left = 0
  Top = 0
  Caption = 'Zoom View'
  ClientHeight = 500
  ClientWidth = 700
  Color = clBtnFace
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWindowText
  Font.Height = -12
  Font.Name = 'Segoe UI'
  Font.Style = []
  OnMouseWheel = FormMouseWheel
  TextHeight = 15
  object ScrollBox1: TScrollBox
    Left = 0
    Top = 25
    Width = 700
    Height = 475
    HorzScrollBar.Tracking = True
    VertScrollBar.Tracking = True
    Align = alClient
    TabOrder = 0
    object imgZoom: TImage
      Left = 0
      Top = 0
      Width = 700
      Height = 500
      AutoSize = True
      OnMouseDown = imgZoomMouseDown
      OnMouseMove = imgZoomMouseMove
      OnMouseUp = imgZoomMouseUp
    end
  end
  object Panel1: TPanel
    Left = 0
    Top = 0
    Width = 700
    Height = 25
    Align = alTop
    TabOrder = 1
    object cbxFit: TCheckBox
      Left = 602
      Top = 1
      Width = 97
      Height = 23
      Align = alRight
      Caption = 'Fit Image'
      TabOrder = 0
      OnClick = cbxFitClick
    end
  end
end
