# Next Steps

## You've Successfully Implemented Phase 1! 🎉

The Email Terminal MVP is complete with all core functionality for reading emails. Here's what you can do next:

## 1. Test the Application

### Setup OAuth2 (Required First Time)

1. Create Google Cloud project and enable Gmail API
2. Download `client_secret.json` to `config/` directory
3. See `config/README.md` for detailed instructions

### Quick Test

```bash
# 1. Install dependencies
./scripts/install.sh
# or manually:
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Authenticate
python -m src.main your@gmail.com --auth

# 3. Sync emails
python -m src.main your@gmail.com --sync --limit 100

# 4. Launch TUI
python -m src.main your@gmail.com
```

### Test Scenarios

**Basic Navigation**:
- Open the app and navigate with `j`/`k`
- Press `Enter` to open an email
- Press `f` to flag/unflag
- Press `Space` to select emails

**Cache Verification**:
```bash
# Check cached emails
ls -lh cache/*/inbox/

# View an email
cat cache/*/inbox/*.json | head -1 | jq .

# Search emails
grep -r "subject" cache/*/inbox/
```

## 2. Immediate Improvements (Quick Wins)

### Fix Known Issues

1. **InboxScreen row key bug**:
   - The `open_email` action needs fixing in `src/tui/screens/inbox_screen.py:252`
   - Currently uses workaround to extract UID

2. **Add proper error messages**:
   - Add user-friendly error handling in sync
   - Show progress during long operations

3. **Run tests**:
   ```bash
   pytest tests/ -v
   ```

## 3. Implement Phase 2: IMAP Operations

This is the logical next step to make the app fully functional.

### Priority Tasks

1. **Connect IMAP operations to TUI**:
   ```python
   # In inbox_screen.py action_archive()
   from src.imap.sync import EmailSyncer
   syncer = EmailSyncer(self.account, self.mailbox)
   ops = syncer.get_operations()
   if ops and ops.archive([uid]):
       self.cache.delete_email(uid)
       self.load_emails()
   ```

2. **Implement bulk operations**:
   - Apply operations to all selected UIDs
   - Show progress indicator
   - Update cache after each operation

3. **Add background sync**:
   - Use threading to sync without blocking UI
   - Add sync status indicator

See `TODO.md` Phase 2 for complete task list.

## 4. Implement Phase 3: Email Composition

Make the compose feature fully functional.

### Priority Tasks

1. **Neovim integration**:
   - Test `src/compose/editor.py`
   - Connect to compose screen
   - Handle editor errors

2. **SMTP sending**:
   - Test OAuth2 with SMTP
   - Add send confirmation
   - Save sent emails to cache

3. **Reply functionality**:
   - Add reply action in reader
   - Pre-fill compose screen
   - Quote original message

## 5. Code Quality Improvements

### Add More Tests

```bash
# Test what needs coverage
pytest --cov=src tests/

# Add tests for:
# - IMAP sync logic
# - Message parsing
# - OAuth2 flow (mocked)
```

### Code Quality

```bash
# Format code
make format

# Type checking
make lint

# Clean up unused code
# Remove TODOs and temporary fixes
```

### Documentation

- Add docstrings to all public functions
- Create API documentation
- Add architecture diagrams
- Record demo video

## 6. Optional Enhancements

### Nice to Have

- **Search**: Add search functionality using cached emails
- **Multiple accounts**: Support switching between accounts
- **Themes**: Add color theme support
- **Config file**: Add app configuration file
- **Notifications**: Desktop notifications for new emails

### Performance

- **Optimize index**: Use SQLite instead of JSON for metadata
- **Lazy loading**: Only load email bodies when needed (already done!)
- **Cache management**: Auto-clean old emails

## 7. Deployment & Distribution

### Package for Distribution

```bash
# Build package
python -m build

# Install locally
pip install -e .

# Create executable
# Use PyInstaller for standalone binary
```

### Documentation for Users

- Add screenshots to README
- Create video tutorial
- Write troubleshooting guide
- Add FAQ section

## Recommended Order

**Week 1-2**: Phase 2 (IMAP Operations)
1. Fix inbox screen bug
2. Implement server-side operations
3. Add bulk actions
4. Test thoroughly

**Week 3-4**: Phase 3 (Composition)
1. Complete Neovim integration
2. Implement SMTP sending
3. Add reply functionality
4. Test email sending

**Week 5+**: Polish & Enhancement
1. Add tests
2. Improve documentation
3. Add nice-to-have features
4. Prepare for release

## Resources

- **Documentation**:
  - `README.md` - Complete project documentation
  - `QUICKSTART.md` - Quick start guide
  - `TODO.md` - Detailed task list
  - `CHANGELOG.md` - What's been done

- **Code Reference**:
  - `refs/neomutt/` - NeoMutt reference implementation
  - Textual docs: https://textual.textualize.io/
  - imap-tools docs: https://github.com/ikvk/imap_tools

- **Testing**:
  - `tests/` - Unit tests
  - Use pytest for testing
  - Add integration tests

## Questions?

If you run into issues:
1. Check `TODO.md` for known issues
2. Review `IMPLEMENTATION_SUMMARY.md` for architecture details
3. Check the code comments for implementation notes

## Celebrate! 🎊

You've built a functional email client in Python with:
- ✅ OAuth2 authentication
- ✅ Email synchronization
- ✅ Offline cache system
- ✅ Full-featured TUI
- ✅ Vim-style keybindings
- ✅ HTML email support

**Well done!** Now go ahead and make it even better! 🚀
