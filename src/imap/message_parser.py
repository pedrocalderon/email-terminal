"""IMAP message parser."""

from datetime import datetime
from typing import List, Optional
from imap_tools import MailMessage

from src.core.email_model import Email, EmailAddress, EmailFlags


def parse_address(addr) -> EmailAddress:
    """Parse email address from imap-tools format.

    Args:
        addr: Address object from imap-tools

    Returns:
        EmailAddress object
    """
    if hasattr(addr, 'email') and hasattr(addr, 'name'):
        return EmailAddress(email=addr.email, name=addr.name if addr.name else None)
    elif isinstance(addr, str):
        return EmailAddress(email=addr)
    else:
        return EmailAddress(email=str(addr))


def parse_address_list(addrs) -> List[EmailAddress]:
    """Parse list of email addresses.

    Args:
        addrs: List of addresses from imap-tools

    Returns:
        List of EmailAddress objects
    """
    if not addrs:
        return []
    return [parse_address(addr) for addr in addrs]


def parse_message(msg: MailMessage) -> Email:
    """Parse MailMessage into Email model.

    Args:
        msg: MailMessage from imap-tools

    Returns:
        Email object
    """
    # Parse addresses
    from_addr = parse_address(msg.from_) if msg.from_ else EmailAddress(email="unknown")
    to_addrs = parse_address_list(msg.to)
    cc_addrs = parse_address_list(msg.cc)
    bcc_addrs = parse_address_list(msg.bcc)

    # Parse flags
    flags = EmailFlags.from_imap_flags(msg.flags)

    # Get date
    date = msg.date if isinstance(msg.date, datetime) else None

    # Extract headers
    headers = {}
    if hasattr(msg, 'headers'):
        headers = dict(msg.headers)

    # Get message ID from headers
    message_id = None
    if headers:
        # Try various header formats
        message_id = headers.get('Message-ID') or headers.get('Message-Id') or headers.get('message-id')
    if not message_id:
        message_id = f"<{msg.uid}@local>"

    # Get Gmail labels if available
    labels = []
    if hasattr(msg, 'obj') and hasattr(msg.obj, 'get'):
        # Try to get X-GM-LABELS
        gmail_labels = msg.obj.get(b'X-GM-LABELS')
        if gmail_labels:
            labels = [label.decode() if isinstance(label, bytes) else label
                     for label in gmail_labels]

    # Create Email object
    return Email(
        uid=msg.uid,
        message_id=message_id,
        subject=msg.subject or "(no subject)",
        from_addr=from_addr,
        to_addrs=to_addrs,
        cc_addrs=cc_addrs,
        bcc_addrs=bcc_addrs,
        date=date,
        flags=flags,
        labels=labels,
        body_text=msg.text or "",
        body_html=msg.html or "",
        headers=headers
    )


def parse_message_headers_only(msg: MailMessage) -> dict:
    """Parse only headers for index (lightweight).

    Args:
        msg: MailMessage from imap-tools

    Returns:
        Dictionary with uid, subject, from, date, flags
    """
    from_addr = parse_address(msg.from_) if msg.from_ else EmailAddress(email="unknown")
    flags = EmailFlags.from_imap_flags(msg.flags)
    date = msg.date if isinstance(msg.date, datetime) else None

    return {
        "uid": msg.uid,
        "subject": msg.subject or "(no subject)",
        "from": from_addr.to_dict(),
        "date": date.isoformat() if date else None,
        "flags": flags.to_dict()
    }
