object frmSettings: TfrmSettings
  Left = 0
  Top = 0
  BorderIcons = [biSystemMenu]
  BorderStyle = bsSingle
  Caption = 'Terminal Management & Configuration Console'
  ClientHeight = 440
  ClientWidth = 620
  Color = 2631720
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWhite
  Font.Height = -12
  Font.Name = 'Segoe UI'
  Font.Style = []
  Position = poMainFormCenter
  OnShow = FormShow
  TextHeight = 15
  object pcSettingsTabs: TPageControl
    Left = 0
    Top = 0
    Width = 620
    Height = 440
    ActivePage = tsSQL
    Align = alClient
    TabOrder = 0
    ExplicitWidth = 618
    ExplicitHeight = 432
    object tsSystemConfig: TTabSheet
      Caption = 'System Configurations'
      object lblPythonExe: TLabel
        Left = 24
        Top = 24
        Width = 109
        Height = 15
        Caption = 'Python Runtime Exe:'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 10066329
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
      end
      object lblScriptPath: TLabel
        Left = 24
        Top = 68
        Width = 101
        Height = 15
        Caption = 'Python Script Path:'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 10066329
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
      end
      object lblOutputDir: TLabel
        Left = 24
        Top = 112
        Width = 102
        Height = 15
        Caption = 'Archive Output Dir:'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 10066329
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
      end
      object lblPeriod: TLabel
        Left = 24
        Top = 156
        Width = 83
        Height = 15
        Caption = 'Analysis Period:'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 10066329
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
      end
      object lblTheme: TLabel
        Left = 24
        Top = 200
        Width = 89
        Height = 15
        Caption = 'Workspace Style:'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 10066329
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
      end
      object lblSaveStatus: TLabel
        Left = 380
        Top = 272
        Width = 3
        Height = 15
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clLime
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
      end
      object edtPythonExe: TEdit
        Left = 160
        Top = 21
        Width = 380
        Height = 23
        Color = 3355443
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWhite
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
        TabOrder = 0
      end
      object btnBrowsePython: TButton
        Left = 548
        Top = 20
        Width = 35
        Height = 25
        Caption = '...'
        TabOrder = 1
        OnClick = btnBrowsePythonClick
      end
      object edtScriptPath: TEdit
        Left = 160
        Top = 65
        Width = 380
        Height = 23
        Color = 3355443
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWhite
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
        TabOrder = 2
      end
      object btnBrowseScript: TButton
        Left = 548
        Top = 64
        Width = 35
        Height = 25
        Caption = '...'
        TabOrder = 3
        OnClick = btnBrowseScriptClick
      end
      object edtOutputDir: TEdit
        Left = 160
        Top = 109
        Width = 380
        Height = 23
        Color = 3355443
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWhite
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
        TabOrder = 4
      end
      object btnBrowseOutput: TButton
        Left = 548
        Top = 108
        Width = 35
        Height = 25
        Caption = '...'
        TabOrder = 5
        OnClick = btnBrowseOutputClick
      end
      object cbPeriod: TComboBox
        Left = 160
        Top = 153
        Width = 150
        Height = 23
        Style = csDropDownList
        Color = 3355443
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWhite
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
        TabOrder = 6
        Items.Strings = (
          '3mo'
          '6mo'
          '1y'
          '2y'
          '5y')
      end
      object cbTheme: TComboBox
        Left = 160
        Top = 197
        Width = 150
        Height = 23
        Style = csDropDownList
        Color = 3355443
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWhite
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
        TabOrder = 7
      end
      object btnSaveSettings: TButton
        Left = 160
        Top = 260
        Width = 200
        Height = 40
        Caption = 'Save Configuration'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWhite
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = [fsBold]
        ParentFont = False
        TabOrder = 8
        OnClick = btnSaveSettingsClick
      end
    end
    object tsUserManagement: TTabSheet
      Caption = 'User Control Center'
      ImageIndex = 1
      object lblUserPrompt: TLabel
        Left = 240
        Top = 20
        Width = 56
        Height = 15
        Caption = 'Username:'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 10066329
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
      end
      object lblPassPrompt: TLabel
        Left = 240
        Top = 68
        Width = 53
        Height = 15
        Caption = 'Password:'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 10066329
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
      end
      object lvUsers: TListView
        Left = 10
        Top = 15
        Width = 210
        Height = 370
        Color = 3355443
        Columns = <
          item
            Caption = 'Active Accounts'
            Width = 180
          end>
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWhite
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        RowSelect = True
        ParentFont = False
        TabOrder = 0
        ViewStyle = vsReport
        OnClick = lvUsersClick
      end
      object edtUsername: TEdit
        Left = 310
        Top = 17
        Width = 200
        Height = 23
        Color = 3355443
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWhite
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
        TabOrder = 1
      end
      object edtPassword: TEdit
        Left = 310
        Top = 65
        Width = 200
        Height = 23
        Color = 3355443
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWhite
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
        PasswordChar = '*'
        TabOrder = 2
      end
      object btnAddUser: TButton
        Left = 240
        Top = 115
        Width = 130
        Height = 32
        Caption = 'Create Account'
        TabOrder = 3
        OnClick = btnAddUserClick
      end
      object btnUpdatePass: TButton
        Left = 380
        Top = 115
        Width = 130
        Height = 32
        Caption = 'Update Password'
        TabOrder = 4
        OnClick = btnUpdatePassClick
      end
      object btnDeleteUser: TButton
        Left = 240
        Top = 160
        Width = 270
        Height = 32
        Caption = 'Delete Account'
        TabOrder = 5
        OnClick = btnDeleteUserClick
      end
    end
    object tsSQL: TTabSheet
      Caption = 'SQL'
      ImageIndex = 2
      object Panel1: TPanel
        Left = 0
        Top = 0
        Width = 612
        Height = 185
        Align = alTop
        TabOrder = 0
        ExplicitWidth = 610
        object Panel2: TPanel
          Left = 520
          Top = 1
          Width = 91
          Height = 183
          Align = alRight
          TabOrder = 0
          ExplicitLeft = 518
          object btnRun: TButton
            Left = 1
            Top = 157
            Width = 89
            Height = 25
            Align = alBottom
            Caption = 'Run'
            TabOrder = 0
            OnClick = btnRunClick
          end
          object btnClear: TButton
            Left = 1
            Top = 1
            Width = 89
            Height = 25
            Align = alTop
            Caption = 'Clear'
            TabOrder = 1
            OnClick = btnClearClick
          end
        end
        object memSQL: TMemo
          Left = 1
          Top = 1
          Width = 519
          Height = 183
          Align = alClient
          Lines.Strings = (
            'Users,UserStocks,AnalysisLog,BISTSymbols,UserSettings')
          TabOrder = 1
          ExplicitWidth = 517
        end
      end
    end
  end
end
