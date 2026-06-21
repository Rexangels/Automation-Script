# Google Sheets Setup Guide

This guide will help you set up Google Sheets integration to automatically read user data from Google Form responses.

## Quick Overview

1. Install required packages
2. Set up Google Cloud Project
3. Create Service Account credentials
4. Share your Google Sheet with the service account
5. Configure the script

---

## Step 1: Install Required Packages

Open your terminal/command prompt and run:

```bash
pip install gspread oauth2client
```

---

## Step 2: Set Up Google Cloud Project

### 2.1 Go to Google Cloud Console
Visit: https://console.cloud.google.com/

### 2.2 Create a New Project (or select existing)
- Click "Select a project" at the top
- Click "New Project"
- Name it (e.g., "User Automation Script")
- Click "Create"

---

## Step 3: Enable Google Sheets API

### 3.1 Enable the API
1. In your project, go to "APIs & Services" > "Library"
2. Search for "Google Sheets API"
3. Click on it and press "Enable"

### 3.2 Enable Google Drive API (optional but recommended)
1. In the library, search for "Google Drive API"
2. Click on it and press "Enable"

---

## Step 4: Create Service Account Credentials

### 4.1 Create Service Account
1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "Service Account"
3. Fill in details:
   - Service account name: `user-automation`
   - Service account ID: (auto-generated)
   - Click "Create and Continue"
4. Skip the optional steps (click "Done")

### 4.2 Create JSON Key
1. Find your service account in the list
2. Click on it to open details
3. Go to the "Keys" tab
4. Click "Add Key" > "Create new key"
5. Select "JSON" format
6. Click "Create"
7. A JSON file will download - **save this as `credentials.json`** in the same folder as Script.py

### 4.3 Copy the Service Account Email
- In the service account details, copy the email address
- It looks like: `user-automation@your-project.iam.gserviceaccount.com`
- **You'll need this in the next step!**

---

## Step 5: Share Your Google Sheet

### 5.1 Open Your Google Sheet
- Go to the Google Sheet linked to your Google Form
- (Usually named "[Form Name] (Responses)")

### 5.2 Share with Service Account
1. Click the "Share" button (top right)
2. Paste the service account email you copied earlier
3. Give it "Viewer" or "Editor" permissions
4. Uncheck "Notify people"
5. Click "Share" or "Send"

---

## Step 6: Configure the Script

Open `Script.py` and update these settings:

```python
# Set data source to Google Sheets
DATA_SOURCE = "google_sheets"

# Name of your Google Sheet (exact name)
GOOGLE_SHEET_NAME = "User Registration Form (Responses)"

# Path to credentials file
GOOGLE_CREDENTIALS_FILE = "credentials.json"

# Column names in your sheet
USERNAME_COLUMN = "Username"  # Change if your column name differs
EMAIL_COLUMN = "Email"        # Change if your column name differs
```

---

## Step 7: Run the Script

```bash
python Script.py
```

---

## Common Issues & Solutions

### Error: "Spreadsheet not found"
- **Solution**: Make sure you've shared the Google Sheet with the service account email
- Check that the sheet name matches exactly (case-sensitive)

### Error: "Credentials file not found"
- **Solution**: Make sure `credentials.json` is in the same folder as `Script.py`
- Or provide the full path in the configuration

### Error: "Google Sheets libraries not installed"
- **Solution**: Run `pip install gspread oauth2client`

### Error: "Access denied"
- **Solution**: The service account needs permission to access the sheet
- Re-share the sheet with the service account email

### Can't find username/email columns
- **Solution**: The script auto-detects common column names
- Update `USERNAME_COLUMN` and `EMAIL_COLUMN` in the configuration to match your exact column names

---

## Tips

### Multiple Sheets
If you want to read from a specific sheet (not the first one):
```python
# In the read_users_from_google_sheets function, change:
sheet = client.open(sheet_name).sheet1  # First sheet
# To:
sheet = client.open(sheet_name).worksheet("Sheet Name")  # Specific sheet
```

### Automatic Updates
To run the script automatically when new form responses arrive:
1. Set up a task scheduler (Windows Task Scheduler, cron on Linux/Mac)
2. Or use Google Apps Script triggers
3. Or deploy as a cloud function

### Testing
Before running with real data:
1. Create a test Google Form
2. Submit a few test responses
3. Run the script with a test API endpoint

---

## Example Google Form Setup

Create a Google Form with these fields:

1. **Username** (Short answer)
   - Required: Yes
   
2. **Email** (Short answer)
   - Required: Yes
   - Validation: Email format

When users submit the form, responses automatically save to the linked Google Sheet!

---

## Security Notes

⚠️ **Important Security Considerations:**

1. **Never commit `credentials.json` to version control**
   - Add it to `.gitignore`
   
2. **Keep your credentials file secure**
   - Don't share it publicly
   - Restrict access to authorized users only

3. **Use minimal permissions**
   - Give the service account only "Viewer" access if possible
   
4. **Rotate credentials periodically**
   - Delete old keys and create new ones

---

## Need Help?

If you encounter issues:
1. Check the error message carefully
2. Verify each setup step was completed
3. Test with a simple sheet first
4. Make sure all packages are installed
