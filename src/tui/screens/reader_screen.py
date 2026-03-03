"""Reader screen - display email content."""

from textual.screen import Screen
from textual.widgets import Static, RichLog
from textual.binding import Binding
from textual.app import ComposeResult
from textual.containers import Container, VerticalScroll
from rich.text import Text
from rich.panel import Panel

from src.core.email_model import Email
from src.core.account import Account
from src.cache.json_cache import CacheManager
from src.utils.html_to_text import get_email_body_text


class ReaderScreen(Screen):
    """Screen for reading email content."""

    BINDINGS = [
        Binding("q", "back", "Back", show=True),
        Binding("escape", "back", "Back", show=False),
        Binding("r", "reply", "Reply", show=True),
        Binding("a", "archive", "Archive", show=True),
        Binding("d", "trash", "Delete", show=True),
        Binding("f", "toggle_flag", "Flag", show=True),
        Binding("j", "scroll_down", "Down", show=False),
        Binding("k", "scroll_up", "Up", show=False),
    ]

    CSS = """
    ReaderScreen {
        layout: vertical;
    }

    #header-container {
        height: auto;
        background: $panel;
        padding: 1;
        border-bottom: solid $primary;
    }

    #body-container {
        height: 1fr;
        padding: 1;
    }

    .header-line {
        color: $text;
        margin-bottom: 1;
    }

    .header-label {
        color: $primary;
        text-style: bold;
    }
    """

    def __init__(
        self,
        email: Email,
        cache: CacheManager,
        account: Account,
        **kwargs
    ):
        """Initialize reader screen.

        Args:
            email: Email to display
            cache: Cache manager
            account: Account
        """
        super().__init__(**kwargs)
        self.email = email
        self.cache = cache
        self.account = account

    def compose(self) -> ComposeResult:
        """Compose screen widgets."""
        with Container(id="header-container"):
            yield Static(id="headers")

        with VerticalScroll(id="body-container"):
            yield Static(id="body")

    def on_mount(self) -> None:
        """Called when screen is mounted."""
        self.render_email()

        # Mark as read
        if not self.email.flags.seen:
            self.email.flags.seen = True
            self.cache.update_flags(self.email.uid, self.email.flags.to_dict())

    def render_email(self):
        """Render email content."""
        # Render headers
        headers_widget = self.query_one("#headers", Static)
        headers_text = self.render_headers()
        headers_widget.update(headers_text)

        # Render body
        body_widget = self.query_one("#body", Static)
        body_text = self.render_body()
        body_widget.update(body_text)

    def render_headers(self) -> Text:
        """Render email headers.

        Returns:
            Rich Text with headers
        """
        text = Text()

        # Subject
        text.append("Subject: ", style="bold cyan")
        text.append(f"{self.email.subject}\n", style="bold white")

        # From
        text.append("From: ", style="bold cyan")
        text.append(f"{self.email.from_addr}\n")

        # To
        if self.email.to_addrs:
            text.append("To: ", style="bold cyan")
            to_list = ", ".join(str(addr) for addr in self.email.to_addrs)
            text.append(f"{to_list}\n")

        # Cc
        if self.email.cc_addrs:
            text.append("Cc: ", style="bold cyan")
            cc_list = ", ".join(str(addr) for addr in self.email.cc_addrs)
            text.append(f"{cc_list}\n")

        # Date
        if self.email.date:
            text.append("Date: ", style="bold cyan")
            date_str = self.email.date.strftime("%Y-%m-%d %H:%M:%S")
            text.append(f"{date_str}\n")

        # Flags
        flags = []
        if self.email.flags.flagged:
            flags.append("★ Starred")
        if self.email.flags.answered:
            flags.append("↩ Replied")
        if flags:
            text.append("Flags: ", style="bold cyan")
            text.append(f"{', '.join(flags)}\n")

        return text

    def render_body(self) -> str:
        """Render email body.

        Returns:
            Body text
        """
        # Get plain text body (prefer text, fallback to HTML)
        body = get_email_body_text(self.email.body_text, self.email.body_html)

        if not body or not body.strip():
            return "(empty message)"

        return body

    def action_back(self) -> None:
        """Go back to inbox."""
        self.app.pop_screen()

    def action_reply(self) -> None:
        """Reply to email."""
        self.notify("Reply feature coming soon!")

    def action_archive(self) -> None:
        """Archive this email."""
        self.notify("Archive feature coming soon!")

    def action_trash(self) -> None:
        """Delete this email."""
        self.notify("Delete feature coming soon!")

    def action_toggle_flag(self) -> None:
        """Toggle flag on this email."""
        self.email.flags.flagged = not self.email.flags.flagged
        self.cache.update_flags(self.email.uid, self.email.flags.to_dict())
        self.render_email()
        status = "Flagged" if self.email.flags.flagged else "Unflagged"
        self.notify(f"{status} email")

    def action_scroll_down(self) -> None:
        """Scroll down."""
        body_scroll = self.query_one("#body-container", VerticalScroll)
        body_scroll.scroll_down()

    def action_scroll_up(self) -> None:
        """Scroll up."""
        body_scroll = self.query_one("#body-container", VerticalScroll)
        body_scroll.scroll_up()
