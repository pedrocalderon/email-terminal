# Email Terminal

A terminal-based email client inspired by NeoMutt, focused on Gmail with offline sync and Neovim integration.

## Features

- Gmail OAuth2 authentication
- Offline email synchronization (one JSON file per email)
- Terminal UI using Textual framework
- Neovim integration for composing emails
- IMAP operations (archive, delete, flag, mark read/unread)
- Multiple account support

## Installation

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Linux/Mac
# or
venv\Scripts\activate  # On Windows
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up Google OAuth2:
   - Go to Google Cloud Console
   - Create a new project
   - Enable Gmail API
   - Create OAuth2 credentials (Desktop application)
   - Download credentials and save as `config/client_secret.json`

## Usage

Run the application:
```bash
python -m src.main
```

### Keybindings

**Inbox view:**
- `j/k` - Navigate down/up
- `Enter` - Open email
- `Space` - Toggle selection
- `a` - Archive selected emails
- `d` - Delete selected emails
- `u` - Mark as unread
- `f` - Toggle flag
- `c` - Compose new email
- `q` - Quit

**Reader view:**
- `q` - Back to inbox
- `r` - Reply
- `a` - Archive
- `d` - Delete

**Compose view:**
- `Ctrl+E` - Edit in Neovim
- `Ctrl+S` - Send email
- `Esc` - Cancel

## Architecture

### Cache Structure

Emails are stored as individual JSON files:

```
cache/
└── [account]/
    ├── inbox/
    │   ├── metadata.json     # Index and sync metadata
    │   ├── 12345.json        # Email UID 12345
    │   └── 12346.json        # Email UID 12346
    ├── sent/
    └── drafts/
```

This architecture allows:
- Fast individual email operations
- Easy integration with Unix tools (grep, find, rm)
- Efficient sync for daily email processing
- Filesystem-based organization

### Project Structure

```
email-terminal/
├── src/
│   ├── core/          # Data models
│   ├── imap/          # IMAP connection and sync
│   ├── cache/         # Local cache management
│   ├── tui/           # Terminal UI
│   ├── compose/       # Email composition
│   └── utils/         # Utilities
├── cache/             # Cached emails
└── config/            # Configuration files
```

## Development

### Running tests

```bash
pytest
```

### Code formatting

```bash
black src/
```

### Type checking

```bash
mypy src/
```

## Unix Tools Integration

With individual JSON files, you can use standard Unix tools:

```bash
# Search emails
grep -r "meeting" cache/account@gmail.com/inbox/

# Count unread emails
grep -l '"seen": false' cache/account@gmail.com/inbox/*.json | wc -l

# List recent emails
ls -lt cache/account@gmail.com/inbox/*.json | head -10

# Export email body
cat cache/account@gmail.com/inbox/12345.json | jq .body_text
```

## License

MIT
