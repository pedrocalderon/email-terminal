"""Compose screen - create new email."""

from textual.screen import Screen
from textual.widgets import Input, TextArea, Button, Static
from textual.binding import Binding
from textual.app import ComposeResult
from textual.containers import Container, Horizontal, Vertical

from src.core.account import Account


class ComposeScreen(Screen):
    """Screen for composing new email."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel", show=True),
        Binding("ctrl+s", "send", "Send", show=True),
        Binding("ctrl+e", "edit_in_neovim", "Edit in Neovim", show=True),
    ]

    CSS = """
    ComposeScreen {
        layout: vertical;
    }

    #compose-container {
        height: 1fr;
        padding: 1;
    }

    .field-container {
        height: auto;
        margin-bottom: 1;
    }

    .field-label {
        width: 10;
        color: $primary;
        text-style: bold;
    }

    Input {
        width: 1fr;
    }

    TextArea {
        height: 1fr;
        min-height: 20;
    }

    #button-container {
        height: auto;
        margin-top: 1;
    }

    Button {
        margin-right: 1;
    }
    """

    def __init__(self, account: Account, reply_to=None, **kwargs):
        """Initialize compose screen.

        Args:
            account: Account to send from
            reply_to: Email to reply to (optional)
        """
        super().__init__(**kwargs)
        self.account = account
        self.reply_to = reply_to

    def compose(self) -> ComposeResult:
        """Compose screen widgets."""
        with Container(id="compose-container"):
            # To field
            with Horizontal(classes="field-container"):
                yield Static("To:", classes="field-label")
                yield Input(placeholder="recipient@example.com", id="to-input")

            # Cc field
            with Horizontal(classes="field-container"):
                yield Static("Cc:", classes="field-label")
                yield Input(placeholder="(optional)", id="cc-input")

            # Subject field
            with Horizontal(classes="field-container"):
                yield Static("Subject:", classes="field-label")
                yield Input(placeholder="Email subject", id="subject-input")

            # Body
            yield Static("Body:", classes="field-label")
            yield TextArea(id="body-textarea")

            # Buttons
            with Horizontal(id="button-container"):
                yield Button("Send (Ctrl+S)", variant="primary", id="send-button")
                yield Button("Edit in Neovim (Ctrl+E)", id="neovim-button")
                yield Button("Cancel (Esc)", id="cancel-button")

    def on_mount(self) -> None:
        """Called when screen is mounted."""
        # If replying, pre-fill fields
        if self.reply_to:
            self.prefill_reply()

        # Focus on To field
        self.query_one("#to-input", Input).focus()

    def prefill_reply(self):
        """Pre-fill fields for reply."""
        if not self.reply_to:
            return

        # Set To field
        to_input = self.query_one("#to-input", Input)
        to_input.value = self.reply_to.from_addr.email

        # Set Subject
        subject_input = self.query_one("#subject-input", Input)
        original_subject = self.reply_to.subject
        if not original_subject.startswith("Re: "):
            subject_input.value = f"Re: {original_subject}"
        else:
            subject_input.value = original_subject

        # Set Body with quote
        body_textarea = self.query_one("#body-textarea", TextArea)
        quoted_body = self.create_quoted_body()
        body_textarea.text = quoted_body

    def create_quoted_body(self) -> str:
        """Create quoted body for reply.

        Returns:
            Quoted body text
        """
        if not self.reply_to:
            return ""

        # Original message info
        from_addr = self.reply_to.from_addr
        date = self.reply_to.date.strftime("%Y-%m-%d %H:%M:%S") if self.reply_to.date else ""

        # Quote original body
        original_body = self.reply_to.body_text or ""
        quoted_lines = [f"> {line}" for line in original_body.split("\n")]

        # Build reply body
        reply_body = f"\n\n\nOn {date}, {from_addr} wrote:\n"
        reply_body += "\n".join(quoted_lines)

        return reply_body

    def action_cancel(self) -> None:
        """Cancel compose."""
        self.app.pop_screen()

    def action_send(self) -> None:
        """Send email."""
        # Get field values
        to = self.query_one("#to-input", Input).value
        cc = self.query_one("#cc-input", Input).value
        subject = self.query_one("#subject-input", Input).value
        body = self.query_one("#body-textarea", TextArea).text

        # Validate
        if not to:
            self.notify("To field is required", severity="error")
            return

        if not subject:
            self.notify("Subject field is required", severity="error")
            return

        # TODO: Actually send email
        self.notify(f"Send feature coming soon!\nTo: {to}\nSubject: {subject}")

    def action_edit_in_neovim(self) -> None:
        """Edit in Neovim."""
        self.notify("Neovim integration coming soon!")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press."""
        if event.button.id == "send-button":
            self.action_send()
        elif event.button.id == "neovim-button":
            self.action_edit_in_neovim()
        elif event.button.id == "cancel-button":
            self.action_cancel()
