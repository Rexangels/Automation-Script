"""
Automation Script for Creating New Users via API
==================================================

This script reads user information from a file OR Google Form/Sheets and sends it to 
your platform's API endpoint to create new users automatically.

SETUP INSTRUCTIONS:
-------------------
1. Install required packages:
   pip install requests gspread oauth2client

2. For Google Sheets Integration (Optional):
   a. Go to https://console.cloud.google.com/
   b. Create a new project or select existing one
   c. Enable Google Sheets API
   d. Create Service Account credentials
   e. Download the JSON credentials file
   f. Share your Google Sheet with the service account email
   g. Save credentials as 'credentials.json' in the same folder

3. Configure your settings in the main section at the bottom:
   - DATA_SOURCE: Choose "file" or "google_sheets"
   - API_ENDPOINT: Your platform's user creation API endpoint URL
   - INPUT_FILE: Path to the file containing user data (if using file)
   - GOOGLE_SHEET_NAME: Name of your Google Sheet (if using Google Sheets)
   - API_KEY: (Optional) Your API authentication key if required

4. Prepare your data:
   
   File Format (users.txt):
   username,email@example.com
   john_doe,john@example.com
   jane_smith,jane@example.com
   
   Google Form/Sheets Format:
   Create a form with fields for username and email
   Responses will automatically save to a Google Sheet

5. Run the script:
   python Script.py
"""

import requests
import json
import sys

# Try to import Google Sheets libraries (optional)
try:
    import gspread
    from oauth2client.service_account import ServiceAccountCredentials
    GOOGLE_SHEETS_AVAILABLE = True
except ImportError:
    GOOGLE_SHEETS_AVAILABLE = False

def read_users_from_file(filename):
    """
    Read usernames and emails from a text file.
    
    Expected file format (one user per line):
    username,email@example.com
    john_doe,john@example.com
    jane_smith,jane@example.com
    """
    users = []
    try:
        with open(filename, 'r') as file:
            for line in file:
                line = line.strip()
                if line and ',' in line:
                    username, email = line.split(',', 1)
                    users.append({
                        'username': username.strip(),
                        'email': email.strip()
                    })
        return users
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        return []
    except Exception as e:
        print(f"Error reading file: {e}")
        return []


def read_users_from_google_sheets(sheet_name, credentials_file='credentials.json', 
                                   username_column='Username', email_column='Email'):
    """
    Read usernames and emails from a Google Sheet (e.g., from Google Form responses).
    
    Args:
        sheet_name: Name of the Google Sheet
        credentials_file: Path to Google service account credentials JSON file
        username_column: Name of the column containing usernames
        email_column: Name of the column containing emails
    
    Returns:
        List of user dictionaries with 'username' and 'email' keys
    """
    if not GOOGLE_SHEETS_AVAILABLE:
        print("Error: Google Sheets libraries not installed.")
        print("Install with: pip install gspread oauth2client")
        return []
    
    users = []
    try:
        # Define the scope
        scope = [
            'https://spreadsheets.google.com/feeds',
            'https://www.googleapis.com/auth/drive'
        ]
        
        # Authenticate using service account credentials
        print(f"Authenticating with Google Sheets...")
        creds = ServiceAccountCredentials.from_json_keyfile_name(credentials_file, scope)
        client = gspread.authorize(creds)
        
        # Open the sheet
        print(f"Opening sheet: {sheet_name}")
        sheet = client.open(sheet_name).sheet1  # Opens first worksheet
        
        # Get all records as dictionaries
        records = sheet.get_all_records()
        
        print(f"Found {len(records)} rows in the sheet")
        
        # Extract username and email from each record
        for record in records:
            # Try to find the username and email columns (case-insensitive)
            username = None
            email = None
            
            for key, value in record.items():
                if key.lower() == username_column.lower() or 'username' in key.lower() or 'name' in key.lower():
                    username = str(value).strip()
                if key.lower() == email_column.lower() or 'email' in key.lower() or 'e-mail' in key.lower():
                    email = str(value).strip()
            
            # Only add if both username and email are found and not empty
            if username and email and '@' in email:
                users.append({
                    'username': username,
                    'email': email
                })
            elif username or email:  # One field found but not both
                print(f"⚠ Skipping incomplete record: username={username}, email={email}")
        
        print(f"✓ Successfully extracted {len(users)} valid users from Google Sheet")
        return users
        
    except FileNotFoundError:
        print(f"Error: Credentials file '{credentials_file}' not found.")
        print("Please download your Google service account credentials and save as 'credentials.json'")
        return []
    except gspread.exceptions.SpreadsheetNotFound:
        print(f"Error: Google Sheet '{sheet_name}' not found.")
        print("Make sure the sheet name is correct and shared with your service account email.")
        return []
    except Exception as e:
        print(f"Error reading from Google Sheets: {e}")
        return []

