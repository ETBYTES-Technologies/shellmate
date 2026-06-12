"""
File Manager Module - Smart file operations for E.T.O.S ShellMate

Features:
- Smart file search
- Batch operations
- Content analysis
- Duplicate detection
- File viewing and editing
"""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.syntax import Syntax
from rich.prompt import Prompt, Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn
import os
import hashlib
import shutil
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta

console = Console()


def find_files(
    directory: str = ".",
    pattern: str = None,
    content_pattern: str = None,
    extension: str = None,
    modified_within: int = None,
    min_size: int = None,
    max_size: int = None
) -> List[Dict]:
    """
    Find files matching criteria.

    Args:
        directory: Search directory
        pattern: Filename pattern (glob)
        content_pattern: Content search pattern (regex)
        extension: File extension to match
        modified_within: Days since modification
        min_size: Minimum file size in bytes
        max_size: Maximum file size in bytes

    Returns:
        List of matching file info dictionaries
    """
    import fnmatch
    import glob

    matches = []

    # Build the search path
    if pattern:
        search_path = os.path.join(directory, "**", pattern)
        files = glob.glob(search_path, recursive=True)
    else:
        search_path = os.path.join(directory, "**", "*")
        files = glob.glob(search_path, recursive=True)

    # Filter for files only
    files = [f for f in files if os.path.isfile(f)]

    # Calculate time threshold
    time_threshold = None
    if modified_within:
        time_threshold = datetime.now() - timedelta(days=modified_within)
        time_threshold_ts = time_threshold.timestamp()

    for file_path in files:
        try:
            stat = os.stat(file_path)

            # Check extension
            if extension and not file_path.endswith(extension):
                continue

            # Check modification time
            if time_threshold and stat.st_mtime < time_threshold_ts:
                continue

            # Check size
            if min_size and stat.st_size < min_size:
                continue
            if max_size and stat.st_size > max_size:
                continue

            # Check content pattern
            if content_pattern:
                try:
                    with open(file_path, "r", errors="ignore") as f:
                        content = f.read()
                    if not re.search(content_pattern, content, re.IGNORECASE):
                        continue
                except Exception:
                    continue

            matches.append({
                "path": file_path,
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime),
                "extension": os.path.splitext(file_path)[1]
            })

        except Exception:
            continue

    return matches


def find_duplicates(directory: str = ".") -> List[Dict]:
    """
    Find duplicate files in a directory.

    Args:
        directory: Directory to scan

    Returns:
        List of duplicate groups with file info
    """
    console.print(f"[cyan]Scanning {directory} for duplicates...[/cyan]")

    hash_map = {}

    for root, dirs, files in os.walk(directory):
        for filename in files:
            filepath = os.path.join(root, filename)
            try:
                file_hash = calculate_file_hash(filepath)

                if file_hash not in hash_map:
                    hash_map[file_hash] = []

                hash_map[file_hash].append({
                    "path": filepath,
                    "size": os.path.getsize(filepath),
                    "modified": datetime.fromtimestamp(os.path.getmtime(filepath))
                })

            except Exception:
                continue

    # Filter to only duplicates
    duplicates = [
        {"hash": h, "files": files}
        for h, files in hash_map.items()
        if len(files) > 1
    ]

    return duplicates


def calculate_file_hash(filepath: str) -> str:
    """
    Calculate MD5 hash of a file.

    Args:
        filepath: Path to file

    Returns:
        Hexadecimal hash string
    """
    hash_md5 = hashlib.md5()

    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)

    return hash_md5.hexdigest()


def analyze_file_content(filepath: str) -> Dict:
    """
    Analyze content of a file using AI.

    Args:
        filepath: Path to file

    Returns:
        Dictionary with analysis results
    """
    from .ai_core import call_ai

    if not os.path.exists(filepath):
        return {"success": False, "error": "File not found"}

    try:
        with open(filepath, "r", errors="ignore") as f:
            content = f.read()
    except Exception as e:
        return {"success": False, "error": str(e)}

    # Limit content size
    max_chars = 10000
    if len(content) > max_chars:
        content = content[:max_chars] + "\n... (truncated)"

    prompt = f"""Analyze this file content and provide:
1. File type/purpose
2. Key content summary (3-5 points max)
3. Notable patterns or items (emails, URLs, functions, classes, etc.)
4. Any potential issues or suggestions

File: {os.path.basename(filepath)}
Content:
{content}"""

    result = call_ai(prompt, max_tokens=1000)

    if result["success"]:
        return {
            "success": True,
            "analysis": result["content"],
            "file": filepath,
            "size": len(content)
        }

    return {"success": False, "error": result.get("error", "Analysis failed")}


