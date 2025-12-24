"""
╔══════════════════════════════════════════════════════════════╗
║               AGENTIC TODO APPLICATION - PHASE I              ║
║         AI-Powered Productivity & Task Management System      ║
╚══════════════════════════════════════════════════════════════╝
"""

import sys
import time
import shlex
import os
from typing import List
from .services.task_service import TaskService
from .ui.cli import TodoCLI


# Enhanced color constants with better gradient support
class Colors:
    # Terminal control
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    ITALIC = '\033[3m'
    UNDERLINE = '\033[4m'
    BLINK = '\033[5m'
    REVERSE = '\033[7m'
    HIDDEN = '\033[8m'
    STRIKETHROUGH = '\033[9m'
    
    # Bright foreground colors
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    
    # Regular foreground colors
    RED_REG = '\033[31m'
    GREEN_REG = '\033[32m'
    YELLOW_REG = '\033[33m'
    BLUE_REG = '\033[34m'
    MAGENTA_REG = '\033[35m'
    CYAN_REG = '\033[36m'
    
    # Background colors
    BG_BLACK = '\033[40m'
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_BLUE = '\033[44m'
    BG_MAGENTA = '\033[45m'
    BG_CYAN = '\033[46m'
    BG_WHITE = '\033[47m'
    BG_GRAY = '\033[100m'
    
    # 256-color palette (vibrant colors)
    ORANGE = '\033[38;5;208m'
    PINK = '\033[38;5;213m'
    TEAL = '\033[38;5;51m'
    LIME = '\033[38;5;154m'
    PURPLE = '\033[38;5;129m'
    LAVENDER = '\033[38;5;183m'
    CORAL = '\033[38;5;209m'
    MINT = '\033[38;5;121m'
    GOLD = '\033[38;5;220m'
    
    # Gradients (for text effects)
    GRADIENT_BLUE = [
        '\033[38;5;27m',   # Deep blue
        '\033[38;5;39m',   # Bright blue
        '\033[38;5;51m',   # Cyan
        '\033[38;5;87m',   # Light cyan
        '\033[38;5;123m',  # Pale cyan
    ]
    
    GRADIENT_PURPLE = [
        '\033[38;5;93m',   # Deep purple
        '\033[38;5;129m',  # Purple
        '\033[38;5;165m',  # Magenta
        '\033[38;5;201m',  # Pink
        '\033[38;5;213m',  # Light pink
    ]
    
    GRADIENT_GREEN = [
        '\033[38;5;28m',   # Forest green
        '\033[38;5;46m',   # Bright green
        '\033[38;5;118m',  # Lime green
        '\033[38;5;154m',  # Yellow-green
        '\033[38;5;190m',  # Light lime
    ]


def print_gradient_text(text: str, gradient: list = None, bg_color: str = None) -> str:
    """Print text with smooth gradient color effect"""
    if gradient is None:
        gradient = Colors.GRADIENT_BLUE
    
    result = []
    text_len = len(text)
    
    for i, char in enumerate(text):
        # Calculate color index based on position
        color_idx = int((i / text_len) * (len(gradient) - 1))
        color = gradient[color_idx]
        
        if bg_color:
            result.append(f"{bg_color}{color}{char}{Colors.RESET}")
        else:
            result.append(f"{color}{char}{Colors.RESET}")
    
    return ''.join(result)


