object frmMain: TfrmMain
  Left = 0
  Top = 0
  Caption = 'Advanced Analytics Terminal'
  ClientHeight = 751
  ClientWidth = 1361
  Color = clBtnFace
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWindowText
  Font.Height = -12
  Font.Name = 'Segoe UI'
  Font.Style = []
  Menu = MainMenu1
  Position = poScreenCenter
  WindowState = wsMaximized
  OnCreate = FormCreate
  OnDestroy = FormDestroy
  TextHeight = 15
  object pnlInfo: TPanel
    Left = 0
    Top = 620
    Width = 1361
    Height = 105
    Align = alBottom
    TabOrder = 0
    object mmInfo: TMemo
      Left = 1
      Top = 1
      Width = 1359
      Height = 103
      Align = alClient
      Color = 2631720
      Font.Charset = TURKISH_CHARSET
      Font.Color = clLime
      Font.Height = -13
      Font.Name = 'Consolas'
      Font.Style = []
      ParentFont = False
      ReadOnly = True
      ScrollBars = ssVertical
      TabOrder = 0
    end
  end
  object pnlMain: TPanel
    Left = 0
    Top = 0
    Width = 1361
    Height = 620
    Align = alClient
    TabOrder = 1
    object pnlStock: TPanel
      Left = 1
      Top = 1
      Width = 264
      Height = 618
      Align = alLeft
      TabOrder = 0
      object pcMain: TPageControl
        Left = 1
        Top = 1
        Width = 262
        Height = 616
        ActivePage = tsMainStocks
        Align = alClient
        TabOrder = 0
        object tsMainStocks: TTabSheet
          Caption = 'Favorites'
          object lvStocks: TListView
            Left = 0
            Top = 0
            Width = 254
            Height = 545
            Align = alClient
            Color = 2631720
            Columns = <
              item
                Caption = 'Portfolio Assets'
                Width = 110
              end
              item
                Caption = 'Signals'
                Width = 120
              end>
            Font.Charset = TURKISH_CHARSET
            Font.Color = clLime
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = []
            OwnerDraw = True
            RowSelect = True
            ParentFont = False
            TabOrder = 0
            ViewStyle = vsReport
            OnClick = lvStocksClick
            OnDblClick = lvStocksDblClick
            OnDrawItem = lvStocksDrawItem
            OnKeyDown = lvStocksKeyDown
          end
          object Panel6: TPanel
            Left = 0
            Top = 545
            Width = 254
            Height = 41
            Align = alBottom
            Color = 2631720
            ParentBackground = False
            TabOrder = 1
            object btnLiveSignal: TButton
              Left = 8
              Top = 6
              Width = 201
              Height = 28
              Caption = #9889' Live Signal Scan'
              Font.Charset = DEFAULT_CHARSET
              Font.Color = clWindowText
              Font.Height = -13
              Font.Name = 'Segoe UI'
              Font.Style = [fsBold]
              ParentFont = False
              TabOrder = 0
              OnClick = btnLiveSignalClick
            end
            object btnRemoveFromFavorites: TButton
              Left = 215
              Top = 6
              Width = 31
              Height = 28
              Caption = #9940
              Font.Charset = DEFAULT_CHARSET
              Font.Color = clWindowText
              Font.Height = -17
              Font.Name = 'Segoe UI'
              Font.Style = []
              ParentFont = False
              TabOrder = 1
              OnClick = btnRemoveFromFavoritesClick
            end
          end
        end
        object tsAllStocks: TTabSheet
          Caption = 'All Stocks'
          ImageIndex = 1
          object Panel1: TPanel
            Left = 0
            Top = 545
            Width = 254
            Height = 41
            Align = alBottom
            Color = 2631720
            ParentBackground = False
            TabOrder = 0
            object btnBISTScan: TButton
              Left = 8
              Top = 6
              Width = 205
              Height = 28
              Caption = #55356#57307#65039' BIST Full Scan'
              Font.Charset = DEFAULT_CHARSET
              Font.Color = clWindowText
              Font.Height = -13
              Font.Name = 'Segoe UI'
              Font.Style = [fsBold]
              ParentFont = False
              TabOrder = 0
              OnClick = btnBISTScanClick
            end
            object btnAddToFavorites: TButton
              Left = 218
              Top = 6
              Width = 31
              Height = 28
              Caption = #11088
              Font.Charset = DEFAULT_CHARSET
              Font.Color = clWindowText
              Font.Height = -23
              Font.Name = 'Segoe UI'
              Font.Style = []
              ParentFont = False
              TabOrder = 1
              OnClick = btnAddToFavoritesClick
            end
          end
          object lvAllStocks: TListView
            Left = 0
            Top = 0
            Width = 254
            Height = 545
            Align = alClient
            Color = 2631720
            Columns = <
              item
                Caption = 'Portfolio Assets'
                Width = 110
              end
              item
                Caption = 'Signals'
                Width = 120
              end>
            Font.Charset = TURKISH_CHARSET
            Font.Color = clLime
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = []
            OwnerDraw = True
            RowSelect = True
            ParentFont = False
            TabOrder = 1
            ViewStyle = vsReport
            OnDrawItem = lvAllStocksDrawItem
          end
        end
      end
    end
    object pnlClient: TPanel
      Left = 265
      Top = 1
      Width = 1095
      Height = 618
      Align = alClient
      TabOrder = 1
      object Splitter1: TSplitter
        Left = 1
        Top = 249
        Width = 1093
        Height = 5
        Cursor = crSizeNS
        Align = alTop
        ExplicitWidth = 885
      end
      object pnlData: TPanel
        Left = 1
        Top = 1
        Width = 1093
        Height = 248
        Align = alTop
        TabOrder = 0
        object pcMainTabs: TPageControl
          Left = 1
          Top = 1
          Width = 1091
          Height = 246
          ActivePage = tsSummary
          Align = alClient
          Font.Charset = TURKISH_CHARSET
          Font.Color = clWindowText
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = []
          ParentFont = False
          TabOrder = 0
          object tsHistory: TTabSheet
            Caption = 'Analysis History'
            object lvHistory: TListView
              Left = 0
              Top = 0
              Width = 1083
              Height = 216
              Align = alClient
              Color = 2631720
              Columns = <
                item
                  Caption = 'Date'
                  Width = 130
                end
                item
                  Caption = 'Ticker'
                  Width = 90
                end
                item
                  Caption = 'Price'
                  Width = 80
                end
                item
                  Caption = 'RSI'
                  Width = 70
                end
                item
                  Caption = 'Score'
                  Width = 70
                end
                item
                  Caption = 'Verdict'
                  Width = 110
                end
                item
                  Caption = 'P/E'
                  Width = 70
                end
                item
                  Caption = 'EV/EBITDA'
                  Width = 90
                end
                item
                  Caption = 'Target'
                end
                item
                  Caption = 'Target %'
                  Width = 70
                end
                item
                  Caption = 'Valuation'
                  Width = 110
                end
                item
                  Caption = 'Analyst%'
                  Width = 110
                end>
              Font.Charset = TURKISH_CHARSET
              Font.Color = clLime
              Font.Height = -12
              Font.Name = 'Segoe UI'
              Font.Style = []
              OwnerDraw = True
              RowSelect = True
              ParentFont = False
              PopupMenu = pmHistory
              TabOrder = 0
              ViewStyle = vsReport
              OnDrawItem = lvHistoryDrawItem
            end
          end
          object tsSummary: TTabSheet
            Caption = 'Summary'
            ImageIndex = 1
            object lvSummary: TListView
              Left = 0
              Top = 0
              Width = 1083
              Height = 216
              Align = alClient
              Color = 2631720
              Columns = <
                item
                  Caption = 'Date'
                  Width = 120
                end
                item
                  Caption = 'Ticker'
                  Width = 70
                end
                item
                  Caption = 'Price'
                  Width = 70
                end
                item
                  Caption = 'RSI'
                end
                item
                  Caption = 'Score'
                  Width = 60
                end
                item
                  Caption = 'Verdict'
                  Width = 110
                end
                item
                  Caption = 'P/E'
                  Width = 60
                end
                item
                  Caption = 'EV/EBITDA'
                  Width = 80
                end
                item
                  Caption = 'Target'
                  Width = 70
                end
                item
                  Caption = 'Regime'
                  Width = 70
                end
                item
                  Caption = 'Conf%'
                  Width = 55
                end>
              Font.Charset = TURKISH_CHARSET
              Font.Color = clLime
              Font.Height = -12
              Font.Name = 'Segoe UI'
              Font.Style = []
              OwnerDraw = True
              RowSelect = True
              ParentFont = False
              TabOrder = 0
              ViewStyle = vsReport
              OnDrawItem = lvSummaryDrawItem
            end
          end
          object tsTechnical: TTabSheet
            Caption = 'Technical'
            ImageIndex = 2
            object lvTechnical: TListView
              Left = 0
              Top = 0
              Width = 1083
              Height = 216
              Align = alClient
              Color = 2631720
              Columns = <
                item
                  Caption = 'Pts'
                  Width = 60
                end
                item
                  Caption = 'Indicator'
                  Width = 130
                end
                item
                  Caption = 'Description'
                  Width = 400
                end>
              Font.Charset = TURKISH_CHARSET
              Font.Color = clLime
              Font.Height = -12
              Font.Name = 'Segoe UI'
              Font.Style = []
              OwnerDraw = True
              RowSelect = True
              ParentFont = False
              TabOrder = 0
              ViewStyle = vsReport
              OnDrawItem = lvTechnicalDrawItem
            end
          end
          object tsFundamental: TTabSheet
            Caption = 'Fundamental'
            ImageIndex = 3
            object lvFundamentalAndBacktest: TListView
              Left = 0
              Top = 0
              Width = 1083
              Height = 216
              Align = alClient
              Color = 2631720
              Columns = <
                item
                  Caption = 'Metric'
                  Width = 180
                end
                item
                  Caption = 'Value'
                  Width = 150
                end
                item
                  Caption = 'Category'
                  Width = 150
                end>
              Font.Charset = TURKISH_CHARSET
              Font.Color = clLime
              Font.Height = -12
              Font.Name = 'Segoe UI'
              Font.Style = []
              OwnerDraw = True
              RowSelect = True
              ParentFont = False
              TabOrder = 0
              ViewStyle = vsReport
              OnDrawItem = lvFundamentalAndBacktestDrawItem
            end
          end
        end
      end
      object pnlGraphic: TPanel
        Left = 1
        Top = 254
        Width = 1093
        Height = 363
        Align = alClient
        Color = 2631720
        ParentBackground = False
        TabOrder = 1
        object imgAnalysisChart: TImage
          Left = 1
          Top = 1
          Width = 1091
          Height = 361
          Align = alClient
          Center = True
          Proportional = True
          Stretch = True
          OnDblClick = imgAnalysisChartDblClick
          ExplicitWidth = 883
          ExplicitHeight = 356
        end
      end
    end
  end
  object pnlStatus: TPanel
    Left = 0
    Top = 725
    Width = 1361
    Height = 26
    Align = alBottom
    BevelOuter = bvNone
    Color = 2631720
    ParentBackground = False
    TabOrder = 2
    DesignSize = (
      1361
      26)
    object lblStatus: TLabel
      Left = 8
      Top = 5
      Width = 32
      Height = 15
      Caption = 'Ready'
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clLime
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = []
      ParentFont = False
    end
    object pbProgress: TProgressBar
      Left = 1034
      Top = 4
      Width = 320
      Height = 18
      Anchors = [akTop, akRight]
      Smooth = True
      Step = 1
      TabOrder = 0
      Visible = False
    end
  end
  object PythonEngine1: TPythonEngine
    Left = 736
    Top = 96
  end
  object PythonGUIInputOutput1: TPythonGUIInputOutput
    UnicodeIO = True
    RawOutput = False
    Left = 736
    Top = 168
  end
  object FDConnection1: TFDConnection
    Params.Strings = (
      'DriverID=SQLite'
      'LockingMode=Normal'
      'JournalMode=WAL')
    LoginPrompt = False
    Left = 672
    Top = 96
  end
  object FDQuery1: TFDQuery
    Connection = FDConnection1
    Left = 672
    Top = 168
  end
  object FDPhysSQLiteDriverLink1: TFDPhysSQLiteDriverLink
    Left = 672
    Top = 240
  end
  object MainMenu1: TMainMenu
    Left = 608
    Top = 96
    object mndTerminal: TMenuItem
      Caption = 'Terminal'
      object miThemeToggle: TMenuItem
        Caption = 'Toggle Theme'
        ShortCut = 16468
        OnClick = miThemeToggleClick
      end
      object N2: TMenuItem
        Caption = '-'
      end
      object miSettings: TMenuItem
        Caption = 'Settings'
        OnClick = miSettingsClick
      end
      object N4: TMenuItem
        Caption = '-'
      end
      object miExit: TMenuItem
        Caption = 'Exit'
        ShortCut = 16465
        OnClick = miExitClick
      end
      object N3: TMenuItem
        Caption = '-'
      end
    end
    object mndActions: TMenuItem
      Caption = 'Actions'
      object miScanAll: TMenuItem
        Caption = 'Scan All Main Stocks'
        OnClick = miScanAllClick
      end
      object miCancelScan: TMenuItem
        Caption = 'Cancel Scan'
        OnClick = miCancelScanClick
      end
    end
    object mndStocks: TMenuItem
      Caption = 'Stocks'
      object miAddStock: TMenuItem
        Caption = 'Add Stock'
        OnClick = miAddStockClick
      end
      object miDeleteStock: TMenuItem
        Caption = 'Delete Stock'
        OnClick = miDeleteStockClick
      end
    end
    object mndExport: TMenuItem
      Caption = 'Export'
      object miExportCSV: TMenuItem
        Caption = 'Export Favorites (CSV)'
        OnClick = miExportCSVClick
      end
      object miExportAll: TMenuItem
        Caption = 'Export All Stocks (CSV)'
        ShortCut = 16453
        OnClick = miExportAllClick
      end
    end
    object N1: TMenuItem
      Caption = '?'
      object miAbout: TMenuItem
        Caption = 'About'
        OnClick = miAboutClick
      end
    end
  end
  object pmHistory: TPopupMenu
    Left = 615
    Top = 173
    object DeleteSelected1: TMenuItem
      Caption = 'Delete Selected'
      OnClick = DeleteSelected1Click
    end
    object DeleteAll1: TMenuItem
      Caption = 'Delete All'
      OnClick = DeleteAll1Click
    end
  end
end
