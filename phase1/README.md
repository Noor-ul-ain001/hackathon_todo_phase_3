# Agentic Todo Application - Phase I

A command-line todo application that allows you to manage tasks with create, read, update, delete, and toggle completion functionality.

## Features

- **Add tasks** with title and optional description
- **List all tasks** in a formatted table view
- **Update task** title or description
- **Mark tasks as complete/incomplete**
- **Delete tasks**
- **Clean, formatted output** with status indicators
- **Error handling** with user-friendly messages
- **Interactive mode** for continuous task management
- **Command aliases** for faster typing
- **Voice command support** (optional)

## Prerequisites

- [uv](https://docs.astral.sh/uv/) package manager (installs Python automatically)

## Installation and Setup

### Install uv

```bash
# On Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# On macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Setup Project

```bash
# Navigate to project directory
cd C:\Users\user\Desktop\todo\phase1

# Sync dependencies (creates virtual environment and installs packages)
uv sync

# Or sync with voice command support
uv sync --extra voice
```

## Usage

### Basic Commands

You can run the app using either `uv run main.py` or `uv run todo`:

```bash
# Using main.py (simple and direct)
uv run main.py add "Task title" ["Optional description"]
uv run main.py list
uv run main.py --help

# Or using the todo command
uv run todo add "Task title" ["Optional description"]
uv run todo list
uv run todo --help
```

**All commands:**

```bash
# Add a new task
uv run main.py add "Task title" ["Optional description"]

# List all tasks
uv run main.py list

# Update a task title (simplified)
uv run main.py update <id> "new title"
# Example: uv run main.py update 1 "Buy groceries and fruits"

# Update a task (explicit - specify field)
uv run main.py update <id> <field> "new value"
# Example: uv run main.py update 1 title "New title"
# Example: uv run main.py update 1 description "New description"

# Mark task as complete
uv run main.py complete <id>

# Mark task as incomplete
uv run main.py incomplete <id>

# Delete a task
uv run main.py delete <id>

# Show help
uv run main.py --help
```

### Install Globally (Optional)

To use the `todo` command directly without `uv run`:

```bash
# Install in editable mode
uv pip install -e .

# Now you can use directly:
todo add "Task title"
todo list
```

### Interactive Mode

Start an interactive session where you can enter commands continuously:

```bash
# Start interactive mode using main.py
uv run main.py --interactive
# or
uv run main.py -i

# Or using the todo command
uv run todo --interactive
# or
uv run todo -i

# In interactive mode, use commands without the prefix:
todo> add "Buy groceries" "Milk, eggs, bread"
todo> list
todo> complete 1
todo> quit
```

**Interactive Mode Features:**
- Commands entered continuously without restarting the app
- Invalid commands show warnings but don't exit the app
- Type `help` to see available commands
- Type `quit` or `exit` to leave interactive mode
- Command history and shortcuts available

### Voice Command Mode

Start a voice command session (requires voice extras):

```bash
# First, sync with voice support
uv sync --extra voice

# Start voice command mode using main.py
uv run main.py --voice
# or
uv run main.py -v

# Or using the todo command
uv run todo --voice
# or
uv run todo -v

# In voice mode, speak commands like:
# - "add task Buy groceries with description Milk, eggs, bread"
# - "list tasks"
# - "complete task 1"
# - "delete task 1"
# - "update task 1 title to New title"
# - "quit"
```

### Command Aliases

| Command | Aliases |
|---------|---------|
| add | a |
| list | ls |
| update | upd |
| complete | done |
| incomplete | undone, pending |
| delete | rm |

### Examples

```bash
# Add tasks
uv run main.py add "Buy groceries" "Milk, eggs, bread"
uv run main.py add "Write report"

# List all tasks
uv run main.py list

# Mark task 1 as complete
uv run main.py complete 1

# Update task 1 title (simplified syntax)
uv run main.py update 1 "Buy groceries and fruits"

# Update task 2 description (explicit syntax)
uv run main.py update 2 description "Due Friday at 5pm"

# Delete task 1
uv run main.py delete 1
```

## Development

### Running Tests

```bash
# Install with dev dependencies (already done during uv sync)
uv sync

# Run tests
uv run pytest
```

### Working with Virtual Environments

```bash
# uv automatically manages a virtual environment in .venv/
# To activate it manually (optional):
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Add new dependencies
uv add <package-name>

# Add development dependencies
uv add --dev <package-name>

# Update dependencies
uv sync
```

## Phase I Limitations

⚠️ **Important**: Phase I is a minimal viable product. The following features are NOT available:

- ❌ **Persistence**: Tasks are lost when application exits (in-memory only)
- ❌ **Search**: No search by keyword
- ❌ **Filter**: No filtering by status, priority, or tags
- ❌ **Sort**: Tasks always displayed by ID ascending
- ❌ **Priority**: No task priorities (low/medium/high)
- ❌ **Tags**: No task categories or tags
- ❌ **Due Dates**: No deadlines or date tracking
- ❌ **Recurring Tasks**: No repeating tasks
- ❌ **Reminders**: No notifications
- ❌ **Multi-User**: Single user per session only
- ❌ **Web Interface**: CLI only, no browser access
- ❌ **Mobile App**: Desktop terminal only

## Architecture

The application follows a clean three-layer architecture:

1. **Models Layer** (`src/models/`) - Task entity and validation
2. **Services Layer** (`src/services/`) - Business logic and CRUD operations
3. **UI Layer** (`src/ui/`) - CLI interface and user interaction

## License

MIT

## Output Format

The list command displays tasks in a table format:

```
ID | Status | Title                | Description
---|--------|---------------------|---------------------------
1  | ✓      | Buy groceries       | Milk, eggs, bread
2  | ✗      | Write report        | Due Friday at 5pm
---
Total: 2 tasks (1 completed)
```

Status indicators:
- ✓ - Complete
- ✗ - Incomplete
- [X]/[ ] - ASCII fallback for terminals that don't support Unicode

## Phase I Limitations

⚠️ **Important**: Phase I is a minimal viable product. The following features are NOT available:

- ❌ **Persistence**: Tasks are lost when application exits (in-memory only)
- ❌ **Search**: No search by keyword
- ❌ **Filter**: No filtering by status, priority, or tags
- ❌ **Sort**: Tasks always displayed by ID ascending
- ❌ **Priority**: No task priorities (low/medium/high)
- ❌ **Tags**: No task categories or tags
- ❌ **Due Dates**: No deadlines or date tracking
- ❌ **Recurring Tasks**: No repeating tasks
- ❌ **Reminders**: No notifications
- ❌ **Multi-User**: Single user per session only
- ❌ **Web Interface**: CLI only, no browser access
- ❌ **Mobile App**: Desktop terminal only

## Architecture

The application follows a clean three-layer architecture:

1. **Models Layer** (`src/models/`) - Task entity and validation
2. **Services Layer** (`src/services/`) - Business logic and CRUD operations
3. **UI Layer** (`src/ui/`) - CLI interface and user interaction

## Development

### Project Structure

```
src/
├── __init__.py
├── main.py                      # Application entry point
├── models/
│   ├── __init__.py
│   └── task.py                  # Task dataclass with validation
├── services/
│   ├── __init__.py
│   ├── task_service.py          # CRUD operations and business logic
│   └── id_generator.py          # Sequential ID generation
├── ui/
│   ├── __init__.py
│   ├── cli.py                   # CLI argument parsing and command routing
│   ├── formatter.py             # Table formatting and status indicators
│   └── messages.py              # Error/success message templates
└── utils/
    ├── __init__.py
    └── validators.py            # Field validation helpers
```

## License

MIT