object frmLogin: TfrmLogin
  Left = 0
  Top = 0
  BorderIcons = [biSystemMenu]
  BorderStyle = bsNone
  Caption = 'Login'
  ClientHeight = 340
  ClientWidth = 400
  Color = 2631720
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWhite
  Font.Height = -12
  Font.Name = 'Segoe UI'
  Font.Style = []
  Position = poScreenCenter
  OnCreate = FormCreate
  OnShow = FormShow
  TextHeight = 15
  object pnlMain: TPanel
    Left = 0
    Top = 0
    Width = 400
    Height = 340
    Align = alClient
    BevelOuter = bvNone
    Color = 2631720
    ParentBackground = False
    TabOrder = 0
    object pnlHeader: TPanel
      Left = 0
      Top = 0
      Width = 400
      Height = 90
      Align = alTop
      BevelOuter = bvNone
      Color = 1776411
      ParentBackground = False
      TabOrder = 0
      object lblTitle: TLabel
        Left = 0
        Top = 20
        Width = 400
        Height = 30
        Alignment = taCenter
        AutoSize = False
        Caption = 'OU Trading Terminal'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWhite
        Font.Height = -22
        Font.Name = 'Segoe UI'
        Font.Style = [fsBold]
        ParentFont = False
      end
      object lblSubtitle: TLabel
        Left = 0
        Top = 55
        Width = 400
        Height = 18
        Alignment = taCenter
        AutoSize = False
        Caption = 'Secure Authentication Gateway'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 10066329
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
      end
    end
    object pnlFields: TPanel
      Left = 0
      Top = 90
      Width = 400
      Height = 250
      Align = alClient
      BevelOuter = bvNone
      Color = 2631720
      ParentBackground = False
      TabOrder = 1
      object lblUsername: TLabel
        Left = 50
        Top = 30
        Width = 53
        Height = 15
        Caption = 'Username'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 10066329
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
      end
      object lblPassword: TLabel
        Left = 50
        Top = 95
        Width = 50
        Height = 15
        Caption = 'Password'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 10066329
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
      end
      object lblError: TLabel
        Left = 50
        Top = 225
        Width = 300
        Height = 15
        AutoSize = False
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clRed
        Font.Height = -11
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
        Visible = False
      end
      object shpUserIcon: TShape
        Left = 50
        Top = 50
        Width = 4
        Height = 25
        Brush.Color = 4227327
        Pen.Style = psClear
      end
      object shpPassIcon: TShape
        Left = 50
        Top = 115
        Width = 4
        Height = 25
        Brush.Color = 4227327
        Pen.Style = psClear
      end
      object edtUsername: TEdit
        Left = 62
        Top = 48
        Width = 288
        Height = 27
        Color = 3355443
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWhite
        Font.Height = -14
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
        TabOrder = 0
      end
      object edtPassword: TEdit
        Left = 62
        Top = 113
        Width = 288
        Height = 27
        Color = 3355443
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWhite
        Font.Height = -14
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
        PasswordChar = '*'
        TabOrder = 1
        OnKeyPress = edtPasswordKeyPress
      end
      object btnLogin: TButton
        Left = 50
        Top = 180
        Width = 145
        Height = 40
        Caption = 'Sign In'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWindowText
        Font.Height = -14
        Font.Name = 'Segoe UI'
        Font.Style = [fsBold]
        ParentFont = False
        TabOrder = 2
        OnClick = btnLoginClick
      end
      object btnCancel: TButton
        Left = 205
        Top = 180
        Width = 145
        Height = 40
        Caption = 'Exit'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWindowText
        Font.Height = -14
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
        TabOrder = 3
        OnClick = btnCancelClick
      end
      object chkRemember: TCheckBox
        Left = 254
        Top = 148
        Width = 96
        Height = 17
        Caption = 'Remember me'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 10066329
        Font.Height = -11
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
        TabOrder = 4
      end
    end
  end
end
