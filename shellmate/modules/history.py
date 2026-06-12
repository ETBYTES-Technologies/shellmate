"""
History Module - Command history intelligence for E.T.O.S ShellMate

Features:
- Command logging
- Natural language search
- History statistics
- Command grouping
"""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt
from datetime import datetime
import json
import os
from typing import Dict, List, Optional

console = Console()

# History file path
HISTORY_DIR = os.path.expanduser("~/.shellmate")
HISTORY_FILE = os.path.join(HISTORY_DIR, "history.json")


def ensure_history_dir() -> None:
    """Ensure history directory exists."""
    os.makedirs(HISTORY_DIR, exist_ok=True)


def load_history() -> List[Dict]:
    """
    Load command history from file.

    Returns:
        List of command entries
    """
    ensure_history_dir()

    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return []

    return []


def save_history(history: List[Dict]) -> bool:
    """
    Save command history to file.

    Args:
        history: List of command entries

    Returns:
        True if successful
    """
    ensure_history_dir()

    try:
        with open(HISTORY_FILE, "w") as f:
            json.dump(history, f, indent=2)
        return True
    except Exception:
        return False


def log_command(command: str, success: bool, output_summary: str = "") -> None:
    """
    Log a command to history.

    Args:
        command: Command string
        success: Whether command succeeded
        output_summary: Brief summary of output
    """
    history = load_history()

    entry = {
        "timestamp": datetime.now().isoformat(),
        "command": command,
        "type": classify_command(command),
        "success": success,
        "output": output_summary[:200] if output_summary else ""
    }

    history.append(entry)

    # Keep only last 1000 entries
    if len(history) > 1000:
        history = history[-1000:]

    save_history(history)


def classify_command(cmd: str) -> str:
    """
    Classify the type of command.

    Args:
        cmd: Command string

    Returns:
        Command type string
    """
    if cmd.startswith("#"):
        return "comment"

    cmd = cmd.lower().strip()

    prefixes = {
        "python": ["python", "pip", "py"],
        "node": ["node", "npm", "npx", "yarn"],
        "git": ["git"],
        "docker": ["docker", "docker-compose"],
        "system": ["ls", "cd", "cat", "rm", "cp", "mv", "mkdir", "touch", "chmod", "chown"],
        "network": ["ping", "curl", "wget", "ip", "ifconfig", "netstat", "ssh"],
        "process": ["ps", "top", "kill", "pkill"],
        "text": ["grep", "sed", "awk", "cut", "sort", "uniq"],
        "archive": ["tar", "zip", "unzip", "gzip"],
        "disk": ["df", "du", "mount", "umount"],
        "termux": ["termux-", "pkg"],
        "ai": ["shellmate", "ai", "generate"]
    }

    for cmd_type, cmd_prefixes in prefixes.items():
        for prefix in cmd_prefixes:
            if cmd.startswith(prefix):
                return cmd_type

    return "other"


def search_history(query: str, limit: int = 50) -> List[Dict]:
    """
    Search command history with natural language.

    Args:
        query: Search query (can be natural language)
        limit: Maximum results to return

    Returns:
        List of matching history entries
    """
    history = load_history()

    # Parse natural language queries
    intent = parse_search_intent(query)

    results = []
    for entry in reversed(history):  # Most recent first
        if matches_intent(entry, intent):
            results.append(entry)

            if len(results) >= limit:
                break

    return results


