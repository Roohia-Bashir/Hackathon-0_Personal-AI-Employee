#!/usr/bin/env python3
"""
Gmail Watcher for AI Employee
Monitors Gmail inbox for unread emails and creates action files
"""

import os
import json
import time
import base64
import re
from datetime import datetime
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly',
          'https://www.googleapis.com/auth/gmail.modify']

# Ignored senders (promotional/spam emails)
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

class GmailWatcher:
    """Monitors Gmail for unread emails and creates action files"""

    def __init__(self, vault_path: str, credentials_path: str = 'credentials.json',
                 token_path: str = 'token.json', check_interval: int = 60):
        self.vault_path = Path(vault_path)
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.check_interval = check_interval

        # Vault folders
        self.needs_action = self.vault_path / 'Needs_Action'
        self.logs = self.vault_path / 'Logs'
        self.activity_log = self.logs / 'activity_log.md'

        # Processed IDs tracking
        self.processed_ids_file = Path('processed_ids.json')
        self.processed_ids = self.load_processed_ids()

        # Priority keywords
        self.high_priority_keywords = ['urgent', 'invoice', 'payment', 'asap', 'emergency']

        # Gmail service
        self.service = None
        self.user_email = None

        # Ensure directories exist
        self.needs_action.mkdir(exist_ok=True)
        self.logs.mkdir(exist_ok=True)

        # Initialize activity log if it doesn't exist
        if not self.activity_log.exists():
            self.activity_log.write_text("# Activity Log\n\n")

    def load_processed_ids(self) -> set:
        """Load processed email IDs from JSON file"""
        if self.processed_ids_file.exists():
            try:
                with open(self.processed_ids_file, 'r') as f:
                    data = json.load(f)
                    return set(data.get('processed_ids', []))
            except Exception as e:
                print(f"⚠ Warning: Could not load processed IDs: {e}")
                return set()
        return set()

    def save_processed_ids(self):
        """Save processed email IDs to JSON file"""
        try:
            with open(self.processed_ids_file, 'w') as f:
                json.dump({'processed_ids': list(self.processed_ids)}, f, indent=2)
        except Exception as e:
            print(f"✗ Error saving processed IDs: {e}")

    def authenticate(self):
        """Authenticate with Gmail API using OAuth2"""
        creds = None

        # Load existing token
        if os.path.exists(self.token_path):
            try:
                creds = Credentials.from_authorized_user_file(self.token_path, SCOPES)
            except Exception as e:
                print(f"⚠ Warning: Could not load token: {e}")

        # If no valid credentials, authenticate
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    print("🔄 Refreshing access token...")
                    creds.refresh(Request())
                except Exception as e:
                    print(f"✗ Error refreshing token: {e}")
                    creds = None

            if not creds:
                if not os.path.exists(self.credentials_path):
                    print(f"✗ Error: credentials.json not found at {self.credentials_path}")
                    print("  Please download OAuth2 credentials from Google Cloud Console")
                    raise FileNotFoundError(f"credentials.json not found")

                print("\n" + "="*70)
                print("  GMAIL AUTHENTICATION REQUIRED")
                print("="*70)
                print("\n📋 Steps:")
                print("   1. Copy the URL displayed below")
                print("   2. Open it in your Windows browser")
                print("   3. Log in and authorize access")
                print("   4. Copy the authorization code Google shows you")
                print("   5. Paste it back here when prompted\n")
                print("="*70 + "\n")

                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_path, SCOPES,
                    redirect_uri='urn:ietf:wg:oauth:2.0:oob')

                auth_url, _ = flow.authorization_url(prompt='consent')

                print("🔗 Authorization URL:\n")
                print(auth_url)
                print("\n" + "="*70 + "\n")

                code = input("📋 Enter the authorization code: ").strip()

                if not code:
                    raise ValueError("No authorization code provided")

                flow.fetch_token(code=code)
                creds = flow.credentials

            # Save credentials for next run
            with open(self.token_path, 'w') as token:
                token.write(creds.to_json())
            print(f"✓ Token saved to {self.token_path}")

        # Build Gmail service
        self.service = build('gmail', 'v1', credentials=creds)

        # Get user email address
        try:
            profile = self.service.users().getProfile(userId='me').execute()
            self.user_email = profile.get('emailAddress', 'Unknown')
        except Exception as e:
            print(f"⚠ Warning: Could not get user email: {e}")
            self.user_email = 'Unknown'

        return True

    def detect_priority(self, subject: str, sender: str) -> str:
        """Detect priority based on subject and sender"""
        subject_lower = subject.lower()

        # Check for high priority keywords
        for keyword in self.high_priority_keywords:
            if keyword in subject_lower:
                return 'HIGH'

        # Default to MEDIUM
        return 'MEDIUM'

    def decode_email_body(self, payload) -> str:
        """Decode email body from payload"""
        body = ""

        if 'parts' in payload:
            # Multipart message
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    if 'data' in part['body']:
                        body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                        break
        else:
            # Simple message
            if 'body' in payload and 'data' in payload['body']:
                body = base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8')

        # Truncate to first 500 characters for snippet
        if len(body) > 500:
            body = body[:500] + "...\n\n[Email body truncated]"

        return body

    def get_header(self, headers, name):
        """Extract header value by name"""
        for header in headers:
            if header['name'].lower() == name.lower():
                return header['value']
        return 'Unknown'

    def create_action_file(self, email_data: dict):
        """Create action file in Needs_Action folder"""
        try:
            timestamp = datetime.now()
            email_id = email_data['id']
            subject = email_data['subject']
            sender = email_data['from']
            priority = email_data['priority']
            body = email_data['body']

            # Create safe filename
            safe_subject = re.sub(r'[^\w\s-]', '', subject)[:50]
            safe_subject = re.sub(r'[-\s]+', '_', safe_subject)
            action_filename = f"EMAIL_{timestamp.strftime('%Y%m%d_%H%M%S')}_{safe_subject}.md"
            action_path = self.needs_action / action_filename

            # Create action file content with frontmatter
            content = f"""---
type: email
from: {sender}
subject: {subject}
priority: {priority}
status: pending
received: {timestamp.isoformat()}
email_id: {email_id}
---

# New Email: {subject}

## Email Information
- **From:** {sender}
- **Subject:** {subject}
- **Received:** {timestamp.strftime('%Y-%m-%d %H:%M:%S')}
- **Priority:** {priority}

## Email Body
```
{body}
```

## Processing Checklist
- [ ] Read and understand email content
- [ ] Determine required action (reply/forward/archive/flag)
- [ ] Draft response if needed (requires approval)
- [ ] Create plan if complex task
- [ ] Execute or request approval
- [ ] Log completion
- [ ] Move to /Done

## Notes
*Add processing notes here*
"""

            # Write action file
            action_path.write_text(content)

            # Log the activity
            self.log_activity(sender, subject, priority, timestamp)

            print(f"✓ Created action file: {action_filename}")
            print(f"  From: {sender}")
            print(f"  Subject: {subject}")
            print(f"  Priority: {priority}")

            return True

        except Exception as e:
            print(f"✗ Error creating action file: {e}")
            return False

    def log_activity(self, sender: str, subject: str, priority: str, timestamp: datetime, status: str = "Action file created"):
        """Append activity to the log file"""
        try:
            log_entry = f"\n## {timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n"
            log_entry += f"- **Type:** Email\n"
            log_entry += f"- **From:** {sender}\n"
            log_entry += f"- **Subject:** {subject}\n"
            log_entry += f"- **Priority:** {priority}\n"
            log_entry += f"- **Status:** {status}\n"

            with open(self.activity_log, 'a') as f:
                f.write(log_entry)

        except Exception as e:
            print(f"✗ Error logging activity: {e}")

    def is_ignored_sender(self, sender: str) -> bool:
        """Check if sender should be ignored (promotional/spam)"""
        sender_lower = sender.lower()
        for ignored in IGNORED_SENDERS:
            if ignored.lower() in sender_lower:
                return True
        return False

    def mark_as_read(self, email_id: str):
        """Mark email as read in Gmail"""
        try:
            self.service.users().messages().modify(
                userId='me',
                id=email_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            return True
        except Exception as e:
            print(f"✗ Error marking email as read: {e}")
            return False

    def check_for_unread_emails(self):
        """Check Gmail for unread emails"""
        try:
            # Query for unread emails
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',
                maxResults=10
            ).execute()

            messages = results.get('messages', [])

            if not messages:
                return []

            unread_emails = []

            for message in messages:
                email_id = message['id']

                # Skip if already processed
                if email_id in self.processed_ids:
                    continue

                # Get full message details
                msg = self.service.users().messages().get(
                    userId='me',
                    id=email_id,
                    format='full'
                ).execute()

                # Extract headers
                headers = msg['payload']['headers']
                subject = self.get_header(headers, 'Subject')
                sender = self.get_header(headers, 'From')

                # Decode body
                body = self.decode_email_body(msg['payload'])

                # Detect priority
                priority = self.detect_priority(subject, sender)

                email_data = {
                    'id': email_id,
                    'subject': subject,
                    'from': sender,
                    'body': body,
                    'priority': priority
                }

                unread_emails.append(email_data)

            return unread_emails

        except HttpError as error:
            print(f"✗ Gmail API error: {error}")
            return []
        except Exception as e:
            print(f"✗ Error checking emails: {e}")
            return []

    def process_emails(self):
        """Process all unread emails"""
        emails = self.check_for_unread_emails()

        if not emails:
            return 0

        print(f"\n📧 Found {len(emails)} unread email(s)")

        processed_count = 0
        skipped_count = 0

        for email in emails:
            sender = email['from']
            subject = email['subject']

            # Check if sender should be ignored (promotional/spam)
            if self.is_ignored_sender(sender):
                # Skip creating action file, but mark as read and log
                timestamp = datetime.now()

                print(f"⊘ Skipped promotional email")
                print(f"  From: {sender}")
                print(f"  Subject: {subject}")

                # Mark as read
                if self.mark_as_read(email['id']):
                    # Log as skipped
                    self.log_activity(sender, subject, "N/A", timestamp, status="Skipped promotional")
                    # Add to processed IDs
                    self.processed_ids.add(email['id'])
                    skipped_count += 1
                    print(f"  ✓ Marked as read (skipped)")
                else:
                    print(f"  ⚠ Could not mark as read (will retry next time)")

                print()  # Blank line
                continue

            # Create action file for non-promotional emails
            if self.create_action_file(email):
                # Mark as read
                if self.mark_as_read(email['id']):
                    # Add to processed IDs
                    self.processed_ids.add(email['id'])
                    processed_count += 1
                    print(f"  ✓ Marked as read")
                else:
                    print(f"  ⚠ Could not mark as read (will retry next time)")

            print()  # Blank line between emails

        # Save processed IDs
        if processed_count > 0 or skipped_count > 0:
            self.save_processed_ids()

        if skipped_count > 0:
            print(f"📊 Summary: {processed_count} processed, {skipped_count} promotional skipped")

        return processed_count

    def run(self):
        """Main loop to continuously monitor Gmail"""
        print(f"\n✓ Watcher started successfully")
        print(f"⏰ Checking every {self.check_interval} seconds\n")

        try:
            while True:
                try:
                    self.process_emails()
                except Exception as e:
                    print(f"✗ Error in processing loop: {e}")
                    print("  Continuing to monitor...\n")

                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            print("\n\n⏹  Stopping watcher...")
            print("✓ Watcher stopped cleanly")


def print_banner(email: str):
    """Print startup banner"""
    print("\n" + "="*60)
    print("  AI EMPLOYEE - GMAIL WATCHER")
    print("="*60)
    print(f"\n📧 Monitoring: {email}")
    print(f"⏰ Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n🔍 Monitoring for unread emails...")
    print("   Priority keywords: urgent, invoice, payment, asap, emergency")
    print("\n⚠️  Press Ctrl+C to stop\n")
    print("="*60 + "\n")


def main():
    """Main function to run the Gmail watcher"""
    # Set up paths
    vault_path = Path(__file__).parent / 'AI_Employee_Vault'

    # Verify vault exists
    if not vault_path.exists():
        print(f"✗ Error: Vault not found at {vault_path}")
        print("  Please ensure AI_Employee_Vault folder exists")
        return

    # Initialize watcher
    print("🔧 Initializing Gmail Watcher...")
    watcher = GmailWatcher(str(vault_path))

    # Authenticate
    try:
        watcher.authenticate()
        print(f"✓ Authenticated as: {watcher.user_email}")
    except Exception as e:
        print(f"✗ Authentication failed: {e}")
        return

    # Print banner
    print_banner(watcher.user_email)

    # Run watcher
    watcher.run()


if __name__ == "__main__":
    main()
