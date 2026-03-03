# TODO List

## Phase 1: MVP Básico ✅ COMPLETED

- [x] Setup do Projeto
- [x] Modelos de Dados
- [x] Autenticação OAuth2
- [x] Cache JSON (one file per email)
- [x] Sincronização Inicial
- [x] TUI - Lista de emails
- [x] TUI - Visualização de email
- [x] Entry point (main.py)

## Phase 2: Operações IMAP 🚧 IN PROGRESS

### High Priority

- [ ] **Server-side IMAP Operations**
  - [ ] Connect operations.py with InboxScreen actions
  - [ ] Implement archive action (move to All Mail)
  - [ ] Implement trash action (move to Trash)
  - [ ] Implement mark read/unread with server sync
  - [ ] Implement flag/unflag with server sync
  - [ ] Update cache after each operation

- [ ] **Bulk Actions**
  - [ ] Apply operations to multiple selected emails
  - [ ] Progress indicator for bulk operations
  - [ ] Error handling for partial failures

- [ ] **Incremental Sync Improvements**
  - [ ] Detect and handle deleted emails
  - [ ] Better error recovery
  - [ ] Progress indicators

### Medium Priority

- [ ] **Background Sync**
  - [ ] Threading for non-blocking sync
  - [ ] Auto-sync on app startup
  - [ ] Manual sync trigger (key binding)
  - [ ] Sync status indicator

- [ ] **Error Handling**
  - [ ] Connection error handling
  - [ ] Token expiration handling
  - [ ] UIDVALIDITY change handling
  - [ ] User-friendly error messages

## Phase 3: Composição e Envio 📝 PLANNED

### High Priority

- [ ] **Neovim Integration**
  - [ ] Launch Neovim from compose screen
  - [ ] Parse edited content (headers + body)
  - [ ] Handle Neovim errors/cancellation

- [ ] **Email Sending**
  - [ ] Complete SMTP sender implementation
  - [ ] Test OAuth2 with SMTP
  - [ ] Validate email addresses
  - [ ] Confirmation before sending

- [ ] **Reply Functionality**
  - [ ] Reply action in reader screen
  - [ ] Quote original message
  - [ ] Pre-fill To and Subject
  - [ ] Reply-all option

### Medium Priority

- [ ] **Draft Management**
  - [ ] Save drafts locally
  - [ ] List drafts
  - [ ] Continue editing drafts
  - [ ] Delete drafts

- [ ] **Attachments** (Future)
  - [ ] View attachments list
  - [ ] Download attachments
  - [ ] Add attachments to compose

## Phase 4: Múltiplas Contas e Extras ⭐ FUTURE

### Features

- [ ] **Multiple Accounts**
  - [ ] Load accounts from config/accounts.json
  - [ ] Account switcher in TUI
  - [ ] Parallel sync for multiple accounts
  - [ ] Per-account cache management

- [ ] **Search**
  - [ ] Basic text search in cached emails
  - [ ] Filter by sender, subject, date
  - [ ] Search results view
  - [ ] Integration with ripgrep for fast search

- [ ] **Performance**
  - [ ] Optimize metadata index
  - [ ] Cache size management
  - [ ] Lazy loading improvements
  - [ ] Memory usage optimization

- [ ] **Nice to Have**
  - [ ] Spam reporting
  - [ ] Unsubscribe detection
  - [ ] Email threading/conversations
  - [ ] Keyboard shortcuts customization
  - [ ] Color themes

## Bug Fixes & Improvements

### Current Issues

- [ ] InboxScreen: Fix row key extraction for opening emails
- [ ] ReaderScreen: Better HTML to text conversion
- [ ] Sync: Handle very large mailboxes (>10k emails)
- [ ] Cache: Handle malformed JSON gracefully

### Code Quality

- [ ] Add unit tests
  - [ ] Test email parsing
  - [ ] Test cache operations
  - [ ] Test sync logic
- [ ] Add integration tests
  - [ ] Test OAuth2 flow (mocked)
  - [ ] Test IMAP operations (mocked)
- [ ] Type hints improvements
- [ ] Better logging
- [ ] Configuration validation

### Documentation

- [ ] Add API documentation (docstrings)
- [ ] Add architecture diagrams
- [ ] Add troubleshooting guide
- [ ] Add contribution guide
- [ ] Add video demo/screenshots

## Technical Debt

- [ ] Refactor InboxScreen row handling
- [ ] Extract common keybinding patterns
- [ ] Improve error handling consistency
- [ ] Add configuration file for app settings
- [ ] Better separation of concerns in sync.py

## Research/Investigation

- [ ] Investigate CONDSTORE/QRESYNC for efficient sync
- [ ] Research better HTML rendering in terminal
- [ ] Evaluate SQLite as alternative to JSON files
- [ ] Look into notification support
- [ ] Research OAuth2 refresh token handling

---

## How to Use This TODO

- Tasks marked with `[x]` are completed
- Tasks marked with `[ ]` are pending
- Phases marked with ✅ are completed
- Phases marked with 🚧 are in progress
- Phases marked with 📝 or ⭐ are planned

Update this file as features are implemented!