def extract_content_items(filepath: str, item_type: str) -> List[str]:
    """
    Extract specific items from a file.

    Args:
        filepath: Path to file
        item_type: Type of items to extract (emails, urls, functions, classes, todos)

    Returns:
        List of extracted items
    """
    patterns = {
        "emails": r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
        "urls": r'https?://[^\s<>"\']+[^\s<>"\'.,;:!?]',
        "ips": r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}',
        "functions_python": r'def\s+(\w+)\s*\(',
        "functions_js": r'function\s+(\w+)\s*\(|const\s+(\w+)\s*=\s*(?:async\s*)?\(|(\w+)\s*:\s*(?:async\s*)?function',
        "classes_python": r'class\s+(\w+)',
        "classes_js": r'class\s+(\w+)',
        "todos": r'(?:TODO|FIXME|XXX|HACK|BUG|NOTE)[:\s]+([^\n]+)',
        "imports_python": r'^import\s+(\w+)|from\s+(\w+)\s+import',
        "imports_js": r'import\s+.*?from\s+[\'"]([^\'"]+)[\'"]|require\s*\([\'"]([^\'"]+)[\'"]\)',
    }

    if item_type not in patterns:
        return []

    try:
        with open(filepath, "r", errors="ignore") as f:
            content = f.read()

        matches = re.findall(patterns[item_type], content, re.MULTILINE)

        # Flatten tuples from groups
        flattened = []
        for m in matches:
            if isinstance(m, tuple):
                flattened.extend([x for x in m if x])
            else:
                flattened.append(m)

        return list(set(flattened))

    except Exception:
        return []


def batch_rename(directory: str, pattern: str, replacement: str, dry_run: bool = True) -> List[Dict]:
    """
    Batch rename files matching a pattern.

    Args:
        directory: Directory containing files
        pattern: Pattern to match in filenames
        replacement: Replacement string
        dry_run: If True, only preview changes

    Returns:
        List of rename operations
    """
    operations = []

    for filename in os.listdir(directory):
        if pattern in filename:
            new_name = filename.replace(pattern, replacement)
            old_path = os.path.join(directory, filename)
            new_path = os.path.join(directory, new_name)

            if not dry_run and os.path.exists(new_path):
                operations.append({
                    "file": filename,
                    "new_name": new_name,
                    "success": False,
                    "error": "Target name already exists"
                })
                continue

            if not dry_run:
                try:
                    os.rename(old_path, new_path)
                    operations.append({
                        "file": filename,
                        "new_name": new_name,
                        "success": True
                    })
                except Exception as e:
                    operations.append({
                        "file": filename,
                        "new_name": new_name,
                        "success": False,
                        "error": str(e)
                    })
            else:
                operations.append({
                    "file": filename,
                    "new_name": new_name,
                    "success": None,
                    "dry_run": True
                })

    return operations


def file_manager_menu() -> None:
    """Display the file manager menu."""
    from .display import info_panel, error_panel, table_display, success_panel

    while True:
        console.clear()
        console.print(Panel(
            "[bold]File Manager[/bold]\n\n"
            "Smart file operations and content analysis.",
            title="E.T.O.S File Manager",
            border_style="cyan"
        ))

        console.print("\n[bold]Options:[/bold]")
        console.print("  1. Search Files")
        console.print("  2. Find Duplicates")
        console.print("  3. Analyze File")
        console.print("  4. Extract Content")
        console.print("  5. Batch Rename")
        console.print("  6. Browse Directory")
        console.print("  7. Back\n")

        choice = Prompt.ask("Select option", default="1")

        if choice == "1":
            search_files_flow()
        elif choice == "2":
            find_duplicates_flow()
        elif choice == "3":
            analyze_file_flow()
        elif choice == "4":
            extract_content_flow()
        elif choice == "5":
            batch_rename_flow()
        elif choice == "6":
            browse_directory_flow()
        elif choice == "7":
            break


