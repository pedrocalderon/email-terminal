"""MIME parsing utilities."""

from email import message_from_string
from email.message import EmailMessage
from typing import Tuple, List


def parse_email_content(content: str) -> Tuple[dict, str]:
    """Parse email content (headers + body).

    Args:
        content: Email content as string

    Returns:
        Tuple of (headers dict, body text)
    """
    try:
        msg = message_from_string(content)

        # Extract headers
        headers = {
            'To': msg.get('To', ''),
            'Cc': msg.get('Cc', ''),
            'Bcc': msg.get('Bcc', ''),
            'Subject': msg.get('Subject', ''),
            'From': msg.get('From', ''),
            'Reply-To': msg.get('Reply-To', ''),
        }

        # Extract body
        body = ""
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    body = part.get_payload(decode=True).decode()
                    break
        else:
            body = msg.get_payload(decode=True).decode()

        return headers, body

    except Exception as e:
        print(f"Error parsing email content: {e}")
        return {}, content


def extract_addresses(header_value: str) -> List[str]:
    """Extract email addresses from header.

    Args:
        header_value: Header value (e.g., "John <john@example.com>, jane@example.com")

    Returns:
        List of email addresses
    """
    if not header_value:
        return []

    # Simple extraction (can be improved with email.utils.parseaddr)
    import re
    pattern = r'[\w\.-]+@[\w\.-]+'
    return re.findall(pattern, header_value)


def format_address_header(addresses: List[str]) -> str:
    """Format list of addresses for email header.

    Args:
        addresses: List of email addresses

    Returns:
        Formatted header value
    """
    return ', '.join(addresses)
