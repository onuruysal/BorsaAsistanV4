unit uLang;

interface

resourcestring
  // Login
  SLoginTitle = 'Login';
  SLoginUsername = 'Username:';
  SLoginPassword = 'Password:';
  SLoginFailed = 'Invalid credentials.';

  // Main
  SAppTitle = 'Advanced Analytics Terminal';
  SAnalyzing = 'Analyzing: %s';
  SAnalysisComplete = 'Analysis complete: %s';
  SAnalysisFailed = 'Python script execution failed for: %s';
  SJsonNotFound = 'JSON output not found for: %s';
  SChartNotFound = 'Chart image not found.';
  SChartLoaded = 'Chart loaded: %s';
  SNoChartArchive = 'No chart found in archive: %s';
  SBulkScanStarted = 'Bulk scan started (%d symbols)...';
  SBulkScanDone = 'Bulk scan completed.';
  SScanProgress = 'Scanning %d/%d: %s';
  SNoStocks = 'No stocks in watchlist.';
  SDuplicateStock = 'Asset code already exists.';
  SStockAdded = 'Added: %s';
  SRemoveConfirm = 'Remove %s from watchlist?';
  SDeleteHistoryConfirm = 'Delete selected analysis record?';
  SDeleteAllConfirm = 'Delete all analysis history?';
  SAllHistoryCleared = 'All history cleared.';
  SRecordDeleted = 'Record deleted: %s';
  SDbLogError = 'DB log error: %s';
  SDbOperational = 'Database engine operational.';
  SPythonLinked = 'Python Runtime linked successfully.';
  SPythonWarning = 'Python load warning: %s';
  SAccessRestricted = 'Access Restricted: Administrative privileges required.';
  SThemeChanged = 'Theme: %s';
  SExportSuccess = 'Export completed: %s';
  SExportFailed = 'Export failed.';
  STimeout = 'Analysis timed out: %s';
  SPipCheckOk = 'Python dependencies verified.';
  SPipCheckFail = 'Dependency check failed — run: pip install -r requirements.txt';

  // Settings
  SSettingsTitle = 'Terminal Configuration';
  SSettingsSaved = 'Settings saved successfully.';
  SAccountCreated = 'Account created successfully.';
  SPasswordUpdated = 'Password updated successfully.';
  SAccountDeleted = 'Account deleted successfully.';
  SCannotDeleteAdmin = 'Admin account cannot be deleted.';
  SUsernameExists = 'Username already exists.';
  SUsernameRequired = 'Username is required.';

implementation

end.