def send_user_to_api(user_data, api_url, api_key=None):
    """
    Send a single user's data to the API endpoint.
    
    Args:
        user_data: Dictionary with 'username' and 'email'
        api_url: The API endpoint URL
        api_key: Optional API key for authentication
    """
    headers = {
        'Content-Type': 'application/json'
    }
    
    # Add API key to headers if provided
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    try:
        response = requests.post(api_url, json=user_data, headers=headers, timeout=10)
        
        if response.status_code in [200, 201]:
            print(f"✓ Successfully sent: {user_data['username']} ({user_data['email']})")
            return True
        else:
            print(f"✗ Failed to send {user_data['username']}: {response.status_code} - {response.text}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"✗ Network error for {user_data['username']}: {e}")
        return False

def send_all_users(users, api_url, api_key=None):
    """
    Send all users to the API.
    
    Args:
        users: List of user dictionaries
        api_url: API endpoint URL
        api_key: Optional API key
    """
    if not users:
        print("No users found to send.")
        return
    
    print(f"\nFound {len(users)} users. Sending to API...\n")
    
    success_count = 0
    fail_count = 0
    
    for user in users:
        if send_user_to_api(user, api_url, api_key):
            success_count += 1
        else:
            fail_count += 1
    
    print(f"\n{'='*50}")
    print(f"Results: {success_count} successful, {fail_count} failed")
    print(f"{'='*50}")


# ============================================================================
# CONFIGURATION SECTION - CUSTOMIZE THESE SETTINGS FOR YOUR PLATFORM
# ============================================================================

if __name__ == "__main__":
    # ========================================================================
    # 0. DATA SOURCE: Choose where to read user data from
    # ========================================================================
    # Options:
    #   - "file": Read from a text file (users.txt)
    #   - "google_sheets": Read from Google Sheets (Google Form responses)
    
    DATA_SOURCE = "file"  # ← CHANGE THIS to "file" or "google_sheets"
    
    
    # ========================================================================
    # 1. API ENDPOINT: Replace with your platform's user creation endpoint
    # ========================================================================
    # Examples:
    #   - https://api.yourplatform.com/v1/users
    #   - https://yourplatform.com/api/users/create
    #   - http://localhost:3000/api/users
    
    API_ENDPOINT = "https://api.yourplatform.com/users"  # ← CHANGE THIS
    
    
    # ========================================================================
    # 2A. FILE INPUT: Path to the file containing user data
    # ========================================================================
    # (Only needed if DATA_SOURCE = "file")
    # The file should contain one user per line in the format:
    # username,email@example.com
    #
    # You can use:
    #   - Relative path: "users.txt" (in the same folder as this script)
    #   - Absolute path: "C:\\Users\\YourName\\Documents\\users.txt"
    
    INPUT_FILE = "users.txt"  # ← CHANGE THIS
    
    
    # ========================================================================
    # 2B. GOOGLE SHEETS INPUT: Settings for reading from Google Form/Sheets
    # ========================================================================
    # (Only needed if DATA_SOURCE = "google_sheets")
    
    # Name of your Google Sheet (the one linked to your Google Form)
    GOOGLE_SHEET_NAME = "User Registration Form (Responses)"  # ← CHANGE THIS
    
    # Path to your Google service account credentials JSON file
    GOOGLE_CREDENTIALS_FILE = "credentials.json"  # ← CHANGE THIS if needed
    
    # Column names in your sheet (the script will auto-detect common variations)
    # These are just hints - the script will try to find username/email columns
    USERNAME_COLUMN = "Username"  # ← CHANGE THIS if your column name differs
    EMAIL_COLUMN = "Email"        # ← CHANGE THIS if your column name differs
    
    
    # ========================================================================
    # 3. API KEY (Optional): Add your API authentication key if required
    # ========================================================================
    # If your platform requires authentication, provide your API key here.
    # Set to None if no authentication is needed.
    #
    # The key will be sent as: Authorization: Bearer YOUR_API_KEY
    
    API_KEY = None  # ← CHANGE THIS (e.g., "your-api-key-here" or None)
    
    
    # ========================================================================
    # RUN THE SCRIPT
    # ========================================================================
    print("=" * 50)
    print("User Creation Automation Script")
    print("=" * 50)
    print(f"Data Source: {DATA_SOURCE.upper()}")
    print(f"API Endpoint: {API_ENDPOINT}")
    
    if DATA_SOURCE == "file":
        print(f"Input File: {INPUT_FILE}")
    elif DATA_SOURCE == "google_sheets":
        print(f"Google Sheet: {GOOGLE_SHEET_NAME}")
        if not GOOGLE_SHEETS_AVAILABLE:
            print("\n❌ ERROR: Google Sheets libraries not installed!")
            print("Run: pip install gspread oauth2client")
            sys.exit(1)
    
    print(f"Authentication: {'Enabled' if API_KEY else 'Disabled'}")
    print("=" * 50)
    
    # Read users based on selected data source
    users = []
    
    if DATA_SOURCE == "file":
        users = read_users_from_file(INPUT_FILE)
    elif DATA_SOURCE == "google_sheets":
        users = read_users_from_google_sheets(
            GOOGLE_SHEET_NAME, 
            GOOGLE_CREDENTIALS_FILE,
            USERNAME_COLUMN,
            EMAIL_COLUMN
        )
    else:
        print(f"❌ ERROR: Invalid DATA_SOURCE '{DATA_SOURCE}'")
        print("Please set DATA_SOURCE to either 'file' or 'google_sheets'")
        sys.exit(1)
    
    # Execute the user creation process
    send_all_users(users, API_ENDPOINT, API_KEY)