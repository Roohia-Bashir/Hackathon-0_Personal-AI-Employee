#!/usr/bin/env python3
"""
Vault Manager - Utility script for AI Employee Vault management
Provides stats, dashboard updates, and task listing functionality
"""

import argparse
import re
from datetime import datetime, date
from pathlib import Path


class VaultManager:
    """Manages AI Employee Vault operations"""

    def __init__(self, vault_path: str = "AI_Employee_Vault"):
        self.vault_path = Path(vault_path)
        self.inbox = self.vault_path / "Inbox"
        self.needs_action = self.vault_path / "Needs_Action"
        self.pending_approval = self.vault_path / "Pending_Approval"
        self.done = self.vault_path / "Done"
        self.dashboard = self.vault_path / "Dashboard.md"

    def count_files(self, folder: Path) -> int:
        """Count non-hidden files in a folder"""
        if not folder.exists():
            return 0
        return len([f for f in folder.iterdir() if f.is_file() and not f.name.startswith('.')])

    def count_done_today(self) -> int:
        """Count files in Done folder from today"""
        if not self.done.exists():
            return 0

        today = date.today()
        count = 0

        for file in self.done.iterdir():
            if file.is_file() and not file.name.startswith('.'):
                # Check if file was modified today
                mod_date = date.fromtimestamp(file.stat().st_mtime)
                if mod_date == today:
                    count += 1

        return count

    def get_stats(self) -> dict:
        """Get current vault statistics"""
        return {
            'inbox': self.count_files(self.inbox),
            'needs_action': self.count_files(self.needs_action),
            'pending_approval': self.count_files(self.pending_approval),
            'done_today': self.count_done_today()
        }

    def print_stats(self):
        """Print vault statistics to console"""
        stats = self.get_stats()

        print("\n" + "="*50)
        print("  AI EMPLOYEE VAULT STATISTICS")
        print("="*50)
        print(f"\n📥 Inbox:             {stats['inbox']:>3} files")
        print(f"⚡ Needs Action:      {stats['needs_action']:>3} files")
        print(f"⏳ Pending Approval:  {stats['pending_approval']:>3} files")
        print(f"✅ Done Today:        {stats['done_today']:>3} files")
        print("\n" + "="*50 + "\n")

    def extract_frontmatter(self, file_path: Path) -> dict:
        """Extract YAML frontmatter from markdown file"""
        try:
            content = file_path.read_text()

            # Match frontmatter between --- markers
            match = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
            if not match:
                return {}

            frontmatter = {}
            for line in match.group(1).split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    frontmatter[key.strip()] = value.strip()

            return frontmatter
        except Exception as e:
            return {'error': str(e)}

    def list_needs_action(self):
        """List all files in Needs_Action with their priority"""
        if not self.needs_action.exists():
            print("✗ Needs_Action folder not found")
            return

        files = [f for f in self.needs_action.iterdir()
                if f.is_file() and not f.name.startswith('.')]

        if not files:
            print("\n✓ No pending tasks in Needs_Action\n")
            return

        print("\n" + "="*70)
        print("  NEEDS ACTION - PENDING TASKS")
        print("="*70 + "\n")

        # Sort by priority (HIGH first)
        priority_order = {'HIGH': 0, 'MEDIUM': 1, 'LOW': 2}

        tasks = []
        for file in files:
            frontmatter = self.extract_frontmatter(file)
            priority = frontmatter.get('priority', 'UNKNOWN')
            received = frontmatter.get('received', 'N/A')
            task_type = frontmatter.get('type', 'unknown')

            tasks.append({
                'file': file,
                'priority': priority,
                'received': received,
                'type': task_type
            })

        # Sort by priority
        tasks.sort(key=lambda x: priority_order.get(x['priority'], 99))

        for i, task in enumerate(tasks, 1):
            priority_icon = {
                'HIGH': '🔴',
                'MEDIUM': '🟡',
                'LOW': '🟢'
            }.get(task['priority'], '⚪')

            print(f"{i}. {priority_icon} {task['priority']:<8} | {task['file'].name}")
            print(f"   Type: {task['type']:<15} | Received: {task['received'][:19]}")
            print()

        print("="*70 + "\n")

    def update_dashboard(self):
        """Update Dashboard.md with current statistics"""
        if not self.dashboard.exists():
            print("✗ Dashboard.md not found")
            return

        stats = self.get_stats()
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # Read current dashboard
        content = self.dashboard.read_text()

        # Update stats table
        stats_table = f"""| Metric | Count |
|--------|-------|
| Inbox | {stats['inbox']} |
| Needs Action | {stats['needs_action']} |
| Pending Approval | {stats['pending_approval']} |
| Done Today | {stats['done_today']} |"""

        # Replace stats table (find table between "## Current Stats" and next "##")
        pattern = r'(## Current Stats\s*\n\n)(.*?)(\n\n---)'
        replacement = r'\1' + stats_table + r'\3'
        content = re.sub(pattern, replacement, content, flags=re.DOTALL)

        # Update last updated timestamp
        content = re.sub(
            r'\*This dashboard is automatically updated.*?\*',
            f'*This dashboard is automatically updated by Claude Code. Last refresh: {timestamp}*',
            content
        )

        # Update "Last Updated" in header if it exists
        content = re.sub(
            r'\*\*Last Updated:\*\* .*',
            f'**Last Updated:** {timestamp}',
            content
        )

        # Write updated dashboard
        self.dashboard.write_text(content)

        print(f"\n✓ Dashboard updated successfully at {timestamp}")
        print(f"  - Inbox: {stats['inbox']}")
        print(f"  - Needs Action: {stats['needs_action']}")
        print(f"  - Pending Approval: {stats['pending_approval']}")
        print(f"  - Done Today: {stats['done_today']}\n")


def main():
    """Main entry point for vault manager CLI"""
    parser = argparse.ArgumentParser(
        description='AI Employee Vault Manager - Manage and monitor your AI Employee vault',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        '--stats',
        action='store_true',
        help='Print count of files in each folder'
    )

    parser.add_argument(
        '--update-dashboard',
        action='store_true',
        help='Rewrite Dashboard.md with current real counts'
    )

    parser.add_argument(
        '--list',
        action='store_true',
        help='List all files in Needs_Action with their priority'
    )

    parser.add_argument(
        '--vault-path',
        default='AI_Employee_Vault',
        help='Path to vault directory (default: AI_Employee_Vault)'
    )

    args = parser.parse_args()

    # If no arguments provided, show help
    if not (args.stats or args.update_dashboard or args.list):
        parser.print_help()
        return

    # Initialize vault manager
    manager = VaultManager(args.vault_path)

    # Verify vault exists
    if not manager.vault_path.exists():
        print(f"\n✗ Error: Vault not found at {manager.vault_path.absolute()}")
        print("  Please ensure AI_Employee_Vault folder exists\n")
        return

    # Execute requested operations
    if args.stats:
        manager.print_stats()

    if args.list:
        manager.list_needs_action()

    if args.update_dashboard:
        manager.update_dashboard()


if __name__ == "__main__":
    main()
