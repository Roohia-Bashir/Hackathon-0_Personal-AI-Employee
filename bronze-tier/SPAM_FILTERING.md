# Gmail Watcher - Spam Filtering

## How Spam Filtering Works

When the Gmail watcher runs, it now:

1. **Fetches unread emails** from Gmail
2. **Checks each sender** against the IGNORED_SENDERS list
3. **For promotional/spam emails:**
   - ⊘ Skips creating action file
   - ✓ Marks email as READ in Gmail
   - 📝 Logs as "Skipped promotional" in activity_log.md
   - Shows: "⊘ Skipped promotional email"
4. **For real emails:**
   - ✓ Creates action file in Needs_Action/
   - ✓ Marks as READ
   - 📝 Logs as "Action file created"
   - Shows: "✓ Created action file"

## Current Ignored Senders

The following senders are automatically filtered:

- **Temu**: `temu@`, `temuemail.com`
- **LinkedIn**:
  - Job alerts: `jobalerts-noreply@linkedin.com`
  - Updates: `updates-noreply@linkedin.com`
  - Messages: `messages-noreply@linkedin.com`
  - Invitations: `invitations@linkedin.com`
  - Notifications: `notifications-noreply@linkedin.com`
- **Facebook**: `notification@priority.facebookmail.com`
- **Instagram**: `unread-messages@mail.instagram.com`

## Customizing Ignored Senders

To add more senders to ignore, edit `watcher_gmail.py` lines 25-35:

```python
IGNORED_SENDERS = [
    "temu@",
    "temuemail.com",
    # Add your own here:
    "newsletter@example.com",
    "promotions@",
    "noreply@spam.com"
]
```

**Matching Rules:**
- Partial match: `"temu@"` matches `temu@commerce.temuemail.com`
- Domain match: `"temuemail.com"` matches any email from that domain
- Case insensitive: `"TEMU@"` and `"temu@"` work the same

## Example Output

```
📧 Found 15 unread email(s)

⊘ Skipped promotional email
  From: LinkedIn Job Alerts <jobalerts-noreply@linkedin.com>
  Subject: "student": New job opportunities
  ✓ Marked as read (skipped)

⊘ Skipped promotional email
  From: Temu <temu@commerce.temuemail.com>
  Subject: Your Mystery Offer
  ✓ Marked as read (skipped)

✓ Created action file: EMAIL_20260219_120000_Important_client_email.md
  From: John Doe <john@company.com>
  Subject: Important client email
  Priority: HIGH
  ✓ Marked as read

📊 Summary: 1 processed, 14 promotional skipped
```

## Benefits

✅ **Cleaner Needs_Action folder** - Only real emails create tasks
✅ **Still marks spam as read** - Your Gmail inbox stays clean
✅ **Full audit trail** - All emails logged, even skipped ones
✅ **Easy to customize** - Add/remove senders as needed
✅ **No emails lost** - Promotional emails still marked as read in Gmail

## Testing

To test the filter:

1. Run the watcher: `python3 watcher_gmail.py`
2. Check your Gmail for unread promotional emails
3. Watch them get marked as read without creating action files
4. Check `activity_log.md` to see "Skipped promotional" entries