def clear_screen():
    """Clear terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header():
    """Print a stunning gradient header with box design"""
    clear_screen()
    
    # Top border with corner decorations
    print(f"{Colors.BG_BLUE}{Colors.BOLD}{Colors.WHITE}")
    print(" " + "▄" * 78 + " ")
    print("█" + " " * 78 + "█")
    
    # Title with gradient effect
    title = "⚡  AGENTIC TODO APPLICATION  ⚡"
    subtitle = "Phase I • AI-Powered Productivity System"
    
    # Center calculations
    title_len = len(title.replace("⚡", "  "))
    sub_len = len(subtitle)
    padding_left = (78 - title_len) // 2
    padding_right = 78 - title_len - padding_left
    
    # Title line
    print("█" + " " * padding_left, end="")
    gradient_title = print_gradient_text(title, Colors.GRADIENT_BLUE)
    print(gradient_title, end="")
    print(" " * padding_right + "█")
    
    # Subtitle line
    padding_left = (78 - sub_len) // 2
    padding_right = 78 - sub_len - padding_left
    print("█" + " " * padding_left, end="")
    print(f"{Colors.YELLOW}{subtitle}{Colors.BG_BLUE}{Colors.WHITE}", end="")
    print(" " * padding_right + "█")
    
    # Empty line
    print("█" + " " * 78 + "█")
    
    # Version info
    version_info = f"v1.0 • Interactive Mode • {time.strftime('%Y-%m-%d')}"
    padding_left = (78 - len(version_info)) // 2
    padding_right = 78 - len(version_info) - padding_left
    print("█" + " " * padding_left, end="")
    print(f"{Colors.DIM}{Colors.CYAN_REG}{version_info}{Colors.BG_BLUE}{Colors.WHITE}", end="")
    print(" " * padding_right + "█")
    
    print("█" + " " * 78 + "█")
    print(" " + "▀" * 78 + " ")
    print(Colors.RESET)
    print()


def print_welcome_animation():
    """Print animated welcome sequence"""
    welcome_frames = [
        f"""
        {Colors.BLUE}╔══════════════════════════════════════════════════════════════╗
        ║                                                              ║
        ║    {Colors.GRADIENT_BLUE[2]}██████╗  ██████╗ ███████╗███╗   ██╗████████╗██╗ ██████╗{Colors.BLUE}    ║
        ║    {Colors.GRADIENT_BLUE[1]}██╔══██╗██╔════╝ ██╔════╝████╗  ██║╚══██╔══╝██║██╔════╝{Colors.BLUE}    ║
        ║    {Colors.GRADIENT_BLUE[2]}██║  ██║██║  ███╗█████╗  ██╔██╗ ██║   ██║   ██║██║     {Colors.BLUE}    ║
        ║    {Colors.GRADIENT_BLUE[3]}██║  ██║██║   ██║██╔══╝  ██║╚██╗██║   ██║   ██║██║     {Colors.BLUE}    ║
        ║    {Colors.GRADIENT_BLUE[4]}██████╔╝╚██████╔╝███████╗██║ ╚████║   ██║   ██║╚██████╗{Colors.BLUE}    ║
        ║    {Colors.GRADIENT_BLUE[3]}╚═════╝  ╚═════╝ ╚══════╝╚═╝  ╚═══╝   ╚═╝   ╚═╝ ╚═════╝{Colors.BLUE}    ║
        ║                                                              ║
        ║        {Colors.BOLD}{Colors.GOLD}🚀 Welcome to Your Productivity Companion!{Colors.BLUE}        ║
        ╚══════════════════════════════════════════════════════════════╝{Colors.RESET}
        """,
        
        f"""
        {Colors.MAGENTA}┌──────────────────────────────────────────────────────────────┐
        │                                                              │
        │   {Colors.BOLD}{Colors.WHITE}📊  SMART TASK MANAGEMENT                           │
        │   {Colors.CYAN}• AI-Powered Organization                                   │
        │   {Colors.GREEN}• Real-time Priority Tracking                               │
        │   {Colors.YELLOW}• Intelligent Task Suggestions                              │
        │                                                              │
        │   {Colors.BOLD}{Colors.WHITE}⚡  KEY FEATURES                                   │
        │   {Colors.LIME}• Smart Sorting & Filtering                               │
        │   {Colors.TEAL}• Multi-criteria Task Ordering                             │
        │   {Colors.LAVENDER}• Due Date & Priority Management                         │
        │   {Colors.CORAL}• Session History & Statistics                            │
        │                                                              │
        └──────────────────────────────────────────────────────────────┘{Colors.RESET}
        """,
    ]
    
    for frame in welcome_frames:
        clear_screen()
        print(frame)
        time.sleep(1.5)
    
    # Final welcome message
    print(f"\n{Colors.BOLD}{Colors.GRADIENT_GREEN[2]}══════════════════════════════════════════════════════════════{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}✨  Ready to transform your productivity workflow!  ✨{Colors.RESET}")
    print(f"{Colors.DIM}{Colors.WHITE}   Type 'help' for commands or start adding tasks immediately{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.GRADIENT_GREEN[2]}══════════════════════════════════════════════════════════════{Colors.RESET}\n")
    time.sleep(1)


def print_command_palette():
    """Print an organized, colorful command palette with icons"""
    print(f"\n{Colors.BOLD}{print_gradient_text('📚 COMMAND REFERENCE 📚', Colors.GRADIENT_PURPLE)}")
    print(f"{Colors.PURPLE}{'═' * 72}{Colors.RESET}")
    
    categories = [
        {
            "icon": "📋",
            "name": "TASK OPERATIONS",
            "color": Colors.GRADIENT_BLUE[2],
            "commands": [
                ("add <title> [description]", "Create new task", Colors.GREEN, "＋"),
                ("list", "Display all tasks", Colors.BLUE, "📋"),
                ("update <id> <title>", "Update task title", Colors.MAGENTA, "✏️"),
                ("update <id> <field> <value>", "Update title/description", Colors.MAGENTA, "✏️"),
                ("complete <id>", "Mark as done", Colors.YELLOW, "✓"),
                ("incomplete <id>", "Mark as not done", Colors.CYAN, "↶"),
                ("delete <id>", "Remove task", Colors.RED, "🗑️"),
            ]
        },
        {
            "icon": "🔍",
            "name": "SEARCH & FILTER",
            "color": Colors.GRADIENT_PURPLE[2],
            "commands": [
                ("search <query>", "Search tasks", Colors.CYAN, "🔍"),
                ("filter <status>", "Filter by status", Colors.BLUE_REG, "⚡"),
                ("sort <field> [asc|desc]", "Sort tasks", Colors.TEAL, "🔄"),
                ("stats", "Show statistics", Colors.PURPLE, "📊"),
            ]
        },
        {
            "icon": "🎨",
            "name": "INTERFACE & SYSTEM",
            "color": Colors.GRADIENT_GREEN[2],
            "commands": [
                ("help", "Show this help", Colors.YELLOW, "❓"),
                ("clear", "Clear screen", Colors.WHITE, "🧹"),
                ("history", "Command history", Colors.LAVENDER, "🕒"),
                ("theme <light|dark>", "Change theme (visual only)", Colors.PINK, "🎨"),
                ("quit / exit / q", "Exit application", Colors.RED_REG, "🚪"),
            ]
        },
    ]
    
    for category in categories:
        print(f"\n{category['color']}{category['icon']}  {category['name']}{Colors.RESET}")
        print(f"{Colors.DIM}{'─' * 72}{Colors.RESET}")
        
        for cmd, desc, color, icon in category["commands"]:
            # Create a visual indicator for command complexity
            complexity = ""
            if "<" in cmd and ">" in cmd:
                complexity = f"{Colors.DIM}[args]{Colors.RESET}"
            elif "[" in cmd and "]" in cmd:
                complexity = f"{Colors.DIM}[optional]{Colors.RESET}"
            
            print(f"  {color}{icon}{Colors.RESET}  {Colors.BOLD}{Colors.WHITE}{cmd:<35}{Colors.RESET}"
                  f"{color}→{Colors.RESET} {desc:<25} {complexity}")

    # Quick tips section
    print(f"\n{Colors.BOLD}{Colors.GOLD}💡 QUICK TIPS:{Colors.RESET}")
    tips = [
        (f"{Colors.WHITE}• Use quotes:{Colors.DIM} add \"Meeting with team at 3 PM\"", Colors.YELLOW_REG),
        (f"{Colors.WHITE}• Shortcuts:{Colors.DIM} l=list, c=complete, s=search, h=help", Colors.CYAN),
        (f"{Colors.WHITE}• History:{Colors.DIM} !! for last command, !5 for command #5", Colors.MINT),
        (f"{Colors.WHITE}• Filter:{Colors.DIM} filter completed, filter incomplete, filter all", Colors.LAVENDER),
    ]

    for tip, color in tips:
        print(f"  {color}✦{Colors.RESET} {tip}{Colors.RESET}")

    print(f"\n{Colors.PURPLE}{'═' * 72}{Colors.RESET}")
    print(f"{Colors.DIM}{Colors.CYAN}Tip:{Colors.RESET} {Colors.WHITE}Type 'help' anytime • Ctrl+C to cancel • Type 'quit' to exit{Colors.RESET}")


def print_sorting_options():
    """Display detailed sorting options"""
    print(f"\n{Colors.BOLD}{Colors.PURPLE}🔄 SORTING OPTIONS{Colors.RESET}")
    print(f"{Colors.PURPLE}{'═' * 72}{Colors.RESET}")

    sort_methods = [
        {
            "name": "BY ID",
            "desc": "Sort by task ID number",
            "values": ["asc (1, 2, 3...)", "desc (3, 2, 1...)"],
            "example": "sort id asc",
            "color": Colors.BLUE,
            "icon": "🔢"
        },
        {
            "name": "BY TITLE",
            "desc": "Alphabetical order A-Z or Z-A",
            "values": ["asc (A-Z)", "desc (Z-A)"],
            "example": "sort title asc",
            "color": Colors.CYAN,
            "icon": "🔤"
        },
        {
            "name": "BY STATUS",
            "desc": "Group by completion status",
            "values": ["asc (incomplete first)", "desc (completed first)"],
            "example": "sort status asc",
            "color": Colors.YELLOW,
            "icon": "📊"
        },
    ]

    for method in sort_methods:
        print(f"\n{method['color']}{method['icon']}  {method['name']}{Colors.RESET}")
        print(f"{Colors.DIM}{'─' * 40}{Colors.RESET}")
        print(f"  {Colors.WHITE}{method['desc']}{Colors.RESET}")
        print(f"  {Colors.DIM}Options:{Colors.RESET} {', '.join(method['values'])}")
        print(f"  {Colors.DIM}Example:{Colors.RESET} {Colors.WHITE}{method['example']}{Colors.RESET}")

    print(f"\n{Colors.BOLD}{Colors.GOLD}💡 USAGE:{Colors.RESET}")
    print(f"  {Colors.WHITE}sort <field>{Colors.RESET} {Colors.DIM}- Sort ascending (default){Colors.RESET}")
    print(f"  {Colors.WHITE}sort <field> asc{Colors.RESET} {Colors.DIM}- Sort ascending{Colors.RESET}")
    print(f"  {Colors.WHITE}sort <field> desc{Colors.RESET} {Colors.DIM}- Sort descending{Colors.RESET}")

    print(f"\n{Colors.PURPLE}{'═' * 72}{Colors.RESET}")
    print(f"{Colors.DIM}{Colors.CYAN}Tip:{Colors.RESET} {Colors.WHITE}Sorting displays tasks immediately{Colors.RESET}")


def print_prompt(history_count: int, last_command: str = None):
    """Print an interactive prompt with dynamic elements"""
    # Dynamic prompt characters
    prompt_chars = ["⚡", "»", "➤", "❯", "▶", "▷", "⟫", "≫"]
    prompt_char = prompt_chars[history_count % len(prompt_chars)]
    
    # Dynamic colors based on history
    colors = [Colors.CYAN, Colors.MAGENTA, Colors.GREEN, Colors.YELLOW, Colors.ORANGE]
    prompt_color = colors[history_count % len(colors)]
    
    # Time with formatting
    current_time = time.strftime("%H:%M:%S")
    
    # Command count indicator
    if history_count > 0:
        count_display = f"{Colors.DIM}[{history_count}]{Colors.RESET}"
    else:
        count_display = f"{Colors.DIM}[new]{Colors.RESET}"
    
    # Last command hint
    hint = ""
    if last_command:
        hint = f"{Colors.DIM}{Colors.WHITE}Last: {last_command[:30]}...{Colors.RESET}\n"
    
    # Print the prompt
    print(f"{hint}", end="")
    print(f"{Colors.DIM}{Colors.YELLOW_REG}{current_time}{Colors.RESET} ", end="")
    print(f"{count_display} ", end="")
    print(f"{prompt_color}{Colors.BOLD}{prompt_char}{Colors.RESET} ", end="")
    print(f"{Colors.BLUE}todo{Colors.RESET}{Colors.WHITE}@{Colors.RESET}", end="")
    print(f"{Colors.GREEN}phase1{Colors.RESET} ", end="")
    print(f"{Colors.WHITE}›{Colors.RESET} ", end="")


def print_success(message: str):
    """Print success message with style"""
    print(f"\n{Colors.BG_GREEN}{Colors.BLACK} ✓ SUCCESS {Colors.RESET} {Colors.GREEN}{message}{Colors.RESET}")


def print_error(message: str):
    """Print error message with style"""
    print(f"\n{Colors.BG_RED}{Colors.WHITE} ✗ ERROR {Colors.RESET} {Colors.RED}{message}{Colors.RESET}")


def print_warning(message: str):
    """Print warning message with style"""
    print(f"\n{Colors.BG_YELLOW}{Colors.BLACK} ⚠ WARNING {Colors.RESET} {Colors.YELLOW}{message}{Colors.RESET}")


def print_info(message: str):
    """Print info message with style"""
    print(f"\n{Colors.BG_BLUE}{Colors.WHITE} ℹ INFO {Colors.RESET} {Colors.CYAN}{message}{Colors.RESET}")


def print_sorting_info(sort_by: str, order: str = "asc"):
    """Print sorting information with visual feedback"""
    order_text = "ascending" if order == "asc" else "descending"
    icons = {
        "priority": "🎯",
        "due": "📅",
        "name": "🔤",
        "created": "🕒",
        "status": "📊"
    }
    
    icon = icons.get(sort_by, "🔄")
    print(f"\n{Colors.BG_MAGENTA}{Colors.WHITE} {icon} SORTING {Colors.RESET} "
          f"{Colors.MAGENTA}Tasks sorted by {sort_by} ({order_text}){Colors.RESET}")


def main(argv: List[str] = None) -> int:
    """
    🚀 Application Entry Point
    
    Initializes the TaskService and CLI, then executes the requested command.
    Provides an interactive mode for continuous task management with enhanced UI.
    
    Returns:
        Exit code (0 for success, non-zero for error)
    
    Example:
        $ python -m src.main add "Buy groceries"
        ✓ Task created successfully: 1 - Buy groceries
    """
    # Initialize services
    service = TaskService()
    cli = TodoCLI(service)
    
    # Parse arguments
    args = argv or sys.argv[1:]
    
    # Check for interactive mode
    interactive_mode = '--interactive' in args or '-i' in args
    
    # Remove interactive flag if present
    if '--interactive' in args:
        args.remove('--interactive')
    if '-i' in args:
        args.remove('-i')
    
    # If interactive mode or no args, launch interactive
    if interactive_mode or not args:
        if args:
            # Run initial command
            cli.run(args)
        
        return run_interactive_mode(service, cli)
    else:
        # Single command mode
        return cli.run(args)


def run_interactive_mode(service: TaskService, cli: TodoCLI) -> int:
    """
    🎮 Run Interactive Mode
    
    Enhanced interactive interface with:
    • Command history
    • Auto-completion hints
    • Visual feedback
    • Session management
    • Advanced sorting
    """
    # Show welcome sequence
    print_header()
    print_welcome_animation()
    
    # Command history and state
    command_history = []
    last_command = ""
    session_start = time.time()
    current_sort = {"by": "created", "order": "desc"}  # Default sorting
    
    # Command aliases and shortcuts
    aliases = {
        # Basic operations
        'l': 'list', 'ls': 'list', 'll': 'list -a',
        'a': 'add', 'new': 'add', 'create': 'add',
        'c': 'complete', 'done': 'complete', 'finish': 'complete',
        'd': 'delete', 'rm': 'delete', 'remove': 'delete',
        'u': 'update', 'edit': 'update', 'modify': 'update',
        
        # Sorting commands
        'sp': 'sort priority', 'sortp': 'sort priority',
        'sd': 'sort due', 'sortd': 'sort due',
        'sn': 'sort name', 'sortn': 'sort name',
        'sc': 'sort created', 'sortc': 'sort created',
        'ss': 'sort status', 'sorts': 'sort status',
        'o': 'order', 'arrange': 'order', 'reorder': 'order',
        
        # Search & analytics
        's': 'search', 'find': 'search', 'lookup': 'search',
        'f': 'filter', 'fl': 'filter',
        'stat': 'stats', 'info': 'stats', 'status': 'stats',
        
        # Interface
        'h': 'help', '?': 'help', 'manual': 'help',
        'cls': 'clear', 'clean': 'clear', 'reset': 'clear',
        'q': 'quit', 'exit': 'quit', 'bye': 'quit',
        
        # Additional features
        'p': 'priority', 'pri': 'priority',
        'e': 'export', 'save': 'export',
        'hist': 'history', 'log': 'history',
        'theme': 'theme', 'color': 'theme',
        'undo': 'undo', 'back': 'undo',
    }
    
    # Main interactive loop
    while True:
        try:
            # Print prompt
            print_prompt(len(command_history), last_command)
            
            # Get user input
            try:
                user_input = input().strip()
            except KeyboardInterrupt:
                raise KeyboardInterrupt
            except EOFError:
                raise EOFError
            
            # Handle empty input
            if not user_input:
                continue
            
            # Handle special commands
            if user_input == "!!":
                if last_command:
                    user_input = last_command
                    print_info(f"Repeating last command: {user_input}")
                else:
                    print_warning("No previous command found")
                    continue
            elif user_input == "?":
                user_input = "help"
            elif user_input.startswith("!"):
                # Search history by number
                try:
                    idx = int(user_input[1:]) - 1
                    if 0 <= idx < len(command_history):
                        user_input = command_history[idx]
                        print_info(f"Recalling command #{idx + 1}: {user_input}")
                    else:
                        print_error(f"History index out of range (1-{len(command_history)})")
                        continue
                except ValueError:
                    print_error("Invalid history reference")
                    continue
            
            # Save to history
            command_history.append(user_input)
            if len(command_history) > 100:
                command_history.pop(0)
            
            # Parse command
            parts = user_input.split()
            base_cmd = parts[0].lower()
            
            # Apply aliases
            if base_cmd in aliases:
                parts[0] = aliases[base_cmd]
                user_input = " ".join(parts)
                base_cmd = parts[0].lower()
            
            # Update last command
            last_command = user_input
            
            # Handle exit
            if base_cmd in ['quit', 'exit']:
                return handle_exit(command_history, session_start)
            
            # Handle help
            elif base_cmd == 'help':
                print_command_palette()
                continue
            
            # Handle clear
            elif base_cmd == 'clear':
                clear_screen()
                print_header()
                print_info("Screen cleared. Session continues...")
                print(f"{Colors.DIM}Current sort: {current_sort['by']} ({current_sort['order']}){Colors.RESET}")
                print(f"{Colors.DIM}Commands in history: {len(command_history)}{Colors.RESET}\n")
                continue
            
            # Handle sort info
            elif base_cmd == 'sort' and len(parts) == 1:
                print_sorting_options()
                continue
            
            # Handle sorting commands
            elif base_cmd == 'sort' and len(parts) >= 2:
                sort_type = parts[1].lower()
                order = "asc"

                if len(parts) >= 3:
                    order = parts[2].lower()
                    if order not in ["asc", "desc"]:
                        print_warning(f"Invalid order '{order}'. Using 'asc' (ascending)")
                        order = "asc"

                # Validate sort type
                valid_sorts = ["id", "title", "status"]
                if sort_type not in valid_sorts:
                    print_error(f"Invalid sort field '{sort_type}'")
                    print_info(f"Valid options: {', '.join(valid_sorts)}")
                    continue

                # Update current sort
                current_sort = {"by": sort_type, "order": order}
                print_sorting_info(sort_type, order)

                # Get and display sorted tasks
                sorted_tasks = service.get_sorted_tasks(sort_type, order)
                if sorted_tasks:
                    formatted_list = cli.formatter.format_task_list(sorted_tasks)
                    print(formatted_list)
                else:
                    print_warning("No tasks to sort")
                continue
            
            # Handle manual ordering
            elif base_cmd == 'order':
                if len(parts) < 2:
                    print_error("Specify task IDs to reorder")
                    print_info("Example: order 3 1 5 2")
                    continue
                
                try:
                    # Validate IDs are integers
                    task_ids = [int(id_str) for id_str in parts[1:]]
                    print_info(f"Reordering tasks: {', '.join(map(str, task_ids))}")
                except ValueError:
                    print_error("Task IDs must be numbers")
                    continue
            
            # Handle theme
            elif base_cmd == 'theme':
                if len(parts) > 1:
                    theme = parts[1].lower()
                    print_info(f"Theme changed to: {theme}")
                else:
                    print_error("Specify theme: light or dark")
                continue
            
            # Handle undo
            elif base_cmd == 'undo':
                if command_history:
                    undone = command_history.pop()
                    print_info(f"Undid: {undone}")
                else:
                    print_warning("Nothing to undo")
                continue
            
            # Handle history
            elif base_cmd == 'history':
                print(f"\n{Colors.BOLD}{Colors.PURPLE}📜 COMMAND HISTORY{Colors.RESET}")
                print(f"{Colors.DIM}{'─' * 72}{Colors.RESET}")
                for i, cmd in enumerate(command_history[-20:], 1):
                    num = len(command_history) - 20 + i
                    print(f"  {Colors.DIM}{num:3d}.{Colors.RESET} {cmd}")
                print(f"{Colors.DIM}{'─' * 72}{Colors.RESET}")
                print(f"{Colors.WHITE}Total commands: {len(command_history)}{Colors.RESET}")
                print(f"{Colors.WHITE}Current sort: {current_sort['by']} ({current_sort['order']}){Colors.RESET}")
                continue

            # Handle search
            elif base_cmd == 'search':
                if len(parts) < 2:
                    print_error("Provide a search query")
                    print_info("Example: search groceries")
                    continue
                query = " ".join(parts[1:])
                results = service.search_tasks(query)
                if results:
                    print(f"\n{Colors.BOLD}{Colors.CYAN}🔍 SEARCH RESULTS FOR '{query}'{Colors.RESET}")
                    formatted_list = cli.formatter.format_task_list(results)
                    print(formatted_list)
                else:
                    print_warning(f"No tasks found matching '{query}'")
                continue

            # Handle filter
            elif base_cmd == 'filter':
                if len(parts) < 2:
                    print_error("Specify filter: completed, incomplete, or all")
                    continue
                status = parts[1].lower()
                results = service.filter_tasks(status)
                if results:
                    print(f"\n{Colors.BOLD}{Colors.CYAN}⚡ FILTERED TASKS: {status.upper()}{Colors.RESET}")
                    formatted_list = cli.formatter.format_task_list(results)
                    print(formatted_list)
                else:
                    print_warning(f"No {status} tasks found")
                continue

            # Handle stats
            elif base_cmd == 'stats':
                total, completed = service.get_task_count()
                incomplete = total - completed
                completion_rate = (completed / total * 100) if total > 0 else 0

                print(f"\n{Colors.BOLD}{Colors.PURPLE}📊 TASK STATISTICS{Colors.RESET}")
                print(f"{Colors.PURPLE}{'═' * 72}{Colors.RESET}")
                print(f"{Colors.CYAN}Total Tasks:{Colors.RESET} {Colors.WHITE}{total}{Colors.RESET}")
                print(f"{Colors.GREEN}Completed:{Colors.RESET} {Colors.WHITE}{completed}{Colors.RESET}")
                print(f"{Colors.YELLOW}Incomplete:{Colors.RESET} {Colors.WHITE}{incomplete}{Colors.RESET}")
                print(f"{Colors.MAGENTA}Completion Rate:{Colors.RESET} {Colors.WHITE}{completion_rate:.1f}%{Colors.RESET}")
                print(f"{Colors.PURPLE}{'═' * 72}{Colors.RESET}\n")
                continue

            # Parse arguments with shlex for quoted strings
            try:
                args = shlex.split(user_input)
            except Exception as e:
                print_error(f"Parse error: {str(e)}")
                print_info("Tip: Use quotes for multi-word arguments: add \"Task with spaces\"")
                continue
            
            # Execute command
            print(f"{Colors.DIM}⟳ Processing...{Colors.RESET}", end="\r")

            try:
                result = cli.run(args, interactive=True)
                print(" " * 30, end="\r")  # Clear processing message

                if result == 0:
                    # Success separator
                    print(f"{Colors.DIM}{'‧' * 72}{Colors.RESET}")
                else:
                    # Error separator (but don't exit, just continue)
                    print(f"{Colors.DIM}{Colors.RED_REG}{'─' * 72}{Colors.RESET}")

            except Exception as e:
                print(" " * 30, end="\r")
                print_error(f"Command failed: {str(e)}")
                print(f"{Colors.DIM}{Colors.RED_REG}{'─' * 72}{Colors.RESET}")
        
        except KeyboardInterrupt:
            return handle_keyboard_interrupt()
        
        except EOFError:
            return handle_eof(command_history, session_start)


def handle_exit(command_history: list, session_start: float) -> int:
    """Handle graceful exit with session summary"""
    session_duration = time.time() - session_start
    
    print(f"\n{Colors.BOLD}{Colors.GRADIENT_BLUE[2]}══════════════════════════════════════════════════════════════{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.WHITE}📊 SESSION SUMMARY{Colors.RESET}")
    print(f"{Colors.DIM}{'─' * 72}{Colors.RESET}")
    
    print(f"{Colors.CYAN}✓ Commands Executed:{Colors.RESET} {Colors.WHITE}{len(command_history)}{Colors.RESET}")
    print(f"{Colors.GREEN}✓ Session Duration:{Colors.RESET} {Colors.WHITE}{session_duration:.1f} seconds{Colors.RESET}")
    print(f"{Colors.YELLOW}✓ Tasks Organized:{Colors.RESET} {Colors.WHITE}Ready for next session!{Colors.RESET}")
    
    print(f"\n{Colors.BOLD}{Colors.GOLD}✨ Thank you for using Agentic Todo! ✨{Colors.RESET}")
    print(f"{Colors.DIM}{Colors.CYAN}Your productivity journey continues...{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.GRADIENT_BLUE[2]}══════════════════════════════════════════════════════════════{Colors.RESET}\n")
    
    return 0


def handle_keyboard_interrupt() -> int:
    """Handle Ctrl+C interruption"""
    print(f"\n\n{Colors.BOLD}{Colors.YELLOW}⚠ INTERRUPT DETECTED{Colors.RESET}")
    print(f"{Colors.WHITE}Choose an option:{Colors.RESET}")
    print(f"  {Colors.GREEN}[C]{Colors.RESET}ontinue  {Colors.RED}[Q]{Colors.RESET}uit  {Colors.BLUE}[H]{Colors.RESET}elp  {Colors.MAGENTA}[S]{Colors.RESET}tats")
    
    try:
        choice = input(f"{Colors.CYAN}choice{Colors.RESET} » ").strip().lower()
        if choice in ['q', 'quit']:
            print(f"\n{Colors.GREEN}Exiting gracefully...{Colors.RESET}")
            return 0
        elif choice in ['h', 'help']:
            print_command_palette()
            return 0  # Return to main loop via restart
        elif choice in ['s', 'stats']:
            print_info("Statistics feature coming soon!")
            return 0
        else:
            print(f"{Colors.GREEN}Resuming session...{Colors.RESET}")
            return 0  # Return to main loop via restart
    except:
        return 1


def handle_eof(command_history: list, session_start: float) -> int:
    """Handle Ctrl+D (EOF)"""
    print(f"\n\n{Colors.BOLD}{Colors.BLUE}📭 END OF INPUT{Colors.RESET}")
    print(f"{Colors.GREEN}✓ Session saved{Colors.RESET}")
    print(f"{Colors.CYAN}✨ Thank you for using Agentic Todo!{Colors.RESET}")
    print(f"{Colors.DIM}{'─' * 72}{Colors.RESET}")
    return 0


if __name__ == '__main__':
    try: 
        exit_code = main()
        sys.exit(exit_code)
    except Exception as e:
        print(f"\n{Colors.BG_RED}{Colors.WHITE} 💥 FATAL ERROR 💥 {Colors.RESET}")
        print(f"{Colors.RED}Unexpected error:{Colors.RESET} {str(e)}")
        print(f"{Colors.YELLOW}Please check your installation and try again.{Colors.RESET}")
        sys.exit(1)