# Gmail API Setup Guide

Follow these steps to set up Gmail API access for the Draft Response Agent.

## Step 1: Go to Google Cloud Console

Open this link in your browser: https://console.cloud.google.com/

## Step 2: Create a New Project

1. Click on the project dropdown at the top of the page (it might say "Select a project")
2. Click "NEW PROJECT" in the top right
3. Enter project details:
   - **Project name**: `Gmail Draft Agent` (or any name you prefer)
   - **Location**: Leave as default (No organization)
4. Click "CREATE"
5. Wait for the project to be created (takes a few seconds)
6. Make sure your new project is selected in the project dropdown

## Step 3: Enable Gmail API

1. In the left sidebar, click "APIs & Services" > "Library"
   - Or use this direct link: https://console.cloud.google.com/apis/library
2. In the search bar, type "Gmail API"
3. Click on "Gmail API" from the results
4. Click the blue "ENABLE" button
5. Wait for it to enable (takes a few seconds)

## Step 4: Configure OAuth Consent Screen

Before creating credentials, you need to configure the OAuth consent screen:

1. Go to "APIs & Services" > "OAuth consent screen"
   - Or use this direct link: https://console.cloud.google.com/apis/credentials/consent
2. Select **"External"** as the User Type
3. Click "CREATE"
4. Fill in the required fields:
   - **App name**: `Gmail Draft Agent`
   - **User support email**: Select your email from dropdown
   - **Developer contact information**: Enter your email
5. Leave all other fields as default
6. Click "SAVE AND CONTINUE"
7. On the "Scopes" page, click "SAVE AND CONTINUE" (no need to add scopes manually)
8. On the "Test users" page, click "ADD USERS"
   - Add your Gmail address that you'll use with the agent
   - Click "ADD"
   - Click "SAVE AND CONTINUE"
9. Review the summary and click "BACK TO DASHBOARD"

## Step 5: Create OAuth 2.0 Credentials

1. Go to "APIs & Services" > "Credentials"
   - Or use this direct link: https://console.cloud.google.com/apis/credentials
2. Click "+ CREATE CREDENTIALS" at the top
3. Select "OAuth client ID"
4. For Application type, select **"Desktop app"**
5. Enter a name: `Gmail Draft Agent Desktop`
6. Click "CREATE"
7. A dialog will appear with your Client ID and Client Secret
   - Click "DOWNLOAD JSON" button
8. Save the downloaded file

## Step 6: Rename and Move the Credentials File

1. Find the downloaded file (usually in your Downloads folder)
   - It will be named something like `client_secret_xxxxx.apps.googleusercontent.com.json`
2. **Rename it to exactly**: `credentials.json`
3. **Move it to your project folder**:
   ```
   c:\Users\risha\OneDrive\30 - Projects\09 - AI Agents\01 - Gmail Integration\credentials.json
   ```

## Step 7: Verify Setup

Check that you have the file in the right place:
- The file should be named `credentials.json` (exactly, lowercase)
- It should be in the project root folder (same folder as main.py)

## What's Next?

After completing these steps, you can proceed to:
- Step 3: Get your Gemini API key
- Step 4: Create your .env file
- Step 5: Run the agent

## Troubleshooting

### "OAuth consent screen not configured" error
- Make sure you completed Step 4 (Configure OAuth Consent Screen)
- Make sure you added yourself as a test user

### Can't find the downloaded credentials file
- Check your Downloads folder
- Look for files starting with `client_secret_`
- The file should be a .json file

### Need help?
If you run into issues, let me know which step you're stuck on!
