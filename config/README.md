# Configuration

## Google OAuth2 Setup

To use Email Terminal with Gmail, you need to set up OAuth2 credentials:

1. **Go to Google Cloud Console**
   - Visit: https://console.cloud.google.com/

2. **Create a New Project**
   - Click "New Project"
   - Name it "Email Terminal" (or any name you prefer)
   - Click "Create"

3. **Enable Gmail API**
   - In the left sidebar, go to "APIs & Services" > "Library"
   - Search for "Gmail API"
   - Click on it and press "Enable"

4. **Create OAuth2 Credentials**
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - If prompted, configure the OAuth consent screen:
     - User Type: External
     - App name: Email Terminal
     - User support email: your email
     - Developer contact: your email
     - Scopes: Add https://mail.google.com/
     - Test users: Add your email address
   - Application type: Desktop app
   - Name: Email Terminal Client
   - Click "Create"

5. **Download Credentials**
   - Click the download button (⬇) next to your newly created OAuth2 client
   - Save the downloaded file as `client_secret.json` in this directory

6. **File Structure**
   ```
   config/
   ├── client_secret.json    # Your OAuth2 credentials (required)
   └── accounts.json         # Account configuration (optional)
   ```

## First Run

When you run the application for the first time:

```bash
python -m src.main your.email@gmail.com --auth
```

This will:
1. Open your browser for OAuth2 authorization
2. Ask you to grant access to Gmail
3. Save the access token securely in your system keyring

## Multiple Accounts

You can use multiple Gmail accounts. Each account needs to be authenticated separately:

```bash
python -m src.main account1@gmail.com --auth
python -m src.main account2@gmail.com --auth
```

## Security

- OAuth2 tokens are stored securely in your system keyring (via the `keyring` library)
- The `client_secret.json` file contains your OAuth2 client credentials
- Never share your `client_secret.json` file or commit it to version control
- The `.gitignore` file is configured to exclude these files

## Troubleshooting

**Error: "Client secret file not found"**
- Make sure `client_secret.json` is in the `config/` directory
- Download it from Google Cloud Console

**Error: "Authentication failed"**
- Make sure your Google account is added as a test user in the OAuth consent screen
- Check that the Gmail API is enabled
- Try deleting the stored credentials and re-authenticating

**Error: "Invalid credentials"**
- Your OAuth2 token may have expired
- Re-run authentication: `python -m src.main your@email.com --auth`
