"""SMTP sender for sending emails."""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Optional

from src.core.account import Account
from src.imap.auth import OAuth2Authenticator


class EmailSender:
    """Handles sending emails via SMTP."""

    def __init__(self, account: Account):
        """Initialize email sender.

        Args:
            account: Account to send from
        """
        self.account = account
        self.authenticator = OAuth2Authenticator()

    def send_email(
        self,
        to_addrs: List[str],
        subject: str,
        body: str,
        cc_addrs: Optional[List[str]] = None,
        bcc_addrs: Optional[List[str]] = None,
        html_body: Optional[str] = None
    ) -> bool:
        """Send email via SMTP.

        Args:
            to_addrs: List of recipient addresses
            subject: Email subject
            body: Plain text body
            cc_addrs: CC addresses (optional)
            bcc_addrs: BCC addresses (optional)
            html_body: HTML body (optional)

        Returns:
            True if sent successfully
        """
        try:
            # Create message
            if html_body:
                msg = MIMEMultipart('alternative')
                msg.attach(MIMEText(body, 'plain'))
                msg.attach(MIMEText(html_body, 'html'))
            else:
                msg = MIMEText(body, 'plain')

            # Set headers
            msg['Subject'] = subject
            msg['From'] = self.account.email
            msg['To'] = ', '.join(to_addrs)

            if cc_addrs:
                msg['Cc'] = ', '.join(cc_addrs)

            # Get all recipients
            all_recipients = to_addrs.copy()
            if cc_addrs:
                all_recipients.extend(cc_addrs)
            if bcc_addrs:
                all_recipients.extend(bcc_addrs)

            # Get OAuth2 token
            access_token = self.authenticator.get_access_token(self.account.email)

            # Connect to SMTP server
            with smtplib.SMTP(self.account.smtp_server, self.account.smtp_port) as server:
                server.starttls()

                # Authenticate with OAuth2
                auth_string = f'user={self.account.email}\x01auth=Bearer {access_token}\x01\x01'
                server.docmd('AUTH', 'XOAUTH2 ' + auth_string.encode('utf-8').decode('ascii'))

                # Send email
                server.send_message(msg, to_addrs=all_recipients)

            print(f"✓ Email sent successfully to {', '.join(to_addrs)}")
            return True

        except Exception as e:
            print(f"✗ Failed to send email: {e}")
            return False


# CLI for testing
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 4:
        print("Usage: python -m src.compose.sender <from_email> <to_email> <subject> <body>")
        sys.exit(1)

    from_email = sys.argv[1]
    to_email = sys.argv[2]
    subject = sys.argv[3]
    body = sys.argv[4] if len(sys.argv) > 4 else "Test email"

    account = Account(email=from_email)
    sender = EmailSender(account)
    sender.send_email([to_email], subject, body)
