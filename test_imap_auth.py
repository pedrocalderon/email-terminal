"""Test IMAP OAuth2 authentication."""

import sys
import json
from pathlib import Path
from imap_tools import MailBox

def test_imap_oauth2(email: str):
    """Test IMAP OAuth2 connection."""
    # Load token
    token_file = Path.home() / ".email-terminal" / "tokens" / f"{email.replace('@', '_at_').replace('.', '_')}.json"

    if not token_file.exists():
        print(f"Token file not found: {token_file}")
        sys.exit(1)

    with open(token_file) as f:
        creds = json.load(f)

    access_token = creds['token']

    print(f"Testing IMAP OAuth2 for {email}")
    print(f"Token: {access_token[:30]}...")
    print(f"Scopes: {creds.get('scopes', [])}")
    print()

    # Test connection
    try:
        print("Connecting to imap.gmail.com...")
        mailbox = MailBox('imap.gmail.com')

        print(f"Authenticating as {email}...")
        mailbox.xoauth2(email, access_token, initial_folder='INBOX')

        print("✓ Authentication successful!")
        print(f"✓ Connected to INBOX")

        # Get folder status
        status = mailbox.folder.status('INBOX')
        print(f"\nMailbox status: {status}")

        mailbox.logout()

    except Exception as e:
        print(f"✗ Authentication failed: {e}")
        print(f"\nError type: {type(e).__name__}")

        # Try to get more details
        if hasattr(e, 'args'):
            print(f"Error args: {e.args}")

        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_imap_auth.py <email>")
        sys.exit(1)

    test_imap_oauth2(sys.argv[1])
