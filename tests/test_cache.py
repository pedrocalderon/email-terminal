"""Tests for cache system."""

import pytest
import tempfile
import shutil
from pathlib import Path

from src.cache.json_cache import CacheManager
from src.core.email_model import Email, EmailAddress


@pytest.fixture
def temp_cache_dir():
    """Create temporary cache directory."""
    cache_dir = tempfile.mkdtemp()
    yield cache_dir
    shutil.rmtree(cache_dir)


@pytest.fixture
def sample_email():
    """Create sample email."""
    return Email(
        uid=12345,
        message_id="<test@example.com>",
        subject="Test Subject",
        from_addr=EmailAddress(email="sender@example.com", name="Sender"),
        to_addrs=[EmailAddress(email="recipient@example.com")],
        body_text="Test body"
    )


def test_cache_manager_creation(temp_cache_dir):
    """Test creating cache manager."""
    cache = CacheManager("test@example.com", "inbox", temp_cache_dir)
    assert cache.cache_dir.exists()
    assert cache.metadata.metadata_file.exists()


def test_save_and_load_email(temp_cache_dir, sample_email):
    """Test saving and loading email."""
    cache = CacheManager("test@example.com", "inbox", temp_cache_dir)

    # Save
    cache.save_email(sample_email)

    # Check file exists
    email_file = cache.cache_dir / "12345.json"
    assert email_file.exists()

    # Load
    loaded = cache.load_email(12345)
    assert loaded is not None
    assert loaded.uid == sample_email.uid
    assert loaded.subject == sample_email.subject
    assert loaded.body_text == sample_email.body_text


def test_list_emails(temp_cache_dir, sample_email):
    """Test listing emails."""
    cache = CacheManager("test@example.com", "inbox", temp_cache_dir)

    # Save multiple emails
    cache.save_email(sample_email)

    email2 = Email(
        uid=12346,
        message_id="<test2@example.com>",
        subject="Test Subject 2",
        from_addr=EmailAddress(email="sender2@example.com"),
        body_text="Test body 2"
    )
    cache.save_email(email2)

    # List
    emails = cache.list_emails()
    assert len(emails) == 2
    assert 12345 in emails
    assert 12346 in emails


def test_delete_email(temp_cache_dir, sample_email):
    """Test deleting email."""
    cache = CacheManager("test@example.com", "inbox", temp_cache_dir)

    # Save
    cache.save_email(sample_email)
    assert cache.has_email(12345)

    # Delete
    cache.delete_email(12345)
    assert not cache.has_email(12345)

    # File should be gone
    email_file = cache.cache_dir / "12345.json"
    assert not email_file.exists()


def test_update_flags(temp_cache_dir, sample_email):
    """Test updating email flags."""
    cache = CacheManager("test@example.com", "inbox", temp_cache_dir)

    # Save
    cache.save_email(sample_email)

    # Update flags
    new_flags = {"seen": True, "flagged": True, "answered": False, "draft": False, "deleted": False}
    cache.update_flags(12345, new_flags)

    # Load and check
    loaded = cache.load_email(12345)
    assert loaded.flags.seen is True
    assert loaded.flags.flagged is True