def parse_search_intent(query: str) -> Dict:
    """
    Parse natural language query into search criteria.

    Args:
        query: Natural language search query

    Returns:
        Dictionary with search criteria
    """
    intent = {
        "keywords": [],
        "command_type": None,
        "success_only": False,
        "failed_only": False,
        "date_range": None,
        "date_desc": None
    }

    query = query.lower()

    # Time-related queries
    time_patterns = {
        "today": 1,
        "yesterday": 2,
        "this week": 7,
        "last week": 14,
        "this month": 30,
        "last month": 60,
    }

    for pattern, days in time_patterns.items():
        if pattern in query:
            intent["date_range"] = days
            intent["date_desc"] = pattern
            query = query.replace(pattern, "")

    # Success/failure queries
    if "failed" in query or "error" in query:
        intent["failed_only"] = True
        query = query.replace("failed", "").replace("error", "")

    if "successful" in query or "worked" in query:
        intent["success_only"] = True
        query = query.replace("successful", "").replace("worked", "")

    # Command type queries
    type_keywords = {
        "git": "git",
        "python": "python",
        "pip": "python",
        "node": "node",
        "npm": "node",
        "docker": "docker",
        "install": "install",
        "network": "network",
        "file": "system",
        "files": "system",
        "process": "process",
    }

    for keyword, cmd_type in type_keywords.items():
        if keyword in query:
            if cmd_type not in ["install"]:
                intent["command_type"] = cmd_type
            query = query.replace(keyword, "")

    # Action-based queries
    action_patterns = {
        "compress": ["tar", "zip", "gzip"],
        "install": ["install", "pip install", "apt install", "pkg install"],
        "run": ["python", "node", "./"],
        "edit": ["vim", "nano", "vi"],
        "delete": ["rm", "rmdir"],
        "copy": ["cp"],
        "move": ["mv"],
    }

    for action, keywords in action_patterns.items():
        if action in query:
            intent["keywords"].extend(keywords)
            query = query.replace(action, "")

    # Remaining words as keywords
    words = [w for w in query.split() if len(w) > 2]
    intent["keywords"].extend(words)

    # Remove duplicates
    intent["keywords"] = list(set(intent["keywords"]))

    return intent


def matches_intent(entry: Dict, intent: Dict) -> bool:
    """
    Check if a history entry matches search intent.

    Args:
        entry: History entry
        intent: Search intent criteria

    Returns:
        True if entry matches
    """
    # Check command type
    if intent["command_type"] and entry["type"] != intent["command_type"]:
        return False

    # Check success status
    if intent["success_only"] and not entry["success"]:
        return False

    if intent["failed_only"] and entry["success"]:
        return False

    # Check date range
    if intent["date_range"]:
        try:
            entry_date = datetime.fromisoformat(entry["timestamp"])
            cutoff = datetime.now() - __import__('datetime').timedelta(days=intent["date_range"])
            if entry_date < cutoff:
                return False
        except Exception:
            pass

    # Check keywords
    if intent["keywords"]:
        cmd_lower = entry["command"].lower()
        output_lower = entry.get("output", "").lower()

        keyword_match = any(
            kw in cmd_lower or kw in output_lower
            for kw in intent["keywords"]
        )

        if not keyword_match:
            return False

    return True


def get_history_stats() -> Dict:
    """
    Get statistics about command history.

    Returns:
        Dictionary with statistics
    """
    history = load_history()

    stats = {
        "total_commands": len(history),
        "successful": sum(1 for e in history if e["success"]),
        "failed": sum(1 for e in history if not e["success"]),
        "by_type": {},
        "most_common": [],
        "last_24h": 0,
        "last_7d": 0
    }

    # Count by type
    for entry in history:
        cmd_type = entry["type"]
        stats["by_type"][cmd_type] = stats["by_type"].get(cmd_type, 0) + 1

    # Recent counts
    now = datetime.now()
    day_ago = now - __import__('datetime').timedelta(days=1)
    week_ago = now - __import__('datetime').timedelta(days=7)

    for entry in history:
        try:
            entry_date = datetime.fromisoformat(entry["timestamp"])
            if entry_date > day_ago:
                stats["last_24h"] += 1
            if entry_date > week_ago:
                stats["last_7d"] += 1
        except Exception:
            continue

    # Most common commands
    from collections import Counter
    commands = [e["command"] for e in history]
    if commands:
        counter = Counter(commands)
        stats["most_common"] = counter.most_common(10)

    return stats


