"""HTML to text conversion utilities."""

import html2text
from typing import Optional


class HtmlToTextConverter:
    """Convert HTML email bodies to plain text."""

    def __init__(self):
        """Initialize HTML to text converter."""
        self.converter = html2text.HTML2Text()
        self.converter.ignore_links = False
        self.converter.ignore_images = False
        self.converter.ignore_emphasis = False
        self.converter.body_width = 80
        self.converter.unicode_snob = True

    def convert(self, html: str) -> str:
        """Convert HTML to plain text.

        Args:
            html: HTML string

        Returns:
            Plain text string
        """
        if not html:
            return ""

        try:
            return self.converter.handle(html)
        except Exception as e:
            print(f"Error converting HTML to text: {e}")
            return html

    def convert_email_body(self, body_text: str, body_html: str) -> str:
        """Convert email body to text (prefer text, fallback to HTML).

        Args:
            body_text: Plain text body
            body_html: HTML body

        Returns:
            Plain text string
        """
        # Prefer plain text
        if body_text and body_text.strip():
            return body_text

        # Fallback to HTML conversion
        if body_html and body_html.strip():
            return self.convert(body_html)

        return "(empty message)"


# Global converter instance
_converter = HtmlToTextConverter()


def html_to_text(html: str) -> str:
    """Convert HTML to text (convenience function).

    Args:
        html: HTML string

    Returns:
        Plain text string
    """
    return _converter.convert(html)


def get_email_body_text(body_text: str, body_html: str) -> str:
    """Get plain text email body (convenience function).

    Args:
        body_text: Plain text body
        body_html: HTML body

    Returns:
        Plain text string
    """
    return _converter.convert_email_body(body_text, body_html)