def search_files_flow() -> None:
    """Flow for searching files."""
    console.print("\n[bold cyan]Smart File Search[/bold cyan]\n")

    directory = Prompt.ask("Directory", default=".")

    console.print("\n[dim]Search options (leave empty to skip):[/dim]")
    filename = Prompt.ask("Filename pattern", default="")
    content = Prompt.ask("Content contains", default="")
    extension = Prompt.ask("Extension (e.g. .py)", default="")

    modified = Prompt.ask("Modified within days", default="")
    modified = int(modified) if modified.isdigit() else None

    min_size_input = Prompt.ask("Min size (KB)", default="")
    min_size = int(min_size_input) * 1024 if min_size_input.isdigit() else None

    console.print("\n[cyan]Searching...[/cyan]")

    results = find_files(
        directory=directory,
        pattern=filename or None,
        content_pattern=content or None,
        extension=extension or None,
        modified_within=modified,
        min_size=min_size
    )

    if results:
        console.print(f"\n[green]Found {len(results)} files:[/green]\n")

        table = Table(show_header=True)
        table.add_column("File", width=50)
        table.add_column("Size", width=12)
        table.add_column("Modified")

        for r in results:
            size_str = format_size(r["size"])
            modified_str = r["modified"].strftime("%Y-%m-%d %H:%M")
            table.add_row(r["path"], size_str, modified_str)

        console.print(table)
    else:
        console.print("[yellow]No files matched criteria[/yellow]")

    Prompt.ask("\nPress Enter to continue")


def find_duplicates_flow() -> None:
    """Flow for finding duplicate files."""
    console.print("\n[bold cyan]Find Duplicate Files[/bold cyan]\n")

    directory = Prompt.ask("Directory to scan", default=".")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("[cyan]Scanning...", total=None)
        duplicates = find_duplicates(directory)
        progress.update(task, description="[green]Scan complete!")

    if duplicates:
        total_wasted = sum(
            (len(d["files"]) - 1) * d["files"][0]["size"]
            for d in duplicates
        )

        console.print(f"\n[yellow]Found {len(duplicates)} duplicate sets[/yellow]")
        console.print(f"[red]Wasted space: {format_size(total_wasted)}[/red]\n")

        for i, dup in enumerate(duplicates[:10], 1):  # Show first 10
            console.print(f"\n[bold]Duplicate #{i}[/bold]")
            table = Table(show_header=True)
            table.add_column("Path")
            table.add_column("Size")

            for f in dup["files"]:
                table.add_row(f["path"], format_size(f["size"]))

            console.print(table)

        if len(duplicates) > 10:
            console.print(f"\n[dim]... and {len(duplicates) - 10} more duplicate sets[/dim]")

        if Confirm.ask("\nDelete duplicates (keeping first of each set)?"):
            deleted = 0
            for dup in duplicates:
                for f in dup["files"][1:]:  # Skip first file
                    try:
                        os.remove(f["path"])
                        deleted += 1
                    except Exception as e:
                        console.print(f"[red]Failed to delete {f['path']}: {e}[/red]")

            success_panel(f"Deleted {deleted} duplicate files")
    else:
        success_panel("No duplicates found!")

    Prompt.ask("\nPress Enter to continue")


def analyze_file_flow() -> None:
    """Flow for analyzing file content."""
    console.print("\n[bold cyan]Analyze File Content[/bold cyan]\n")

    filepath = Prompt.ask("File path")

    if not os.path.exists(filepath):
        error_panel(f"File not found: {filepath}")
        Prompt.ask("Press Enter to continue")
        return

    console.print("\n[cyan]Analyzing file...[/cyan]")

    result = analyze_file_content(filepath)

    if result["success"]:
        info_panel(f"Analysis: {os.path.basename(filepath)}", result["analysis"])
    else:
        error_panel(result.get("error", "Analysis failed"))

    Prompt.ask("\nPress Enter to continue")


