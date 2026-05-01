// 1. Open Google Sheets -> Extensions -> Apps Script
// 2. Paste this code into the editor, replacing the existing code
// 3. Click Deploy -> New Deployment -> Select type "Web app"
// 4. Set "Execute as" to "Me" and "Who has access" to "Anyone"
// 5. Click Deploy, authorize the permissions, and copy the Web app URL
// 6. Paste the URL into your .env file as APP_SCRIPT_URL

function doPost(e) {
  try {
    // Get the active sheet
    var sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
    
    // Parse the JSON data sent from the Telegram Bot
    var data = JSON.parse(e.postData.contents);
    
    // Map the JSON keys (matching the Python dictionary)
    var name = data["Name"] || "";
    var date = data["date"] || "";
    var meetings = data["Mettings_Scheduled"] || "";
    var calls = data["Number_of_Calls/Day"] || "";
    var email = data["Email"] || "";
    var mobile = data["Mobile"] || "";
    
    // Add a real-time timestamp for when it was logged
    var timestamp = new Date();
    
    // Check if sheet is empty and add headers if needed
    if (sheet.getLastRow() === 0) {
      sheet.appendRow(["Timestamp", "Name", "Date", "Meetings Scheduled", "Number of Calls/Day", "Email", "Mobile"]);
      // Make headers bold
      sheet.getRange(1, 1, 1, 7).setFontWeight("bold");
    }
    
    // Append the parsed data as a new row
    sheet.appendRow([timestamp, name, date, meetings, calls, email, mobile]);
    
    // Return a success response back to Python
    return ContentService.createTextOutput(JSON.stringify({"status": "success"}))
      .setMimeType(ContentService.MimeType.JSON);
      
  } catch (error) {
    // Return an error response if something fails
    return ContentService.createTextOutput(JSON.stringify({"status": "error", "message": error.toString()}))
      .setMimeType(ContentService.MimeType.JSON);
  }
}
