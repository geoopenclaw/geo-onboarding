// ==================== GOOGLE APPS SCRIPT ====================
// This script handles form submissions and saves to Google Sheets
//
// Instructions:
// 1. Go to https://script.google.com/
// 2. Create a new project
// 3. Paste this code into the editor
// 4. Deploy as Web App
// 5. Copy the URL and paste into index.html (GOOGLE_SCRIPT_URL)
// ===========================================================

function doPost(e) {
  try {
    // Get the active spreadsheet
    var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('客戶登記') 
                || SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
    
    // If sheet doesn't exist, create headers
    if (sheet.getLastRow() === 0) {
      sheet.appendRow([
        '時間', '姓名', '電話', '地址', '有電腦', '電腦類型', '同意'
      ]);
    }
    
    // Parse the incoming JSON data
    var data = JSON.parse(e.postData.contents);
    
    // Append the data to the sheet
    sheet.appendRow([
      data.timestamp || new Date().toISOString(),
      data.name || '',
      data.phone || '',
      data.address || '',
      data.has_computer || '',
      data.computer_type || '',
      data.consent ? '是' : '否'
    ]);
    
    // Return success response
    return ContentService
      .createTextOutput(JSON.stringify({ 'result': 'success' }))
      .setMimeType(ContentService.MimeType.JSON);
      
  } catch (error) {
    // Return error response
    return ContentService
      .createTextOutput(JSON.stringify({ 'result': 'error', 'message': error.message }))
      .setMimeType(ContentService.MimeType.JSON);
  }
}

function doGet(e) {
  // Handle GET requests (for testing)
  return ContentService
    .createTextOutput(JSON.stringify({ 'status': 'ok', 'message': 'GEO Client Onboarding API is running' }))
    .setMimeType(ContentService.MimeType.JSON);
}

// Helper function to set up the spreadsheet
function setupSpreadsheet() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  
  // Create or get the sheet
  var sheet = ss.getSheetByName('客戶登記');
  if (!sheet) {
    sheet = ss.insertSheet('客戶登記');
  }
  
  // Set headers
  sheet.clear();
  sheet.appendRow([
    '時間', '姓名', '電話', '地址', '有電腦', '電腦類型', '同意'
  ]);
  
  // Format header row
  sheet.getRange(1, 1, 1, 7).setFontWeight('bold');
  sheet.setFrozenRows(1);
  
  return sheet;
}
