unit uDrawHelper;

interface

uses
  Vcl.ComCtrls, Vcl.Graphics, Winapi.Windows, System.SysUtils;

type
  TDrawConfig = record
    VerdictSubItemIndex: Integer;  // Hangi SubItem'dan verdict okunacak (-1 = yok)
    ScoreFromCaption: Boolean;     // Caption puan mı?
    FixedColor: TColor;            // crFixed modda kullanılır
    DimLastColumn: Boolean;        // Son sütunu soluk göster
    CategoryColorIndex: Integer;
  end;

procedure DrawListViewItem(
  Sender: TCustomListView;
  Item: TListItem;
  Rect: TRect;
  State: TOwnerDrawState;
  const Config: TDrawConfig
);

function ConfigStocks: TDrawConfig;
function ConfigSummary: TDrawConfig;
function ConfigHistory: TDrawConfig;
function ConfigTechnical: TDrawConfig;
function ConfigBIST: TDrawConfig;
function ConfigFundamental: TDrawConfig;

implementation

const
  CLR_SELECTED_BG = $0036241E;
  CLR_STRONG_BUY  = $0076E600;
  CLR_BUY         = $00AEF069;
  CLR_STRONG_SELL = $00573DFF;
  CLR_SELL        = $006179FF;
  CLR_NEUTRAL     = $0000D7FF;
  CLR_STOCK_NORM  = $00D1B240;
  CLR_DIM         = $00A0A0A0;

function GetVerdictColor(const Verdict: string): TColor;
var
  lV: string;
begin
  lV := AnsiUpperCase(Verdict);
  if Pos('GÜÇLÜ ALIM', lV) > 0 then Result := CLR_STRONG_BUY
  else if Pos('ALIM', lV) > 0 then Result := CLR_BUY
  else if Pos('GÜÇLÜ SATIM', lV) > 0 then Result := CLR_STRONG_SELL
  else if Pos('SATIM', lV) > 0 then Result := CLR_SELL
  else if Pos('BEKLE', lV) > 0 then Result := CLR_NEUTRAL
  else Result := clWhite;
end;

function GetScoreColor(const Caption: string): TColor;
var
  lVal: Integer;
begin
  if TryStrToInt(Trim(Caption), lVal) then
  begin
    if lVal > 0 then Result := CLR_STRONG_BUY
    else if lVal < 0 then Result := CLR_STRONG_SELL
    else Result := CLR_NEUTRAL;
  end
  else
    Result := clWhite;
end;

function ConfigStocks: TDrawConfig;
begin
  Result.VerdictSubItemIndex := 0;   // SubItems[0] = Live Signal Verdict
  Result.ScoreFromCaption := False;
  Result.FixedColor := CLR_STOCK_NORM;
  Result.DimLastColumn := False;
end;

function ConfigSummary: TDrawConfig;
begin
  Result.VerdictSubItemIndex := 4;   // SubItems[4] = Verdict
  Result.ScoreFromCaption := False;
  Result.FixedColor := clWhite;
  Result.DimLastColumn := False;
end;

function ConfigHistory: TDrawConfig;
begin
  Result.VerdictSubItemIndex := 4;   // SubItems[4] = Verdict
  Result.ScoreFromCaption := False;
  Result.FixedColor := clWhite;
  Result.DimLastColumn := False;
end;

function ConfigTechnical: TDrawConfig;
begin
  Result.VerdictSubItemIndex := -1;
  Result.ScoreFromCaption := True;
  Result.FixedColor := clWhite;
  Result.DimLastColumn := True;
end;

function ConfigBIST: TDrawConfig;
begin
  Result.VerdictSubItemIndex := 0;   // SubItems[0] = Verdict
  Result.ScoreFromCaption := False;
  Result.FixedColor := clWhite;
  Result.DimLastColumn := False;
end;

function ConfigFundamental: TDrawConfig;
begin
  Result.VerdictSubItemIndex := -1;  // Verdict kolonu yok
  Result.ScoreFromCaption := False;
  Result.FixedColor := clWhite;
  Result.DimLastColumn := False;
  Result.CategoryColorIndex := 2;    // SubItems[2] = Category
end;

