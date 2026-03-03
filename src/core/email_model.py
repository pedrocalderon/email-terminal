"""Email data models."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Optional


@dataclass
class EmailAddress:
    """Represents an email address with optional name."""

    email: str
    name: Optional[str] = None

    def __str__(self) -> str:
        if self.name:
            return f'"{self.name}" <{self.email}>'
        return self.email

    @classmethod
    def from_tuple(cls, addr_tuple):
        """Create from (name, email) tuple."""
        if isinstance(addr_tuple, tuple) and len(addr_tuple) == 2:
            name, email = addr_tuple
            return cls(email=email, name=name if name else None)
        return cls(email=str(addr_tuple))

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "email": self.email,
            "name": self.name
        }

    @classmethod
    def from_dict(cls, data: dict) -> "EmailAddress":
        """Create from dictionary."""
        return cls(
            email=data["email"],
            name=data.get("name")
        )


@dataclass
class EmailFlags:
    """Represents email flags."""

    seen: bool = False
    flagged: bool = False
    answered: bool = False
    draft: bool = False
    deleted: bool = False

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "seen": self.seen,
            "flagged": self.flagged,
            "answered": self.answered,
            "draft": self.draft,
            "deleted": self.deleted
        }

    @classmethod
    def from_dict(cls, data: dict) -> "EmailFlags":
        """Create from dictionary."""
        return cls(
            seen=data.get("seen", False),
            flagged=data.get("flagged", False),
            answered=data.get("answered", False),
            draft=data.get("draft", False),
            deleted=data.get("deleted", False)
        )

    @classmethod
    def from_imap_flags(cls, flags: tuple) -> "EmailFlags":
        """Create from IMAP flags tuple."""
        return cls(
            seen=b'\\Seen' in flags or '\\Seen' in flags,
            flagged=b'\\Flagged' in flags or '\\Flagged' in flags,
            answered=b'\\Answered' in flags or '\\Answered' in flags,
            draft=b'\\Draft' in flags or '\\Draft' in flags,
            deleted=b'\\Deleted' in flags or '\\Deleted' in flags
        )


@dataclass
class Email:
    """Represents an email message."""

    uid: int
    message_id: str
    subject: str
    from_addr: EmailAddress
    to_addrs: List[EmailAddress] = field(default_factory=list)
    cc_addrs: List[EmailAddress] = field(default_factory=list)
    bcc_addrs: List[EmailAddress] = field(default_factory=list)
    date: Optional[datetime] = None
    flags: EmailFlags = field(default_factory=EmailFlags)
    labels: List[str] = field(default_factory=list)
    body_text: str = ""
    body_html: str = ""
    headers: Dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "uid": self.uid,
            "message_id": self.message_id,
            "subject": self.subject,
            "from": self.from_addr.to_dict(),
            "to": [addr.to_dict() for addr in self.to_addrs],
            "cc": [addr.to_dict() for addr in self.cc_addrs],
            "bcc": [addr.to_dict() for addr in self.bcc_addrs],
            "date": self.date.isoformat() if self.date else None,
            "flags": self.flags.to_dict(),
            "labels": self.labels,
            "body_text": self.body_text,
            "body_html": self.body_html,
            "headers": self.headers
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Email":
        """Create from dictionary."""
        return cls(
            uid=data["uid"],
            message_id=data["message_id"],
            subject=data["subject"],
            from_addr=EmailAddress.from_dict(data["from"]),
            to_addrs=[EmailAddress.from_dict(addr) for addr in data.get("to", [])],
            cc_addrs=[EmailAddress.from_dict(addr) for addr in data.get("cc", [])],
            bcc_addrs=[EmailAddress.from_dict(addr) for addr in data.get("bcc", [])],
            date=datetime.fromisoformat(data["date"]) if data.get("date") else None,
            flags=EmailFlags.from_dict(data.get("flags", {})),
            labels=data.get("labels", []),
            body_text=data.get("body_text", ""),
            body_html=data.get("body_html", ""),
            headers=data.get("headers", {})
        )

    def get_summary(self) -> dict:
        """Get summary for index (subject, from, date, flags)."""
        return {
            "subject": self.subject,
            "from": self.from_addr.to_dict(),
            "date": self.date.isoformat() if self.date else None,
            "flags": self.flags.to_dict()
        }
