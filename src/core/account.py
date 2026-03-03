"""Account configuration models."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Account:
    """Represents an email account."""

    email: str
    name: Optional[str] = None
    imap_server: str = "imap.gmail.com"
    imap_port: int = 993
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    use_oauth2: bool = True

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "email": self.email,
            "name": self.name,
            "imap_server": self.imap_server,
            "imap_port": self.imap_port,
            "smtp_server": self.smtp_server,
            "smtp_port": self.smtp_port,
            "use_oauth2": self.use_oauth2
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Account":
        """Create from dictionary."""
        return cls(
            email=data["email"],
            name=data.get("name"),
            imap_server=data.get("imap_server", "imap.gmail.com"),
            imap_port=data.get("imap_port", 993),
            smtp_server=data.get("smtp_server", "smtp.gmail.com"),
            smtp_port=data.get("smtp_port", 587),
            use_oauth2=data.get("use_oauth2", True)
        )

    @property
    def cache_dir_name(self) -> str:
        """Get sanitized cache directory name."""
        return self.email.replace("@", "_at_").replace(".", "_")
