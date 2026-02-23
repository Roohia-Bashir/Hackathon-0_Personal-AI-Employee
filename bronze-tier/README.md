# Personal AI Employee - Bronze Tier

A local-first AI employee system that monitors files, processes tasks, and maintains an organized workflow using Claude Code and Obsidian.

## Bronze Tier Features ✓

- ✓ Obsidian vault with Dashboard.md and Company_Handbook.md
- ✓ Working filesystem watcher for monitoring Inbox folder
- ✓ Claude Code integration for reading/writing to vault
- ✓ Complete folder structure: /Inbox, /Needs_Action, /Done, /Pending_Approval, /Plans, /Logs
- ✓ AI functionality implemented as Agent Skill
- ✓ Vault management utilities

## Project Structure

```
Personal-AI-Employee/
├── AI_Employee_Vault/          # Main Obsidian vault
│   ├── Dashboard.md            # Real-time system status
│   ├── Company_Handbook.md     # Rules and guidelines
│   ├── Inbox/                  # Drop files here
│   ├── Needs_Action/           # Tasks to process
│   ├── Pending_Approval/       # Awaiting human approval
│   ├── Done/                   # Completed tasks
│   ├── Plans/                  # Task plans
│   └── Logs/                   # Activity logs
├── .claude/
│   └── skills/
│       └── ai-employee/        # AI Employee skill
│           └── SKILL.md
├── watcher_file_system.py      # Filesystem watcher
├── vault_manager.py            # Vault management utility
└── venv/                       # Python virtual environment
```

## Setup Instructions

### 1. Prerequisites

- Python 3.12+
- Claude Code CLI
- Obsidian (optional, for viewing vault)

### 2. Install Dependencies

```bash
# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Start the Filesystem Watcher

```bash
# Activate virtual environment
source venv/bin/activate

# Run the watcher
python3 watcher_file_system.py
```

The watcher will monitor `AI_Employee_Vault/Inbox/` for new files and automatically create action items in `Needs_Action/`.

### 4. Process Tasks with Claude Code

Use the AI Employee skill to process pending tasks:

```bash
# In Claude Code, run:
/ai-employee
```

Or manually invoke Claude Code to process tasks:

```bash
claude "Process all tasks in AI_Employee_Vault/Needs_Action/"
```

### 5. Monitor System Status

```bash
# View statistics
python3 vault_manager.py --stats

# List pending tasks
python3 vault_manager.py --list

# Update dashboard
python3 vault_manager.py --update-dashboard
```

## How It Works

### Workflow

1. **Detection**: Drop a file in `Inbox/` folder
2. **Watcher**: Filesystem watcher detects the file and creates an action item in `Needs_Action/`
3. **Processing**: Claude Code reads the task, analyzes it, and determines action
4. **Approval**: Sensitive actions (emails, payments) require human approval via `Pending_Approval/`
5. **Execution**: Safe actions are executed immediately, approved actions are executed after approval
6. **Completion**: Task is logged and moved to `Done/` folder
7. **Dashboard**: System updates Dashboard.md with current statistics

### Priority Levels

- **HIGH**: Urgent, invoice, payment keywords → Process within 2 hours
- **MEDIUM**: General business tasks → Process within 24 hours
- **LOW**: Non-urgent items → Process within 2-3 days

### Safety Rules

The AI Employee follows strict safety rules:

- ✗ Never sends emails/messages without approval
- ✗ Never makes payments autonomously
- ✓ Always logs all actions
- ✓ Only operates within vault directory
- ✓ Flags unknown senders for review

## Usage Examples

### Example 1: Drop a File

```bash
# Copy a file to Inbox
cp ~/Documents/invoice.pdf AI_Employee_Vault/Inbox/

# Watcher automatically creates action item
# Check Needs_Action folder for the task
```

### Example 2: Process Tasks

```bash
# Use Claude Code to process
claude "Process all pending tasks in the vault"

# Or use the skill
/ai-employee
```

### Example 3: Check Status

```bash
# View current statistics
python3 vault_manager.py --stats

# Output:
# 📥 Inbox:               0 files
# ⚡ Needs Action:        0 files
# ⏳ Pending Approval:    0 files
# ✅ Done Today:          1 files
```

## Customization

### Modify Priority Keywords

Edit `watcher_file_system.py` line 38:

```python
high_priority_keywords = ['urgent', 'invoice', 'payment', 'asap']
```

### Update Business Rules

Edit `AI_Employee_Vault/Company_Handbook.md` to add your:
- Business context
- Key contacts
- Standard operating procedures
- Current projects

## Troubleshooting

### Watcher Not Detecting Files

- Ensure watcher is running: `ps aux | grep watcher`
- Check Inbox folder exists: `ls AI_Employee_Vault/Inbox/`
- Verify permissions: Files should be readable

### Claude Code Not Processing

- Verify skill exists: `ls .claude/skills/ai-employee/`
- Check vault path is correct
- Ensure Claude Code has file system access

### Dashboard Not Updating

```bash
# Manually update dashboard
python3 vault_manager.py --update-dashboard
```

## Next Steps (Silver/Gold Tier)

- Add Gmail watcher for email monitoring
- Add WhatsApp watcher for message monitoring
- Implement MCP servers for external actions
- Add scheduled automation (cron jobs)
- Implement Ralph Wiggum loop for autonomous operation

## License

Personal project for Hackathon 0

## Author

Built for Personal AI Employee Hackathon - Bronze Tier Implementation
