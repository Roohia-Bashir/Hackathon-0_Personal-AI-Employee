#!/usr/bin/env python3
"""
Cleanup promotional emails from Needs_Action folder
Moves them to Done folder with CLEANED_ prefix
"""

import re
from pathlib import Path
from datetime import datetime

# Same ignored senders list from watcher_gmail.py
IGNORED_SENDERS = [
    "temu@",
    "temuemail.com",
    "jobalerts-noreply@linkedin.com",
    "updates-noreply@linkedin.com",
    "messages-noreply@linkedin.com",
    "notification@priority.facebookmail.com",
    "unread-messages@mail.instagram.com",
    "invitations@linkedin.com",
    "notifications-noreply@linkedin.com"
]

def is_promotional(file_path):
    """Check if email file is from promotional sender"""
    try:
        content = file_path.read_text()
        # Extract 'from:' field from frontmatter
        match = re.search(r'^from:\s*(.+)$', content, re.MULTILINE)
        if match:
            sender = match.group(1).lower()
            for ignored in IGNORED_SENDERS:
                if ignored.lower() in sender:
                    return True, sender
    except Exception as e:
        print(f"Error reading {file_path.name}: {e}")
    return False, None

def main():
    vault_path = Path('AI_Employee_Vault')
    needs_action = vault_path / 'Needs_Action'
    done = vault_path / 'Done'

    if not needs_action.exists():
        print("Needs_Action folder not found")
        return

    email_files = list(needs_action.glob('EMAIL_*.md'))

    if not email_files:
        print("No email files found in Needs_Action")
        return

    print(f"\n🔍 Scanning {len(email_files)} email files...\n")

    moved_count = 0
    kept_count = 0

    for file_path in email_files:
        is_promo, sender = is_promotional(file_path)

        if is_promo:
            # Move to Done with CLEANED_ prefix
            new_name = f"CLEANED_{file_path.name}"
            dest_path = done / new_name
            file_path.rename(dest_path)
            print(f"✓ Moved promotional: {file_path.name}")
            print(f"  From: {sender}")
            moved_count += 1
        else:
            kept_count += 1

    print(f"\n📊 Cleanup Summary:")
    print(f"   {moved_count} promotional emails moved to Done/")
    print(f"   {kept_count} real emails kept in Needs_Action/")
    print(f"\n✓ Cleanup complete!\n")

if __name__ == "__main__":
    main()
