#!/usr/bin/env python3
"""
Filesystem Watcher for AI Employee
Monitors the Inbox folder and creates action files in Needs_Action
"""

import os
import time
import shutil
from datetime import datetime
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class InboxWatcher(FileSystemEventHandler):
    """Handles file system events in the Inbox folder"""

    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.inbox = self.vault_path / 'Inbox'
        self.needs_action = self.vault_path / 'Needs_Action'
        self.logs = self.vault_path / 'Logs'
        self.activity_log = self.logs / 'activity_log.md'

        # Ensure directories exist
        self.needs_action.mkdir(exist_ok=True)
        self.logs.mkdir(exist_ok=True)

        # Initialize activity log if it doesn't exist
        if not self.activity_log.exists():
            self.activity_log.write_text("# Activity Log\n\n")

    def detect_priority(self, filename: str) -> str:
        """Detect priority based on filename keywords"""
        filename_lower = filename.lower()
        high_priority_keywords = ['urgent', 'invoice', 'payment']

        for keyword in high_priority_keywords:
            if keyword in filename_lower:
                return 'HIGH'
        return 'LOW'

    def create_action_file(self, source_path: Path):
        """Create action file in Needs_Action folder"""
        try:
            timestamp = datetime.now()
            original_filename = source_path.name
            priority = self.detect_priority(original_filename)

            # Create unique action filename
            action_filename = f"FILE_{timestamp.strftime('%Y%m%d_%H%M%S')}_{original_filename}.md"
            action_path = self.needs_action / action_filename

            # Create action file content with frontmatter
            content = f"""---
type: file_drop
original_filename: {original_filename}
priority: {priority}
status: pending
received: {timestamp.isoformat()}
source_path: {source_path}
---

# New File Detected: {original_filename}

## File Information
- **Original Name:** {original_filename}
- **Size:** {source_path.stat().st_size} bytes
- **Detected:** {timestamp.strftime('%Y-%m-%d %H:%M:%S')}
- **Priority:** {priority}

## Processing Checklist
- [ ] Review file contents
- [ ] Determine required action
- [ ] Create plan if needed
- [ ] Execute or request approval
- [ ] Log completion
- [ ] Move to /Done

## Notes
*Add processing notes here*
"""

            # Write action file
            action_path.write_text(content)

            # Log the activity
            self.log_activity(original_filename, priority, timestamp)

            print(f"✓ Created action file: {action_filename}")
            print(f"  Priority: {priority}")

        except Exception as e:
            print(f"✗ Error creating action file for {source_path.name}: {e}")

    def log_activity(self, filename: str, priority: str, timestamp: datetime):
        """Append activity to the log file"""
        try:
            log_entry = f"\n## {timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n"
            log_entry += f"- **File:** {filename}\n"
            log_entry += f"- **Priority:** {priority}\n"
            log_entry += f"- **Status:** Action file created\n"

            with open(self.activity_log, 'a') as f:
                f.write(log_entry)

        except Exception as e:
            print(f"✗ Error logging activity: {e}")

    def on_created(self, event):
        """Called when a file is created in the watched directory"""
        if event.is_directory:
            return

        source_path = Path(event.src_path)

        # Ignore hidden files and markdown files
        if source_path.name.startswith('.'):
            return

        print(f"\n→ New file detected: {source_path.name}")

        # Small delay to ensure file is fully written
        time.sleep(0.5)

        # Create action file
        self.create_action_file(source_path)


def print_banner(inbox_path: Path):
    """Print startup banner"""
    print("\n" + "="*60)
    print("  AI EMPLOYEE - FILESYSTEM WATCHER")
    print("="*60)
    print(f"\n📁 Watching: {inbox_path.absolute()}")
    print(f"⏰ Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n🔍 Monitoring for new files...")
    print("   Priority keywords: urgent, invoice, payment")
    print("\n⚠️  Press Ctrl+C to stop\n")
    print("="*60 + "\n")


def main():
    """Main function to run the watcher"""
    # Set up paths
    vault_path = Path(__file__).parent / 'AI_Employee_Vault'
    inbox_path = vault_path / 'Inbox'

    # Verify vault exists
    if not vault_path.exists():
        print(f"✗ Error: Vault not found at {vault_path}")
        print("  Please ensure AI_Employee_Vault folder exists")
        return

    # Verify inbox exists
    if not inbox_path.exists():
        print(f"✗ Error: Inbox folder not found at {inbox_path}")
        return

    # Print banner
    print_banner(inbox_path)

    # Set up watcher
    event_handler = InboxWatcher(str(vault_path))
    observer = Observer()
    observer.schedule(event_handler, str(inbox_path), recursive=False)

    try:
        observer.start()
        print("✓ Watcher started successfully\n")

        # Keep running until interrupted
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n\n⏹  Stopping watcher...")
        observer.stop()
        print("✓ Watcher stopped cleanly")

    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        observer.stop()

    observer.join()


if __name__ == "__main__":
    main()
