"""Tests for email data models."""

import pytest
from datetime import datetime

from src.core.email_model import Email, EmailAddress, EmailFlags


def test_email_address_creation():
    """Test creating email address."""
    addr = EmailAddress(email="test@example.com", name="Test User")
    assert addr.email == "test@example.com"
    assert addr.name == "Test User"
    assert str(addr) == '"Test User" <test@example.com>'


def test_email_address_no_name():
    """Test email address without name."""
    addr = EmailAddress(email="test@example.com")
    assert addr.email == "test@example.com"
    assert addr.name is None
    assert str(addr) == "test@example.com"


def test_email_address_to_dict():
    """Test email address serialization."""
    addr = EmailAddress(email="test@example.com", name="Test User")
    data = addr.to_dict()
    assert data == {"email": "test@example.com", "name": "Test User"}


def test_email_address_from_dict():
    """Test email address deserialization."""
    data = {"email": "test@example.com", "name": "Test User"}
    addr = EmailAddress.from_dict(data)
    assert addr.email == "test@example.com"
    assert addr.name == "Test User"


def test_email_flags_default():
    """Test default email flags."""
    flags = EmailFlags()
    assert flags.seen is False
    assert flags.flagged is False
    assert flags.answered is False
    assert flags.draft is False


def test_email_flags_from_imap():
    """Test parsing IMAP flags."""
    imap_flags = (b'\\Seen', b'\\Flagged')
    flags = EmailFlags.from_imap_flags(imap_flags)
    assert flags.seen is True
    assert flags.flagged is True
    assert flags.answered is False


def test_email_creation():
    """Test creating email."""
    from_addr = EmailAddress(email="sender@example.com", name="Sender")
    to_addr = EmailAddress(email="recipient@example.com", name="Recipient")

    email = Email(
        uid=12345,
        message_id="<test@example.com>",
        subject="Test Subject",
        from_addr=from_addr,
        to_addrs=[to_addr],
        date=datetime(2026, 2, 2, 10, 30, 0)
    )

    assert email.uid == 12345
    assert email.subject == "Test Subject"
    assert email.from_addr.email == "sender@example.com"
    assert len(email.to_addrs) == 1
    assert email.to_addrs[0].email == "recipient@example.com"


def test_email_serialization():
    """Test email to/from dict."""
    from_addr = EmailAddress(email="sender@example.com", name="Sender")
    email = Email(
        uid=12345,
        message_id="<test@example.com>",
        subject="Test Subject",
        from_addr=from_addr,
        body_text="Test body"
    )

    # Serialize
    data = email.to_dict()
    assert data["uid"] == 12345
    assert data["subject"] == "Test Subject"
    assert data["body_text"] == "Test body"

    # Deserialize
    email2 = Email.from_dict(data)
    assert email2.uid == email.uid
    assert email2.subject == email.subject
    assert email2.body_text == email.body_text
