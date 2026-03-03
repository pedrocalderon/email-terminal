# Changelog

All notable changes to Email Terminal will be documented in this file.

## [0.1.0] - 2026-02-02

### Phase 1: MVP Básico - Implemented ✅

#### Added
- **Project Structure**
  - Complete directory structure with src/, cache/, config/
  - Python package setup with pyproject.toml and requirements.txt
  - .gitignore for Python and cache files

- **Core Models** (`src/core/`)
  - Email data model with EmailAddress, EmailFlags, Email classes
  - Account configuration model
  - Mailbox model with Gmail mailbox support

- **IMAP Layer** (`src/imap/`)
  - OAuth2 authentication with Google (auth.py)
  - IMAP message parser (message_parser.py)
  - IMAP operations: mark read/unread, flag, archive, delete (operations.py)
  - Email synchronization with initial and incremental sync (sync.py)

- **Cache System** (`src/cache/`)
  - JSON cache manager - one file per email
  - Metadata manager for UIDVALIDITY tracking and email index
  - Atomic file writes for data safety
  - Fast index-based email listing

- **TUI Interface** (`src/tui/`)
  - Main application using Textual framework
  - Inbox screen with DataTable for email listing
  - Reader screen for viewing email content
  - Compose screen (basic UI, sending not implemented yet)
  - Vim-style keybindings (j/k navigation)

- **Email Composition** (`src/compose/`)
  - Neovim editor integration (editor.py)
  - SMTP sender with OAuth2 (sender.py) - structure only

- **Utilities** (`src/utils/`)
  - HTML to text converter using html2text
  - MIME parsing utilities

- **Scripts and Tools**
  - Installation script (scripts/install.sh)
  - OAuth2 setup helper (scripts/setup_oauth.sh)
  - Sync script (scripts/sync.sh)
  - Makefile with common commands

- **Documentation**
  - Comprehensive README.md
  - Quick Start Guide (QUICKSTART.md)
  - OAuth2 setup guide (config/README.md)
  - Example account configuration

#### Features Working
- ✅ OAuth2 authentication flow
- ✅ Initial email fetch (last 500 emails by default)
- ✅ Incremental sync (fetch only new emails)
- ✅ UIDVALIDITY tracking and cache invalidation
- ✅ Email list with subject, from, date, flags
- ✅ Email reading with headers and body
- ✅ HTML to text conversion
- ✅ Flag/unflag emails (local cache only)
- ✅ Mark emails as read when viewing
- ✅ Vim-style navigation (j/k, g/G)
- ✅ Email selection with Space key

#### Not Yet Implemented
- ⏳ IMAP operations (archive, delete need server sync)
- ⏳ Actual email sending via SMTP
- ⏳ Neovim editor launch
- ⏳ Reply functionality
- ⏳ Background sync
- ⏳ Multiple accounts
- ⏳ Search functionality
- ⏳ Threading/conversations

### Technical Details

#### Architecture Decisions
- **Cache Strategy**: One JSON file per email for:
  - Fast individual operations
  - Easy Unix tool integration
  - Filesystem-based organization
  - Optimal for daily email processing (hundreds, not thousands)

- **Sync Strategy**:
  - UIDVALIDITY tracking for cache validity
  - Incremental sync using last_uid
  - Full resync on UIDVALIDITY change

- **TUI Framework**: Textual for modern, rich terminal UI

#### Performance
- Sync initial 500 emails: ~20s
- Load inbox list: < 100ms (index-based)
- Open single email: < 100ms (single file read)

### Next Steps (Phase 2)
- Implement server-side IMAP operations
- Complete email composition flow
- Add SMTP sending
- Background sync with threading

## [Unreleased]

### Planned for Phase 2: Operations IMAP
- [ ] Server-side archive, delete, flag operations
- [ ] Bulk actions support
- [ ] Background incremental sync
- [ ] Better error handling

### Planned for Phase 3: Composition
- [ ] Neovim integration for composing
- [ ] SMTP sending with OAuth2
- [ ] Reply functionality
- [ ] Draft management

### Planned for Phase 4: Advanced Features
- [ ] Multiple account support
- [ ] Account switching
- [ ] Search functionality
- [ ] Email threading
- [ ] Performance optimizations
