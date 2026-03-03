"""IMAP operations (mark read, archive, delete, flag)."""

from typing import List
from imap_tools import MailBox, MailMessageFlags


class ImapOperations:
    """Handles IMAP operations on emails."""

    def __init__(self, mailbox: MailBox):
        """Initialize operations handler.

        Args:
            mailbox: Connected MailBox instance
        """
        self.mailbox = mailbox

    def mark_seen(self, uids: List[int]) -> bool:
        """Mark emails as seen/read.

        Args:
            uids: List of email UIDs

        Returns:
            True if successful
        """
        try:
            self.mailbox.flag(uids, [MailMessageFlags.SEEN], True)
            return True
        except Exception as e:
            print(f"Failed to mark as seen: {e}")
            return False

    def mark_unseen(self, uids: List[int]) -> bool:
        """Mark emails as unseen/unread.

        Args:
            uids: List of email UIDs

        Returns:
            True if successful
        """
        try:
            self.mailbox.flag(uids, [MailMessageFlags.SEEN], False)
            return True
        except Exception as e:
            print(f"Failed to mark as unseen: {e}")
            return False

    def flag(self, uids: List[int]) -> bool:
        """Flag/star emails.

        Args:
            uids: List of email UIDs

        Returns:
            True if successful
        """
        try:
            self.mailbox.flag(uids, [MailMessageFlags.FLAGGED], True)
            return True
        except Exception as e:
            print(f"Failed to flag: {e}")
            return False

    def unflag(self, uids: List[int]) -> bool:
        """Unflag/unstar emails.

        Args:
            uids: List of email UIDs

        Returns:
            True if successful
        """
        try:
            self.mailbox.flag(uids, [MailMessageFlags.FLAGGED], False)
            return True
        except Exception as e:
            print(f"Failed to unflag: {e}")
            return False

    def archive(self, uids: List[int]) -> bool:
        """Archive emails (move to All Mail, remove from Inbox).

        For Gmail, this means removing the INBOX label.

        Args:
            uids: List of email UIDs

        Returns:
            True if successful
        """
        try:
            # Gmail-specific: Move to All Mail
            self.mailbox.move(uids, '[Gmail]/All Mail')
            return True
        except Exception as e:
            print(f"Failed to archive: {e}")
            return False

    def trash(self, uids: List[int]) -> bool:
        """Move emails to trash.

        Args:
            uids: List of email UIDs

        Returns:
            True if successful
        """
        try:
            self.mailbox.move(uids, '[Gmail]/Trash')
            return True
        except Exception as e:
            print(f"Failed to move to trash: {e}")
            return False

    def delete_permanently(self, uids: List[int]) -> bool:
        """Delete emails permanently.

        Args:
            uids: List of email UIDs

        Returns:
            True if successful
        """
        try:
            self.mailbox.delete(uids)
            return True
        except Exception as e:
            print(f"Failed to delete: {e}")
            return False

    def spam(self, uids: List[int]) -> bool:
        """Mark emails as spam.

        Args:
            uids: List of email UIDs

        Returns:
            True if successful
        """
        try:
            self.mailbox.move(uids, '[Gmail]/Spam')
            return True
        except Exception as e:
            print(f"Failed to mark as spam: {e}")
            return False

    def move(self, uids: List[int], destination: str) -> bool:
        """Move emails to another mailbox.

        Args:
            uids: List of email UIDs
            destination: Destination mailbox name

        Returns:
            True if successful
        """
        try:
            self.mailbox.move(uids, destination)
            return True
        except Exception as e:
            print(f"Failed to move: {e}")
            return False

    def copy(self, uids: List[int], destination: str) -> bool:
        """Copy emails to another mailbox.

        Args:
            uids: List of email UIDs
            destination: Destination mailbox name

        Returns:
            True if successful
        """
        try:
            self.mailbox.copy(uids, destination)
            return True
        except Exception as e:
            print(f"Failed to copy: {e}")
            return False
