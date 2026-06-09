unit uExport;

interface

uses
  System.SysUtils, System.Classes, System.IOUtils, Vcl.ComCtrls;

function ExportListViewToCSV(const ListView: TListView; const FilePath: string): Boolean;

implementation

uses uLogger;

function ExportListViewToCSV(const ListView: TListView; const FilePath: string): Boolean;
var
  lSL: TStringList;
  lLine: string;
  lI, lJ: Integer;
  lItem: TListItem;
begin
  Result := False;
  if (ListView = nil) or (ListView.Items.Count = 0) then Exit;

  lSL := TStringList.Create;
  try
    // Header
    lLine := '';
    for lI := 0 to ListView.Columns.Count - 1 do
    begin
      if lI > 0 then lLine := lLine + ';';
      lLine := lLine + '"' + ListView.Columns[lI].Caption + '"';
    end;
    lSL.Add(lLine);

    // Rows
    for lI := 0 to ListView.Items.Count - 1 do
    begin
      lItem := ListView.Items[lI];
      lLine := '"' + lItem.Caption + '"';
      for lJ := 0 to lItem.SubItems.Count - 1 do
        lLine := lLine + ';"' + lItem.SubItems[lJ] + '"';
      lSL.Add(lLine);
    end;

    lSL.SaveToFile(FilePath, TEncoding.UTF8);
    Result := True;
    AppLog.Log(llInfo, 'CSV exported: %s (%d rows)', [FilePath, ListView.Items.Count]);
  finally
    lSL.Free;
  end;
end;

end.
