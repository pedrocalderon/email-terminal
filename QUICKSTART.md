# Quick Start Guide

Get started with Email Terminal in 5 minutes!

## Prerequisites

- Python 3.9 or higher
- Neovim (optional, for composing emails)
- Gmail account
- Google Cloud project with Gmail API enabled

## Installation

1. **Clone and install**

```bash
cd email-terminal
python -m venv venv
source venv/bin/activate  # On Linux/Mac
pip install -r requirements.txt
```

Or use the install script:

```bash
./scripts/install.sh
```

2. **Set up Google OAuth2**

Follow the guide in `config/README.md` to:
- Create a Google Cloud project
- Enable Gmail API
- Download `client_secret.json` to the `config/` directory

Quick help:
```bash
./scripts/setup_oauth.sh
```

## First Run

1. **Authenticate**

```bash
python -m src.main your.email@gmail.com --auth
```

This will open your browser to authorize the app.

2. **Sync emails**

```bash
python -m src.main your.email@gmail.com --sync
```

This will download your recent emails (default: last 500).

3. **Launch the TUI**

```bash
python -m src.main your.email@gmail.com
```

## Basic Usage

### Inbox View

- `j/k` - Navigate down/up
- `Enter` - Open email
- `Space` - Select email
- `c` - Compose new email
- `q` - Quit

### Reading Email

- `q/Esc` - Back to inbox
- `r` - Reply (coming soon)
- `a` - Archive (coming soon)
- `d` - Delete (coming soon)
- `f` - Toggle flag/star
- `j/k` - Scroll down/up

### Composing Email

- `Ctrl+E` - Edit in Neovim (coming soon)
- `Ctrl+S` - Send email (coming soon)
- `Esc` - Cancel

## Command Line Options

### Sync emails

```bash
# Incremental sync (only new emails)
python -m src.main your@email.com --sync

# Full sync (re-download everything)
python -m src.main your@email.com --sync --full --limit 1000

# Sync only (don't start TUI)
python -m src.main your@email.com --sync-only
```

### Using Makefile

```bash
# Authenticate
make auth EMAIL=your@email.com

# Sync
make sync EMAIL=your@email.com

# Run
make run EMAIL=your@email.com

# Clean cache
make clean
```

## Cache Structure

Emails are stored as individual JSON files:

```
cache/
└── your_at_email_com/
    └── inbox/
        ├── metadata.json    # Index and sync info
        ├── 12345.json       # Individual emails
        ├── 12346.json
        └── ...
```

### Unix Tools Integration

```bash
# Search emails
grep -r "meeting" cache/your_at_email_com/inbox/

# Count unread emails
grep -l '"seen": false' cache/*/inbox/*.json | wc -l

# List recent emails
ls -lt cache/*/inbox/*.json | head -10

# View email
cat cache/your_at_email_com/inbox/12345.json | jq .
```

## Troubleshooting

### "Client secret file not found"

Make sure you have `config/client_secret.json` downloaded from Google Cloud Console.

### "Authentication failed"

- Make sure your email is added as a test user in the OAuth consent screen
- Try deleting credentials and re-authenticating:
  ```bash
  python -m src.main your@email.com --auth
  ```

### "No emails showing"

- Make sure you synced first:
  ```bash
  python -m src.main your@email.com --sync
  ```

### Connection errors

- Check your internet connection
- Make sure Gmail API is enabled in Google Cloud Console
- Check if your OAuth2 token has expired (re-authenticate)

## What's Working (Phase 1 - MVP)

✅ OAuth2 authentication
✅ Email synchronization (initial + incremental)
✅ Cache system (one JSON file per email)
✅ TUI inbox view
✅ TUI email reader
✅ Basic keybindings (j/k navigation, etc)
✅ Flag/star emails

## Coming Soon (Phase 2+)

⏳ IMAP operations (archive, delete, mark unread)
⏳ Neovim integration for composing
⏳ Email sending (SMTP)
⏳ Reply functionality
⏳ Multiple accounts
⏳ Background sync
⏳ Search

## Next Steps

- Read the full [README.md](README.md) for detailed information
- See [config/README.md](config/README.md) for OAuth2 setup details
- Check the [plan document](plan.md) for development roadmap

## Getting Help

- Check [README.md](README.md) for detailed documentation
- See [config/README.md](config/README.md) for OAuth2 setup
- Run `python -m src.main --help` for CLI options

Enjoy using Email Terminal! 📧
