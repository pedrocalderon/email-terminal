"""Main TUI application using Textual."""

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.widgets import Header, Footer
from textual.screen import Screen

from src.core.account import Account
from src.core.mailbox import Mailbox, GMAIL_MAILBOXES
from src.tui.screens.inbox_screen import InboxScreen
from src.tui.screens.compose_screen import ComposeScreen
from src.cache.json_cache import CacheManager


class EmailTerminalApp(App):
    """Email Terminal TUI Application."""

    CSS = """
    Screen {
        background: $surface;
    }

    Header {
        background: $primary;
        color: $text;
    }

    Footer {
        background: $panel;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit", priority=True),
        Binding("c", "compose", "Compose", show=True),
        Binding("s", "sync", "Sync", show=True),
        Binding("r", "refresh", "Refresh", show=False),
    ]

    def __init__(
        self,
        account: Account,
        mailbox: Mailbox = None,
        cache_root: str = "cache",
        **kwargs
    ):
        """Initialize email terminal app.

        Args:
            account: Account to use
            mailbox: Mailbox to display (default: INBOX)
            cache_root: Cache root directory
        """
        super().__init__(**kwargs)
        self.account = account
        self.mailbox = mailbox or Mailbox(name="INBOX", display_name="Inbox")
        self.cache_root = cache_root

        # Title
        self.title = f"Email Terminal - {account.email}"
        self.sub_title = mailbox.display_name if mailbox else "Inbox"

    def on_mount(self) -> None:
        """Called when app is mounted."""
        # Push inbox screen
        self.push_screen(InboxScreen(
            account=self.account,
            mailbox=self.mailbox,
            cache_root=self.cache_root
        ))

    def compose(self) -> ComposeResult:
        """Compose app widgets."""
        yield Header()
        yield Footer()

    def action_quit(self) -> None:
        """Quit the application."""
        self.exit()

    def action_compose(self) -> None:
        """Compose new email."""
        self.push_screen(ComposeScreen(account=self.account))

    def action_sync(self) -> None:
        """Trigger email sync."""
        self.notify("Starting sync...")
        # TODO: Trigger background sync

    def action_refresh(self) -> None:
        """Refresh current screen."""
        if hasattr(self.screen, 'refresh_emails'):
            self.screen.refresh_emails()
        self.notify("Refreshed")


def run_app(account_email: str, cache_root: str = "cache"):
    """Run the email terminal app.

    Args:
        account_email: Email address of account
        cache_root: Cache root directory
    """
    # Create account
    account = Account(email=account_email)

    # Create and run app
    app = EmailTerminalApp(
        account=account,
        cache_root=cache_root
    )
    app.run()


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python -m src.tui.app <email>")
        sys.exit(1)

    email = sys.argv[1]
    run_app(email)
