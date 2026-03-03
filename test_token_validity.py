"""Test OAuth2 token validity."""

import sys
import json
from pathlib import Path
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

def test_token(email: str):
    """Test if OAuth2 token is valid."""
    # Load token
    token_file = Path.home() / ".email-terminal" / "tokens" / f"{email.replace('@', '_at_').replace('.', '_')}.json"

    if not token_file.exists():
        print(f"Token file not found: {token_file}")
        sys.exit(1)

    with open(token_file) as f:
        creds_data = json.load(f)

    # Create credentials object
    creds = Credentials.from_authorized_user_info(creds_data, ['https://mail.google.com/'])

    print(f"Testing token for {email}")
    print(f"Token: {creds.token[:30]}...")
    print(f"Valid: {creds.valid}")
    print(f"Expired: {creds.expired}")
    print(f"Has refresh token: {bool(creds.refresh_token)}")
    print()

    # Try to refresh if expired
    if creds.expired and creds.refresh_token:
        print("Token expired, refreshing...")
        try:
            creds.refresh(Request())
            print("✓ Token refreshed successfully")
            print(f"New token: {creds.token[:30]}...")
            print(f"Valid: {creds.valid}")
            print(f"Expired: {creds.expired}")
        except Exception as e:
            print(f"✗ Failed to refresh: {e}")
            sys.exit(1)
    elif not creds.valid:
        print("✗ Token is not valid and cannot be refreshed")
        sys.exit(1)
    else:
        print("✓ Token is valid")

    # Print token info
    print("\nToken details:")
    print(f"  Client ID: {creds.client_id}")
    print(f"  Scopes: {creds.scopes}")
    print(f"  Token URI: {creds.token_uri}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_token_validity.py <email>")
        sys.exit(1)

    test_token(sys.argv[1])