procedure DrawListViewItem(Sender: TCustomListView; Item: TListItem;
  Rect: TRect; State: TOwnerDrawState; const Config: TDrawConfig);
var
  lLV: TListView;
  lR: TRect;
  lI: Integer;
  lText, lCategory: string;
  lRowColor, lDimColor, lVerdictColor: TColor;
begin
  lLV := Sender as TListView;

  // Arka plan
  if odSelected in State then
    lLV.Canvas.Brush.Color := $00443322
  else
    lLV.Canvas.Brush.Color := $00282818;
  lLV.Canvas.FillRect(Rect);

  // Varsayılan renkler
  lRowColor    := $00CCCCCC;  // Açık gri
  lDimColor    := $00777777;  // Koyu gri
  lVerdictColor := $00CCCCCC;

  // Verdict'e göre satır rengi belirle
  if (Config.VerdictSubItemIndex >= 0) and
     (Item.SubItems.Count > Config.VerdictSubItemIndex) then
  begin
    lText := Item.SubItems[Config.VerdictSubItemIndex];
    if Pos('SATIM', AnsiUpperCase(lText)) > 0 then
    begin
      lVerdictColor := $003D3DFF;  // Kırmızı
      lRowColor     := $006666CC;  // Açık kırmızı-gri
    end
    else if Pos('ALIM', AnsiUpperCase(lText)) > 0 then
    begin
      lVerdictColor := $0000FF00;  // Yeşil
      lRowColor     := $0066CC66;  // Açık yeşil-gri
    end
    else if Pos('BEKLE', AnsiUpperCase(lText)) > 0 then
    begin
      lVerdictColor := $0000FFFF;  // Sarı
      lRowColor     := $0066CCCC;  // Açık sarı-gri
    end;
  end;

  // Score'dan renk (Technical için)
  if Config.ScoreFromCaption then
  begin
    lText := Trim(Item.Caption);
    if (Length(lText) > 0) then
    begin
      if (lText[1] = '-') then
      begin
        lRowColor     := $003D3DFF;
        lVerdictColor := $003D3DFF;
      end
      else if CharInSet(lText[1], ['1'..'9', '+']) then
      begin
        lRowColor     := $0000FF00;
        lVerdictColor := $0000FF00;
      end
      else
      begin
        lRowColor     := $00AAAAAA;
        lVerdictColor := $00AAAAAA;
      end;
    end;
  end;

  // Category renklendirme (Fundamental için)
  if (Config.CategoryColorIndex > 0) and
     (Item.SubItems.Count >= Config.CategoryColorIndex) then
  begin
    lCategory := Item.SubItems[Config.CategoryColorIndex - 1];
    if SameText(lCategory, 'Signal') then
      lRowColor := $0000FFFF
    else if SameText(lCategory, 'Fundamental') then
      lRowColor := $0000FF88
    else if SameText(lCategory, 'Regime') then
      lRowColor := $00F7C34F
    else if SameText(lCategory, 'Extended') then
      lRowColor := $00D893CE
    else if SameText(lCategory, 'Backtest') then
      lRowColor := $004FC3F7;
    lVerdictColor := lRowColor;
  end;

  // Caption çiz
  lR := Rect;
  lR.Right := lR.Left + lLV.Columns[0].Width;
  lLV.Canvas.Font.Color := lRowColor;
  lLV.Canvas.TextRect(lR, lR.Left + 4, lR.Top + 2, Item.Caption);

  // SubItems çiz
  for lI := 0 to Item.SubItems.Count - 1 do
  begin
    if lI + 1 >= lLV.Columns.Count then Break;
    lR.Left := lR.Right;
    lR.Right := lR.Left + lLV.Columns[lI + 1].Width;

    // Verdict kolonu parlak renk
    if lI = Config.VerdictSubItemIndex then
      lLV.Canvas.Font.Color := lVerdictColor
    // Category kolonu dim
    else if (Config.CategoryColorIndex > 0) and (lI = Config.CategoryColorIndex - 1) then
      lLV.Canvas.Font.Color := $00555555
    else
      lLV.Canvas.Font.Color := lRowColor;

    lLV.Canvas.TextRect(lR, lR.Left + 4, lR.Top + 2, Item.SubItems[lI]);
  end;
end;

end.