def clear_history() -> bool:
    """Clear all command history."""
    ensure_history_dir()

    try:
        with open(HISTORY_FILE, "w") as f:
            json.dump([], f)
        return True
    except Exception:
        return False


def history_menu() -> None:
    """Display the history menu."""
    from .display import info_panel

    while True:
        console.clear()
        console.print(Panel(
            "[bold]Command History[/bold]\n\n"
            "Search and analyze your command history.",
            title="E.T.O.S History",
            border_style="cyan"
        ))

        stats = get_history_stats()

        console.print(f"\n[dim]{stats['total_commands']} commands | "
                      f"{stats['last_24h']} today | "
                      f"{stats['last_7d']} this week[/dim]\n")

        console.print("[bold]Options:[/bold]")
        console.print("  1. Search History")
        console.print("  2. View Recent")
        console.print("  3. View Failed Commands")
        console.print("  4. View by Type")
        console.print("  5. Statistics")
        console.print("  6. Clear History")
        console.print("  7. Back\n")

        choice = Prompt.ask("Select option", default="1")

        if choice == "1":
            search_history_flow()
        elif choice == "2":
            view_recent_flow()
        elif choice == "3":
            view_failed_flow()
        elif choice == "4":
            view_by_type_flow()
        elif choice == "5":
            view_stats_flow()
        elif choice == "6":
            clear_history_flow()
        elif choice == "7":
            break


def search_history_flow() -> None:
    """Search history interactively."""
    console.print("\n[bold cyan]Search History[/bold cyan]\n")
    console.print("[dim]Examples: 'compress files', 'git yesterday', 'failed install'[/dim]\n")

    query = Prompt.ask("Search query")

    results = search_history(query)

    if results:
        console.print(f"\n[green]Found {len(results)} results:[/green]\n")

        table = Table(show_header=True)
        table.add_column("#", width=5)
        table.add_column("Date", width=12)
        table.add_column("Command", width=40)
        table.add_column("Status")

        for i, entry in enumerate(results[:30], 1):
            try:
                date = datetime.fromisoformat(entry["timestamp"]).strftime("%m/%d %H:%M")
            except Exception:
                date = "?"

            status = "[green]Done[/green]" if entry["success"] else "[red]Fail[/red]"

            table.add_row(str(i), date, entry["command"][:40], status)

        console.print(table)
    else:
        console.print("[yellow]No matching commands found[/yellow]")

    Prompt.ask("\nPress Enter to continue")


def view_recent_flow() -> None:
    """View recent commands."""
    console.print("\n[bold cyan]Recent Commands[/bold cyan]\n")

    limit = Prompt.ask("Number of commands", default="20")

    try:
        limit = int(limit)
    except ValueError:
        limit = 20

    history = load_history()

    recent = history[-limit:] if len(history) > limit else history

    table = Table(show_header=True)
    table.add_column("#", width=5)
    table.add_column("Time", width=16)
    table.add_column("Command", width=45)
    table.add_column("Type", width=10)
    table.add_column("Status")

    for i, entry in enumerate(reversed(recent), 1):
        try:
            time_str = datetime.fromisoformat(entry["timestamp"]).strftime("%m/%d %H:%M")
        except Exception:
            time_str = "?"

        status = "[green]Done[/green]" if entry["success"] else "[red]Fail[/red]"

        table.add_row(str(i), time_str, entry["command"][:45], entry["type"], status)

    console.print(table)
    Prompt.ask("\nPress Enter to continue")


