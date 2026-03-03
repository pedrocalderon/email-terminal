"""OAuth2 authentication for Gmail."""

import json
import os
from pathlib import Path
from typing import Optional, Dict

from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials


# Gmail OAuth2 scopes
SCOPES = [
    'https://mail.google.com/',  # Full Gmail access (read, write, delete)
]

# Directory for storing tokens
TOKENS_DIR = Path.home() / ".email-terminal" / "tokens"


class OAuth2Authenticator:
    """Handles OAuth2 authentication for Gmail."""

    def __init__(self, config_dir: str = "config"):
        """Initialize authenticator.

        Args:
            config_dir: Directory containing client_secret.json
        """
        self.config_dir = Path(config_dir)
        self.client_secret_file = self.config_dir / "client_secret.json"

        # Ensure tokens directory exists
        TOKENS_DIR.mkdir(parents=True, exist_ok=True)

    def get_credentials(self, account_email: str) -> Optional[Credentials]:
        """Get valid OAuth2 credentials for account.

        Args:
            account_email: Email address of the account

        Returns:
            Valid credentials or None if authentication needed
        """
        # Try to load credentials from file
        creds = self._load_credentials(account_email)

        if not creds:
            return None

        # Always try to refresh if we have a refresh token
        # This ensures we have a fresh access token
        if creds.refresh_token:
            try:
                # Check if expired or about to expire
                if creds.expired or not creds.valid:
                    print(f"Refreshing expired token for {account_email}...")
                    creds.refresh(Request())
                    self._save_credentials(account_email, creds)
                return creds
            except Exception as e:
                print(f"Failed to refresh credentials: {e}")
                return None

        # Return valid credentials (only if no refresh token available)
        if creds and creds.valid:
            return creds

        return None

    def authenticate(self, account_email: str) -> Credentials:
        """Perform OAuth2 authentication flow.

        Args:
            account_email: Email address of the account

        Returns:
            Valid credentials

        Raises:
            FileNotFoundError: If client_secret.json not found
            Exception: If authentication fails
        """
        if not self.client_secret_file.exists():
            raise FileNotFoundError(
                f"Client secret file not found: {self.client_secret_file}\n"
                "Please download OAuth2 credentials from Google Cloud Console:\n"
                "1. Go to https://console.cloud.google.com/\n"
                "2. Create a project and enable Gmail API\n"
                "3. Create OAuth2 credentials (Desktop application)\n"
                f"4. Download and save as {self.client_secret_file}"
            )

        # Run OAuth2 flow
        flow = InstalledAppFlow.from_client_secrets_file(
            str(self.client_secret_file),
            scopes=SCOPES
        )

        # Use local server for callback
        creds = flow.run_local_server(
            port=0,
            prompt='consent',
            authorization_prompt_message='Please visit this URL to authorize: {url}',
            success_message='Authentication successful! You can close this window.',
        )

        # Save credentials
        self._save_credentials(account_email, creds)

        return creds

    def get_or_authenticate(self, account_email: str) -> Credentials:
        """Get credentials or authenticate if needed.

        Args:
            account_email: Email address of the account

        Returns:
            Valid credentials
        """
        creds = self.get_credentials(account_email)
        if not creds:
            print(f"Authenticating {account_email}...")
            creds = self.authenticate(account_email)
        return creds

    def _get_token_file(self, account_email: str) -> Path:
        """Get token file path for account.

        Args:
            account_email: Email address of the account

        Returns:
            Path to token file
        """
        # Sanitize email for filename
        safe_email = account_email.replace("@", "_at_").replace(".", "_")
        return TOKENS_DIR / f"{safe_email}.json"

    def _load_credentials(self, account_email: str) -> Optional[Credentials]:
        """Load credentials from file.

        Args:
            account_email: Email address of the account

        Returns:
            Credentials or None if not found
        """
        try:
            token_file = self._get_token_file(account_email)
            if not token_file.exists():
                return None

            with open(token_file, 'r') as f:
                creds_data = json.load(f)

            return Credentials.from_authorized_user_info(creds_data, SCOPES)
        except Exception as e:
            print(f"Failed to load credentials: {e}")
            return None

    def _save_credentials(self, account_email: str, creds: Credentials):
        """Save credentials to file.

        Args:
            account_email: Email address of the account
            creds: Credentials to save
        """
        try:
            creds_data = {
                'token': creds.token,
                'refresh_token': creds.refresh_token,
                'token_uri': creds.token_uri,
                'client_id': creds.client_id,
                'client_secret': creds.client_secret,
                'scopes': creds.scopes,
            }

            token_file = self._get_token_file(account_email)
            with open(token_file, 'w') as f:
                json.dump(creds_data, f, indent=2)

            # Set restrictive permissions (owner read/write only)
            token_file.chmod(0o600)

            print(f"Credentials saved to {token_file}")
        except Exception as e:
            print(f"Failed to save credentials: {e}")

    def revoke_credentials(self, account_email: str):
        """Revoke and delete credentials for account.

        Args:
            account_email: Email address of the account
        """
        try:
            token_file = self._get_token_file(account_email)
            if token_file.exists():
                token_file.unlink()
                print(f"Credentials deleted from {token_file}")
        except Exception as e:
            print(f"Failed to delete credentials: {e}")

    def get_access_token(self, account_email: str) -> str:
        """Get OAuth2 access token for IMAP/SMTP authentication.

        Args:
            account_email: Email address of the account

        Returns:
            Access token string

        Raises:
            Exception: If credentials not available
        """
        creds = self.get_or_authenticate(account_email)
        if not creds or not creds.token:
            raise Exception(f"No valid credentials for {account_email}")

        # Debug info
        print(f"Using access token: {creds.token[:20]}... (valid: {creds.valid}, expired: {creds.expired})")

        return creds.token


def generate_oauth2_string(username: str, access_token: str) -> str:
    """Generate OAuth2 authentication string for IMAP.

    Args:
        username: Email address
        access_token: OAuth2 access token

    Returns:
        Base64-encoded OAuth2 string
    """
    import base64
    auth_string = f'user={username}\x01auth=Bearer {access_token}\x01\x01'
    return base64.b64encode(auth_string.encode()).decode()


# CLI for testing authentication
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python -m src.imap.auth <email>")
        sys.exit(1)

    email = sys.argv[1]
    auth = OAuth2Authenticator()

    try:
        creds = auth.get_or_authenticate(email)
        print(f"✓ Successfully authenticated {email}")
        print(f"Token: {creds.token[:20]}...")
    except Exception as e:
        print(f"✗ Authentication failed: {e}")
        sys.exit(1)