def extract_content_flow() -> None:
    """Flow for extracting content from file."""
    console.print("\n[bold cyan]Extract Content from File[/bold cyan]\n")

    filepath = Prompt.ask("File path")

    if not os.path.exists(filepath):
        error_panel(f"File not found: {filepath}")
        Prompt.ask("Press Enter to continue")
        return

    console.print("\nExtract options:")
    console.print("  1. Emails")
    console.print("  2. URLs")
    console.print("  3. IP Addresses")
    console.print("  4. Functions")
    console.print("  5. Classes")
    console.print("  6. TODOs/FIXMEs")
    console.print("  7. Imports")

    choice = Prompt.ask("Select type to extract", default="1")

    type_map = {
        "1": "emails",
        "2": "urls",
        "3": "ips",
        "4": "functions_python",
        "5": "classes_python",
        "6": "todos",
        "7": "imports_python"
    }

    item_type = type_map.get(choice, "emails")

    console.print(f"\n[cyan]Extracting {item_type}...[/cyan]")

    items = extract_content_items(filepath, item_type)

    if items:
        console.print(f"\n[green]Found {len(items)} items:[/green]\n")
        for item in items:
            console.print(f"  - {item}")
    else:
        console.print("[yellow]No items found[/yellow]")

    Prompt.ask("\nPress Enter to continue")


def batch_rename_flow() -> None:
    """Flow for batch renaming files."""
    console.print("\n[bold cyan]Batch Rename Files[/bold cyan]\n")

    directory = Prompt.ask("Directory", default=".")
    pattern = Prompt.ask("Pattern to find")
    replacement = Prompt.ask("Replace with", default="")

    # Preview first
    console.print("\n[cyan]Preview changes...[/cyan]\n")
    operations = batch_rename(directory, pattern, replacement, dry_run=True)

    if not operations:
        console.print("[yellow]No files match the pattern[/yellow]")
        Prompt.ask("\nPress Enter to continue")
        return

    table = Table(show_header=True)
    table.add_column("Current Name")
    table.add_column("New Name")

    for op in operations:
        table.add_row(op["file"], op["new_name"])

    console.print(table)

    if Confirm.ask("\nApply these changes?"):
        results = batch_rename(directory, pattern, replacement, dry_run=False)

        success_count = sum(1 for r in results if r.get("success"))
        console.print(f"\n[green]Renamed {success_count}/{len(results)} files[/green]")

    Prompt.ask("\nPress Enter to continue")


def browse_directory_flow() -> None:
    """Flow for browsing directory content."""
    console.print("\n[bold cyan]Browse Directory[/bold cyan]\n")

    directory = Prompt.ask("Directory", default=".")

    if not os.path.isdir(directory):
        error_panel(f"Not a directory: {directory}")
        Prompt.ask("Press Enter to continue")
        return

    # Collect directory info
    items = []

    try:
        for item in sorted(os.listdir(directory)):
            item_path = os.path.join(directory, item)
            is_dir = os.path.isdir(item_path)
            size = 0 if is_dir else os.path.getsize(item_path)
            modified = datetime.fromtimestamp(os.path.getmtime(item_path))

            items.append({
                "name": item,
                "is_dir": is_dir,
                "size": size,
                "modified": modified
            })
    except PermissionError:
        error_panel("Permission denied")
        Prompt.ask("Press Enter to continue")
        return

    # Separate and sort
    dirs = [i for i in items if i["is_dir"]]
    files = [i for i in items if not i["is_dir"]]

    console.print(f"\n[cyan]{directory}[/cyan]")
    console.print(f"[dim]{len(dirs)} directories, {len(files)} files[/dim]\n")

    table = Table(show_header=True)
    table.add_column("Name", style="cyan" if dirs else "white")
    table.add_column("Type", width=8)
    table.add_column("Size", width=12)
    table.add_column("Modified")

    # Add parent directory
    if directory != "/":
        table.add_row("..", "DIR", "", "")

    for d in dirs:
        table.add_row(f"[bold cyan]{d['name']}/[/bold cyan]", "DIR", "", d["modified"].strftime("%Y-%m-%d"))

    for f in files:
        table.add_row(f["name"], "FILE", format_size(f["size"]), f["modified"].strftime("%Y-%m-%d"))

    console.print(table)

    Prompt.ask("\nPress Enter to continue")


def format_size(size: int) -> str:
    """Format file size in human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024:
            return f"{size:.1f}{unit}"
        size /= 1024
    return f"{size:.1f}PB"
