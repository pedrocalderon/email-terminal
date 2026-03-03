"""Main entry point for Email Terminal."""

import argparse
import sys
from pathlib import Path

from src.core.account import Account
from src.core.mailbox import Mailbox
from src.tui.app import EmailTerminalApp
from src.imap.sync import EmailSyncer
from src.imap.auth import OAuth2Authenticator


def setup_account(email: str) -> Account:
    """Set up account (authenticate if needed).

    Args:
        email: Email address

    Returns:
        Account object
    """
    print(f"Setting up account: {email}")

    # Create account
    account = Account(email=email)

    # Authenticate
    auth = OAuth2Authenticator()
    try:
        creds = auth.get_or_authenticate(email)
        print(f"✓ Authenticated as {email}")
    except Exception as e:
        print(f"✗ Authentication failed: {e}")
        sys.exit(1)

    return account


def sync_mailbox(account: Account, mailbox: Mailbox, force_full: bool = False, limit: int = 500):
    """Sync mailbox with IMAP server.

    Args:
        account: Account to sync
        mailbox: Mailbox to sync
        force_full: Force full sync
        limit: Limit for full sync
    """
    print(f"\nSyncing {account.email}/{mailbox.name}...")

    syncer = EmailSyncer(account, mailbox)
    stats = syncer.sync(force_full=force_full, limit=limit)

    print(f"\n✓ Sync complete")
    print(f"  Cache stats: {syncer.cache.get_cache_stats()}")


def run_tui(account: Account, mailbox: Mailbox = None):
    """Run TUI application.

    Args:
        account: Account to use
        mailbox: Mailbox to display (default: INBOX)
    """
    if not mailbox:
        mailbox = Mailbox(name="INBOX", display_name="Inbox")

    print(f"\nStarting Email Terminal...")
    print(f"Account: {account.email}")
    print(f"Mailbox: {mailbox.name}\n")

    app = EmailTerminalApp(account=account, mailbox=mailbox)
    app.run()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Email Terminal - A terminal-based email client for Gmail"
    )

    parser.add_argument(
        "email",
        nargs="?",
        help="Email address to use"
    )

    parser.add_argument(
        "--sync",
        action="store_true",
        help="Sync emails before starting TUI"
    )

    parser.add_argument(
        "--sync-only",
        action="store_true",
        help="Only sync, don't start TUI"
    )

    parser.add_argument(
        "--full",
        action="store_true",
        help="Force full sync (clear cache and re-download)"
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=500,
        help="Limit for full sync (default: 500)"
    )

    parser.add_argument(
        "--mailbox",
        default="INBOX",
        help="Mailbox to sync/display (default: INBOX)"
    )

    parser.add_argument(
        "--auth",
        action="store_true",
        help="Authenticate and exit"
    )

    args = parser.parse_args()

    # Check if email provided
    if not args.email:
        parser.print_help()
        print("\nError: Email address required")
        sys.exit(1)

    # Set up account
    account = setup_account(args.email)

    # Auth only mode
    if args.auth:
        print("✓ Authentication successful")
        return

    # Create mailbox
    mailbox = Mailbox(name=args.mailbox, display_name=args.mailbox)

    # Sync if requested
    if args.sync or args.sync_only or args.full:
        sync_mailbox(account, mailbox, force_full=args.full, limit=args.limit)

    # Exit if sync-only
    if args.sync_only:
        return

    # Run TUI
    run_tui(account, mailbox)


if __name__ == "__main__":
    main()
