"""Inbox screen - list of emails."""

from datetime import datetime
from typing import Dict, List

from textual.screen import Screen
from textual.widgets import DataTable, Static
from textual.binding import Binding
from textual.app import ComposeResult
from rich.text import Text

from src.core.account import Account
from src.core.mailbox import Mailbox
from src.cache.json_cache import CacheManager
from src.tui.screens.reader_screen import ReaderScreen


class InboxScreen(Screen):
    """Screen displaying list of emails."""

    BINDINGS = [
        Binding("j", "cursor_down", "Down", show=False),
        Binding("k", "cursor_up", "Up", show=False),
        Binding("g", "cursor_top", "Top", show=False),
        Binding("G", "cursor_bottom", "Bottom", show=False),
        Binding("enter", "open_email", "Open", show=True),
        Binding("space", "toggle_select", "Select", show=True),
        Binding("a", "archive", "Archive", show=True),
        Binding("d", "trash", "Delete", show=True),
        Binding("u", "mark_unread", "Unread", show=True),
        Binding("f", "toggle_flag", "Flag", show=True),
        Binding("escape", "back", "Back", show=True),
    ]

    CSS = """
    InboxScreen {
        layout: vertical;
    }

    #status-bar {
        height: 1;
        background: $panel;
        color: $text;
        padding: 0 1;
    }

    DataTable {
        height: 1fr;
    }
    """

    def __init__(
        self,
        account: Account,
        mailbox: Mailbox,
        cache_root: str = "cache",
        **kwargs
    ):
        """Initialize inbox screen.

        Args:
            account: Account to display
            mailbox: Mailbox to display
            cache_root: Cache root directory
        """
        super().__init__(**kwargs)
        self.account = account
        self.mailbox = mailbox
        self.cache = CacheManager(account.email, mailbox.cache_name, cache_root)
        self.selected_uids: set = set()
        self.email_list: List[tuple] = []

    def compose(self) -> ComposeResult:
        """Compose screen widgets."""
        yield Static(id="status-bar")
        yield DataTable(id="email-table", cursor_type="row")

    def on_mount(self) -> None:
        """Called when screen is mounted."""
        self.load_emails()
        self.update_status_bar()

    def load_emails(self):
        """Load emails from cache into table."""
        table = self.query_one(DataTable)

        # Clear existing data
        table.clear(columns=True)

        # Add columns
        table.add_column("", width=3)  # Selection indicator
        table.add_column("Flags", width=5)
        table.add_column("From", width=25)
        table.add_column("Subject", width=60)
        table.add_column("Date", width=12)

        # Load emails from cache index
        emails = self.cache.list_emails()

        # Sort by UID descending (newest first)
        sorted_emails = sorted(emails.items(), key=lambda x: x[0], reverse=True)

        # Add rows
        self.email_list = []
        for uid, summary in sorted_emails:
            # Parse data
            from_data = summary.get("from", {})
            from_name = from_data.get("name") or from_data.get("email", "Unknown")
            subject = summary.get("subject", "(no subject)")
            date_str = summary.get("date", "")
            flags = summary.get("flags", {})

            # Format date
            try:
                if date_str:
                    date = datetime.fromisoformat(date_str)
                    date_display = date.strftime("%b %d %H:%M")
                else:
                    date_display = ""
            except:
                date_display = ""

            # Flags display
            flag_str = ""
            if not flags.get("seen", False):
                flag_str += "N"  # New/Unread
            if flags.get("flagged", False):
                flag_str += "★"  # Starred
            if flags.get("answered", False):
                flag_str += "↩"  # Replied

            # Selection indicator
            select_str = "✓" if uid in self.selected_uids else " "

            # Truncate long strings
            from_display = from_name[:23] if len(from_name) > 23 else from_name
            subject_display = subject[:58] if len(subject) > 58 else subject

            # Add row with styling
            is_unread = not flags.get("seen", False)
            if is_unread:
                # Bold for unread
                from_display = Text(from_display, style="bold")
                subject_display = Text(subject_display, style="bold")

            table.add_row(
                select_str,
                flag_str,
                from_display,
                subject_display,
                date_display,
                key=str(uid)
            )

            self.email_list.append((uid, summary))

    def update_status_bar(self):
        """Update status bar with email count."""
        status = self.query_one("#status-bar", Static)
        total = len(self.email_list)
        selected = len(self.selected_uids)

        if selected > 0:
            status.update(
                f"{self.mailbox.display_name} | {total} emails | {selected} selected"
            )
        else:
            status.update(f"{self.mailbox.display_name} | {total} emails")

    def action_cursor_down(self) -> None:
        """Move cursor down."""
        table = self.query_one(DataTable)
        table.action_cursor_down()

    def action_cursor_up(self) -> None:
        """Move cursor up."""
        table = self.query_one(DataTable)
        table.action_cursor_up()

    def action_cursor_top(self) -> None:
        """Move cursor to top."""
        table = self.query_one(DataTable)
        table.action_scroll_home()

    def action_cursor_bottom(self) -> None:
        """Move cursor to bottom."""
        table = self.query_one(DataTable)
        table.action_scroll_end()

    def action_open_email(self) -> None:
        """Open selected email."""
        table = self.query_one(DataTable)
        if table.cursor_row is not None:
            row_key = table.get_row_at(table.cursor_row)
            if row_key:
                uid = int(table.get_row(row_key)[0])  # Get UID from row key
                # Actually get UID from key
                uid = int(row_key)
                self.open_email(uid)

    def open_email(self, uid: int):
        """Open email in reader screen.

        Args:
            uid: Email UID
        """
        # Load full email from cache
        email = self.cache.load_email(uid)
        if email:
            self.app.push_screen(ReaderScreen(
                email=email,
                cache=self.cache,
                account=self.account
            ))
        else:
            self.notify(f"Failed to load email {uid}", severity="error")

    def action_toggle_select(self) -> None:
        """Toggle selection of current email."""
        table = self.query_one(DataTable)
        if table.cursor_row is not None:
            row_key = table.get_row_at(table.cursor_row)
            if row_key:
                uid = int(row_key)
                if uid in self.selected_uids:
                    self.selected_uids.remove(uid)
                else:
                    self.selected_uids.add(uid)

                # Reload to update display
                self.load_emails()
                self.update_status_bar()

    def action_archive(self) -> None:
        """Archive selected emails."""
        if not self.selected_uids:
            self.notify("No emails selected", severity="warning")
            return

        self.notify(f"Archive feature coming soon! ({len(self.selected_uids)} selected)")

    def action_trash(self) -> None:
        """Delete selected emails."""
        if not self.selected_uids:
            self.notify("No emails selected", severity="warning")
            return

        self.notify(f"Delete feature coming soon! ({len(self.selected_uids)} selected)")

    def action_mark_unread(self) -> None:
        """Mark selected emails as unread."""
        if not self.selected_uids:
            self.notify("No emails selected", severity="warning")
            return

        self.notify(f"Mark unread feature coming soon! ({len(self.selected_uids)} selected)")

    def action_toggle_flag(self) -> None:
        """Toggle flag on selected emails."""
        if not self.selected_uids:
            self.notify("No emails selected", severity="warning")
            return

        self.notify(f"Flag feature coming soon! ({len(self.selected_uids)} selected)")

    def action_back(self) -> None:
        """Go back."""
        if self.selected_uids:
            # Clear selection
            self.selected_uids.clear()
            self.load_emails()
            self.update_status_bar()
        else:
            self.app.pop_screen()

    def refresh_emails(self):
        """Refresh email list."""
        self.load_emails()
        self.update_status_bar()
        self.notify("Refreshed")
