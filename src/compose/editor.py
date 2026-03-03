"""Neovim editor integration for composing emails."""

import subprocess
import tempfile
from pathlib import Path
from typing import Optional


class NeoVimEditor:
    """Handles email composition in Neovim."""

    def __init__(self, editor_command: str = "nvim"):
        """Initialize Neovim editor.

        Args:
            editor_command: Command to launch editor (default: nvim)
        """
        self.editor_command = editor_command

    def edit_message(self, initial_content: str = "") -> Optional[str]:
        """Edit message in Neovim.

        Args:
            initial_content: Initial content to populate editor

        Returns:
            Edited content or None if cancelled
        """
        # Create temporary file
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.eml',
            delete=False,
            encoding='utf-8'
        ) as tmp_file:
            tmp_file.write(initial_content)
            tmp_path = Path(tmp_file.name)

        try:
            # Launch Neovim
            result = subprocess.run(
                [self.editor_command, str(tmp_path)],
                check=True
            )

            # Read edited content
            if result.returncode == 0:
                with open(tmp_path, 'r', encoding='utf-8') as f:
                    edited_content = f.read()
                return edited_content
            else:
                return None

        except subprocess.CalledProcessError as e:
            print(f"Editor exited with error: {e}")
            return None
        except FileNotFoundError:
            print(f"Editor not found: {self.editor_command}")
            print("Make sure Neovim is installed and in your PATH")
            return None
        finally:
            # Clean up temporary file
            if tmp_path.exists():
                tmp_path.unlink()

    def compose_new_message(self, to: str = "", subject: str = "") -> Optional[str]:
        """Compose new message with template.

        Args:
            to: To address
            subject: Email subject

        Returns:
            Composed message or None if cancelled
        """
        template = f"""To: {to}
Subject: {subject}

Write your message below this line:
---

"""
        return self.edit_message(template)

    def compose_reply(self, original_from: str, original_subject: str,
                     original_date: str, original_body: str) -> Optional[str]:
        """Compose reply with quoted original message.

        Args:
            original_from: Original sender
            original_subject: Original subject
            original_date: Original date
            original_body: Original message body

        Returns:
            Composed reply or None if cancelled
        """
        # Add "Re:" prefix if not present
        if not original_subject.startswith("Re: "):
            subject = f"Re: {original_subject}"
        else:
            subject = original_subject

        # Quote original message
        quoted_lines = [f"> {line}" for line in original_body.split("\n")]
        quoted_body = "\n".join(quoted_lines)

        template = f"""To: {original_from}
Subject: {subject}

Write your reply below this line:
---



On {original_date}, {original_from} wrote:
{quoted_body}
"""
        return self.edit_message(template)

    def parse_message(self, content: str) -> dict:
        """Parse message content into headers and body.

        Args:
            content: Message content from editor

        Returns:
            Dictionary with 'to', 'subject', 'body'
        """
        lines = content.split('\n')
        headers = {}
        body_start = 0

        # Parse headers
        for i, line in enumerate(lines):
            if line.startswith('To: '):
                headers['to'] = line[4:].strip()
            elif line.startswith('Subject: '):
                headers['subject'] = line[9:].strip()
            elif line.startswith('Cc: '):
                headers['cc'] = line[4:].strip()
            elif line.startswith('Bcc: '):
                headers['bcc'] = line[5:].strip()
            elif line.strip() == '---':
                body_start = i + 1
                break

        # Extract body
        if body_start > 0:
            body = '\n'.join(lines[body_start:]).strip()
        else:
            body = content

        return {
            'to': headers.get('to', ''),
            'cc': headers.get('cc', ''),
            'bcc': headers.get('bcc', ''),
            'subject': headers.get('subject', ''),
            'body': body
        }


# Global editor instance
_editor = NeoVimEditor()


def edit_in_neovim(initial_content: str = "") -> Optional[str]:
    """Edit content in Neovim (convenience function).

    Args:
        initial_content: Initial content

    Returns:
        Edited content or None
    """
    return _editor.edit_message(initial_content)


def compose_in_neovim(to: str = "", subject: str = "") -> Optional[dict]:
    """Compose email in Neovim (convenience function).

    Args:
        to: To address
        subject: Subject

    Returns:
        Parsed message dict or None
    """
    content = _editor.compose_new_message(to, subject)
    if content:
        return _editor.parse_message(content)
    return None


# CLI for testing
if __name__ == "__main__":
    editor = NeoVimEditor()
    result = editor.compose_new_message("test@example.com", "Test Subject")
    if result:
        print("Composed message:")
        print(result)
        print("\nParsed:")
        print(editor.parse_message(result))
