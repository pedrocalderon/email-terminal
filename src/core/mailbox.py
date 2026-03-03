"""Mailbox models."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Mailbox:
    """Represents an IMAP mailbox/folder."""

    name: str
    display_name: Optional[str] = None
    flags: tuple = ()

    @property
    def cache_name(self) -> str:
        """Get sanitized cache directory name."""
        # Convert IMAP mailbox names to filesystem-safe names
        name_map = {
            "INBOX": "inbox",
            "[Gmail]/Sent Mail": "sent",
            "[Gmail]/Drafts": "drafts",
            "[Gmail]/Trash": "trash",
            "[Gmail]/Spam": "spam",
            "[Gmail]/All Mail": "all",
            "[Gmail]/Starred": "starred",
        }
        return name_map.get(self.name, self.name.lower().replace(" ", "_").replace("/", "_"))

    def __str__(self) -> str:
        return self.display_name or self.name

    @classmethod
    def from_dict(cls, data: dict) -> "Mailbox":
        """Create from dictionary."""
        return cls(
            name=data["name"],
            display_name=data.get("display_name"),
            flags=tuple(data.get("flags", []))
        )

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "name": self.name,
            "display_name": self.display_name,
            "flags": list(self.flags)
        }


# Common Gmail mailboxes
GMAIL_MAILBOXES = [
    Mailbox(name="INBOX", display_name="Inbox"),
    Mailbox(name="[Gmail]/Sent Mail", display_name="Sent"),
    Mailbox(name="[Gmail]/Drafts", display_name="Drafts"),
    Mailbox(name="[Gmail]/Trash", display_name="Trash"),
    Mailbox(name="[Gmail]/Spam", display_name="Spam"),
    Mailbox(name="[Gmail]/All Mail", display_name="All Mail"),
    Mailbox(name="[Gmail]/Starred", display_name="Starred"),
]
