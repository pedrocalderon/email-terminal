"""Email synchronization with IMAP server."""

from typing import Optional, List
from imap_tools import MailBox, AND
from datetime import datetime

from src.core.account import Account
from src.core.mailbox import Mailbox
from src.cache.json_cache import CacheManager
from src.imap.auth import OAuth2Authenticator, generate_oauth2_string
from src.imap.message_parser import parse_message, parse_message_headers_only
from src.imap.operations import ImapOperations


class EmailSyncer:
    """Handles email synchronization with IMAP server."""

    def __init__(self, account: Account, mailbox: Mailbox, cache_root: str = "cache"):
        """Initialize email syncer.

        Args:
            account: Account configuration
            mailbox: Mailbox to sync
            cache_root: Root cache directory
        """
        self.account = account
        self.mailbox = mailbox
        self.cache = CacheManager(
            account.email,
            mailbox.cache_name,
            cache_root
        )
        self.authenticator = OAuth2Authenticator()

    def _connect(self) -> MailBox:
        """Connect to IMAP server with OAuth2.

        Returns:
            Connected MailBox instance
        """
        # Get OAuth2 credentials
        access_token = self.authenticator.get_access_token(self.account.email)

        # Connect to IMAP
        mailbox = MailBox(self.account.imap_server)

        # Login with OAuth2 using xoauth2 method
        mailbox.xoauth2(self.account.email, access_token, initial_folder=self.mailbox.name)

        return mailbox

    def initial_fetch(self, limit: int = 500, headers_only: bool = False) -> dict:
        """Perform initial fetch of emails.

        Args:
            limit: Maximum number of emails to fetch (default: 500)
            headers_only: Fetch only headers for faster sync

        Returns:
            Dictionary with sync statistics
        """
        print(f"Starting initial fetch for {self.account.email}/{self.mailbox.name}...")
        print(f"Limit: {limit} emails, Headers only: {headers_only}")

        stats = {
            "fetched": 0,
            "cached": 0,
            "errors": 0,
            "start_time": datetime.now()
        }

        try:
            with self._connect() as mb:
                # Get mailbox status
                status = mb.folder.status(self.mailbox.name)
                print(f"Mailbox status: {status}")

                # Store UIDVALIDITY
                uidvalidity = status.get('UIDVALIDITY', 0)
                if isinstance(uidvalidity, list):
                    uidvalidity = uidvalidity[0]
                self.cache.metadata.set_uidvalidity(uidvalidity)
                self.cache.metadata.set_mailbox(self.mailbox.name)

                # Fetch emails (most recent first)
                print(f"Fetching emails...")
                fetch_criteria = AND(all=True)

                for msg in mb.fetch(
                    criteria=fetch_criteria,
                    limit=limit,
                    reverse=True,  # Most recent first
                    mark_seen=False
                ):
                    try:
                        stats["fetched"] += 1

                        if headers_only:
                            # Fast: headers only for index
                            summary = parse_message_headers_only(msg)
                            self.cache.metadata.update_index(msg.uid, summary)
                        else:
                            # Full: parse and save complete email
                            email = parse_message(msg)
                            self.cache.save_email(email)
                            stats["cached"] += 1

                        # Progress indicator
                        if stats["fetched"] % 50 == 0:
                            print(f"  Fetched {stats['fetched']} emails...")

                    except Exception as e:
                        print(f"Error parsing email UID {msg.uid}: {e}")
                        stats["errors"] += 1

                # Update metadata
                self.cache.metadata.update_last_sync()
                self.cache.metadata.save()

        except Exception as e:
            print(f"Error during initial fetch: {e}")
            stats["errors"] += 1

        stats["end_time"] = datetime.now()
        stats["duration"] = (stats["end_time"] - stats["start_time"]).total_seconds()

        print(f"Initial fetch complete:")
        print(f"  Fetched: {stats['fetched']} emails")
        print(f"  Cached: {stats['cached']} emails")
        print(f"  Errors: {stats['errors']}")
        print(f"  Duration: {stats['duration']:.2f}s")

        return stats

    def incremental_sync(self) -> dict:
        """Perform incremental sync (fetch only new/updated emails).

        Returns:
            Dictionary with sync statistics
        """
        print(f"Starting incremental sync for {self.account.email}/{self.mailbox.name}...")

        stats = {
            "new": 0,
            "updated": 0,
            "deleted": 0,
            "errors": 0,
            "start_time": datetime.now()
        }

        try:
            with self._connect() as mb:
                # Get mailbox status
                status = mb.folder.status(self.mailbox.name)
                uidvalidity = status.get('UIDVALIDITY', 0)
                if isinstance(uidvalidity, list):
                    uidvalidity = uidvalidity[0]

                # Check UIDVALIDITY
                cached_uidvalidity = self.cache.metadata.get_uidvalidity()
                if cached_uidvalidity != uidvalidity:
                    print("UIDVALIDITY changed! Clearing cache and doing full sync...")
                    self.cache.clear_cache()
                    return self.initial_fetch()

                # Get last UID
                last_uid = self.cache.metadata.get_last_uid()
                print(f"Last synced UID: {last_uid}")

                # Fetch new emails (UID > last_uid)
                if last_uid > 0:
                    fetch_criteria = AND(uid=f'{last_uid + 1}:*')
                else:
                    fetch_criteria = AND(all=True)

                for msg in mb.fetch(criteria=fetch_criteria, mark_seen=False):
                    try:
                        # Check if email exists
                        if self.cache.has_email(msg.uid):
                            # Update flags only (email already cached)
                            email = parse_message(msg)
                            self.cache.update_flags(msg.uid, email.flags.to_dict())
                            stats["updated"] += 1
                        else:
                            # New email - save completely
                            email = parse_message(msg)
                            self.cache.save_email(email)
                            stats["new"] += 1

                    except Exception as e:
                        print(f"Error syncing email UID {msg.uid}: {e}")
                        stats["errors"] += 1

                # Detect deleted emails (emails in cache but not on server)
                # This is expensive, so we skip it for now
                # TODO: Implement efficient deleted email detection

                # Update metadata
                self.cache.metadata.update_last_sync()
                self.cache.metadata.save()

        except Exception as e:
            print(f"Error during incremental sync: {e}")
            stats["errors"] += 1

        stats["end_time"] = datetime.now()
        stats["duration"] = (stats["end_time"] - stats["start_time"]).total_seconds()

        print(f"Incremental sync complete:")
        print(f"  New: {stats['new']} emails")
        print(f"  Updated: {stats['updated']} emails")
        print(f"  Errors: {stats['errors']}")
        print(f"  Duration: {stats['duration']:.2f}s")

        return stats

    def sync(self, force_full: bool = False, limit: int = 500) -> dict:
        """Smart sync - incremental if possible, full if needed.

        Args:
            force_full: Force full sync even if incremental possible
            limit: Limit for full sync

        Returns:
            Dictionary with sync statistics
        """
        # Check if cache exists
        has_cache = self.cache.get_message_count() > 0

        if force_full or not has_cache:
            return self.initial_fetch(limit=limit)
        else:
            return self.incremental_sync()

    def get_operations(self) -> Optional[ImapOperations]:
        """Get IMAP operations handler.

        Returns:
            ImapOperations instance or None if connection fails
        """
        try:
            mb = self._connect()
            return ImapOperations(mb)
        except Exception as e:
            print(f"Failed to connect for operations: {e}")
            return None


# CLI for testing sync
if __name__ == "__main__":
    import sys
    from src.core.account import Account
    from src.core.mailbox import Mailbox

    if len(sys.argv) < 2:
        print("Usage: python -m src.imap.sync <email> [--full] [--limit N]")
        sys.exit(1)

    email = sys.argv[1]
    force_full = "--full" in sys.argv
    limit = 500

    if "--limit" in sys.argv:
        idx = sys.argv.index("--limit")
        if idx + 1 < len(sys.argv):
            limit = int(sys.argv[idx + 1])

    # Create account and mailbox
    account = Account(email=email)
    mailbox = Mailbox(name="INBOX", display_name="Inbox")

    # Sync
    syncer = EmailSyncer(account, mailbox)
    stats = syncer.sync(force_full=force_full, limit=limit)

    print(f"\nCache stats: {syncer.cache.get_cache_stats()}")