def view_failed_flow() -> None:
    """View failed commands."""
    console.print("\n[bold cyan]Failed Commands[/bold cyan]\n")

    results = search_history("failed")

    if results:
        console.print(f"[yellow]{len(results)} failed commands[/yellow]\n")

        table = Table(show_header=True)
        table.add_column("#", width=5)
        table.add_column("Date", width=12)
        table.add_column("Command", width=50)
        table.add_column("Error")

        for i, entry in enumerate(results[:30], 1):
            try:
                date = datetime.fromisoformat(entry["timestamp"]).strftime("%m/%d %H:%M")
            except Exception:
                date = "?"

            error_summary = entry.get("output", "")[:30] if entry.get("output") else "-"

            table.add_row(str(i), date, entry["command"][:50], error_summary)

        console.print(table)
    else:
        console.print("[green]No failed commands found![/green]")

    Prompt.ask("\nPress Enter to continue")


def view_by_type_flow() -> None:
    """View commands by type."""
    console.print("\n[bold cyan]Commands by Type[/bold cyan]\n")

    history = load_history()

    # Group by type
    by_type = {}
    for entry in history:
        cmd_type = entry["type"]
        if cmd_type not in by_type:
            by_type[cmd_type] = []
        by_type[cmd_type].append(entry)

    # Show counts
    table = Table(show_header=True)
    table.add_column("Type", width=15)
    table.add_column("Count", width=10)
    table.add_column("Success Rate")

    for cmd_type, entries in sorted(by_type.items(), key=lambda x: -len(x[1])):
        count = len(entries)
        success = sum(1 for e in entries if e["success"])
        rate = f"{success/count*100:.0f}%" if count > 0 else "N/A"

        table.add_row(cmd_type, str(count), rate)

    console.print(table)

    # Ask if they want to view specific type
    view_type = Prompt.ask("\nView commands of type (Enter to skip)", default="")

    if view_type in by_type:
        entries = by_type[view_type][-20:]

        console.print(f"\n[bold]{view_type} commands:[/bold]\n")

        for entry in reversed(entries):
            status = "[green]Done[/green]" if entry["success"] else "[red]Fail[/red]"
            console.print(f"  {status} {entry['command']}")

    Prompt.ask("\nPress Enter to continue")


def view_stats_flow() -> None:
    """View history statistics."""
    console.print("\n[bold cyan]History Statistics[/bold cyan]\n")

    stats = get_history_stats()

    # Build stats display
    lines = [
        f"[bold]Total Commands:[/bold] {stats['total_commands']}",
        f"[bold]Successful:[/bold] [green]{stats['successful']}[/green]",
        f"[bold]Failed:[/bold] [red]{stats['failed']}[/red]",
        f"[bold]Last 24 hours:[/bold] {stats['last_24h']}",
        f"[bold]Last 7 days:[/bold] {stats['last_7d']}",
    ]

    console.print(Panel("\n".join(lines), title="Overview", border_style="cyan"))

    # Command type breakdown
    if stats["by_type"]:
        console.print("\n[bold]By Type:[/bold]\n")

        table = Table(show_header=False)
        table.add_column("Type", style="cyan")
        table.add_column("Count")

        for cmd_type, count in sorted(stats["by_type"].items(), key=lambda x: -x[1]):
            table.add_row(cmd_type, str(count))

        console.print(table)

    # Most common commands
    if stats["most_common"]:
        console.print("\n[bold]Most Common:[/bold]\n")

        for cmd, count in stats["most_common"]:
            console.print(f"  {count}x  {cmd[:50]}")

    Prompt.ask("\nPress Enter to continue")


def clear_history_flow() -> None:
    """Clear history with confirmation."""
    console.print("\n[bold cyan]Clear History[/bold cyan]\n")

    history = load_history()

    console.print(f"[yellow]This will delete {len(history)} history entries.[/yellow]")

    if Prompt.ask("Type 'DELETE' to confirm", default="") == "DELETE":
        if clear_history():
            console.print("[green]History cleared![/green]")
        else:
            console.print("[red]Failed to clear history[/red]")
    else:
        console.print("[dim]Cancelled[/dim]")

    Prompt.ask("\nPress Enter to continue")
