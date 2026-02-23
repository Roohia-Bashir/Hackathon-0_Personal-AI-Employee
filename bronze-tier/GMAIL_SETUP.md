# Gmail Watcher - Quick Start Guide (WSL)

## Authentication Required (First Time Only)

Since you're using WSL, the browser cannot auto-open. Follow these steps:

### Option 1: Manual Authentication (Recommended)

```bash
# Run the authentication helper
source venv/bin/activate
python3 authenticate_gmail.py
```

**Steps:**
1. Script will display a Google OAuth URL
2. Copy the ENTIRE URL
3. Open it in your Windows browser (Chrome/Edge/Firefox)
4. Log in to your Gmail account
5. Click "Allow" to grant permissions
6. Google will show you an authorization code
7. Copy that code
8. Paste it back in the terminal when prompted
9. Done! Token will be saved to `token.json`

### Option 2: Create Token Manually

If you have a token from another machine, just copy `token.json` to this directory.

### After Authentication

Once `token.json` exists, run the watcher:

```bash
source venv/bin/activate
python3 watcher_gmail.py
```

The watcher will:
- Check Gmail every 60 seconds
- Create action files for unread emails
- Mark emails as READ after processing
- Log everything to activity_log.md

### Testing

To test without waiting, send yourself a test email with subject "urgent test" and watch it get processed!

### Stopping the Watcher

Press `Ctrl+C` to stop cleanly.

### Running Both Watchers

**Terminal 1:**
```bash
source venv/bin/activate
python3 watcher_file_system.py
```

**Terminal 2:**
```bash
source venv/bin/activate
python3 watcher_gmail.py
```

Both will feed tasks into the same `Needs_Action/` folder!
