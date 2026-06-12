"""
Git Assistant Module - Git operations and assistance for E.T.O.S ShellMate

Features:
- Commit message generation
- Merge conflict resolution
- PR description generation
- Repository analysis
"""

from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.prompt import Prompt, Confirm
from rich.table import Table
import subprocess
import os
import re
from typing import Dict, List, Optional, Tuple

console = Console()


def is_git_repo(directory: str = ".") -> bool:
    """Check if directory is a git repository."""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            cwd=directory,
            capture_output=True,
            text=True
        )
        return result.returncode == 0
    except Exception:
        return False


def git_command(args: List[str], directory: str = ".") -> Tuple[int, str, str]:
    """
    Execute a git command.

    Args:
        args: Git command arguments
        directory: Working directory

    Returns:
        Tuple of (exit_code, stdout, stderr)
    """
    try:
        result = subprocess.run(
            ["git"] + args,
            cwd=directory,
            capture_output=True,
            text=True
        )
        return result.returncode, result.stdout, result.stderr
    except Exception as e:
        return -1, "", str(e)


def get_status() -> Dict:
    """Get git repository status."""
    if not is_git_repo():
        return {"success": False, "error": "Not a git repository"}

    code, stdout, stderr = git_command(["status", "--porcelain"])

    changes = []
    for line in stdout.strip().split("\n"):
        if line:
            status = line[:2].strip()
            filepath = line[3:]
            changes.append({"status": status, "file": filepath})

    # Get branch info
    code, branch, _ = git_command(["branch", "--show-current"])
    current_branch = branch.strip()

    return {
        "success": True,
        "branch": current_branch,
        "changes": changes,
        "has_changes": bool(changes)
    }


def generate_commit_message(directory: str = ".") -> str:
    """
    Generate a conventional commit message from staged changes.

    Args:
        directory: Repository directory

    Returns:
        Generated commit message
    """
    from .ai_core import call_ai

    if not is_git_repo(directory):
        return "Not a git repository"

    # Get staged diff
    code, diff, stderr = git_command(["diff", "--cached"])

    if not diff:
        # Check for unstaged changes
        code, diff, _ = git_command(["diff"])
        if diff:
            return "No staged changes. Stage files with 'git add' first."
        return "No changes to commit."

    # Get recent commits for style
    code, recent, _ = git_command(["log", "--oneline", "-5"])

    prompt = f"""Generate a conventional commit message for these changes:

Git diff:
{diff[:5000]}

Recent commits (for style reference):
{recent}

Format: type(scope): description

Types: feat, fix, docs, style, refactor, test, chore

Provide ONLY the commit message, nothing else."""

    result = call_ai(prompt, max_tokens=200)

    if result["success"]:
        return result["content"].strip()

    return "Failed to generate commit message"


def get_merge_conflicts(directory: str = ".") -> List[Dict]:
    """
    Find files with merge conflicts.

    Args:
        directory: Repository directory

    Returns:
        List of files with conflicts
    """
    code, stdout, _ = git_command(["diff", "--name-only", "--diff-filter=U"])

    return [{"file": f.strip(), "path": os.path.join(directory, f.strip())}
            for f in stdout.strip().split("\n") if f.strip()]


def resolve_conflict_with_ai(filepath: str) -> Dict:
    """
    Use AI to suggest conflict resolution.

    Args:
        filepath: Path to file with conflicts

    Returns:
        Dictionary with resolution suggestion
    """
    from .ai_core import call_ai

    try:
        with open(filepath, "r") as f:
            content = f.read()
    except Exception as e:
        return {"success": False, "error": str(e)}

    # Check for conflict markers
    if "<<<<<<< " not in content:
        return {"success": False, "error": "No conflict markers found"}

    prompt = f"""Resolve this Git merge conflict:

File content with conflict markers:
{content}

Provide:
1. Analysis of the conflict
2. The best resolution (explain your reasoning)
3. The final resolved content (without conflict markers)

Format your response clearly with the resolved code at the end."""

    result = call_ai(prompt, max_tokens=4000)

    if result["success"]:
        # Try to extract resolved code
        resolved = extract_resolved_code(result["content"])

        return {
            "success": True,
            "analysis": result["content"],
            "resolved_code": resolved
        }

    return {"success": False, "error": result.get("error", "AI resolution failed")}


def extract_resolved_code(text: str) -> Optional[str]:
    """Extract resolved code from AI response."""
    # Look for code blocks
    pattern = r'```(?:\w*)\n(.*?)\n```'
    matches = re.findall(pattern, text, re.DOTALL)

    if matches:
        # Return the longest code block
        return max(matches, key=len).strip()

    return None


def generate_pr_description(directory: str = ".", base_branch: str = "main") -> str:
    """
    Generate a pull request description.

    Args:
        directory: Repository directory
        base_branch: Target branch for PR

    Returns:
        PR description
    """
    from .ai_core import call_ai

    if not is_git_repo(directory):
        return "Not a git repository"

    # Get current branch
    code, current, _ = git_command(["branch", "--show-current"])
    current_branch = current.strip()

    # Get commits between branches
    code, commits, _ = git_command([
        "log", f"{base_branch}..{current_branch}", "--oneline"
    ])

    if not commits:
        return f"No commits found between {base_branch} and {current_branch}"

    # Get diff summary
    code, diff, _ = git_command([
        "diff", f"{base_branch}...{current_branch}", "--stat"
    ])

    # Get file changes
    code, files, _ = git_command([
        "diff", f"{base_branch}...{current_branch}", "--name-only"
    ])

    prompt = f"""Generate a pull request description:

Branch: {current_branch} -> {base_branch}

Commits:
{commits}

Files changed:
{files}

Diff summary:
{diff}

Provide:
1. A clear title
2. Summary of changes
3. Key changes (bullet points)
4. Testing notes
5. Any breaking changes or migration notes

Format as markdown."""

    result = call_ai(prompt, max_tokens=1000)

    if result["success"]:
        return result["content"]

    return "Failed to generate PR description"


def analyze_repository(directory: str = ".") -> Dict:
    """
    Analyze repository structure and provide insights.

    Args:
        directory: Repository directory

    Returns:
        Analysis dictionary
    """
    from .ai_core import call_ai

    if not is_git_repo(directory):
        return {"success": False, "error": "Not a git repository"}

    # Get basic info
    code, remote, _ = git_command(["remote", "-v"])
    code, branches, _ = git_command(["branch", "-a"])
    code, last_commit, _ = git_command(["log", "-1", "--format=%H %s"])
    code, contributors, _ = git_command(["shortlog", "-sn"])

    # Get directory structure
    structure = []
    for root, dirs, files in os.walk(directory):
        # Skip .git and common ignore patterns
        dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', 'node_modules', 'venv', '.venv']]

        rel_path = os.path.relpath(root, directory)
        if rel_path != ".":
            structure.append(rel_path)

    prompt = f"""Analyze this Git repository:

Remote: {remote.split()[0] if remote else 'None'}
Branches: {branches}
Last commit: {last_commit}
Contributors: {contributors[:500]}
Directory structure: {', '.join(structure[:50])}

Provide:
1. Repository type/purpose
2. Architecture overview
3. Main components/modules
4. Technology stack
5. Any notable observations"""

    result = call_ai(prompt, max_tokens=1000)

    if result["success"]:
        return {
            "success": True,
            "analysis": result["content"],
            "remote": remote,
            "branches": branches,
            "last_commit": last_commit
        }

    return {"success": False, "error": result.get("error", "Analysis failed")}


def get_commit_history(directory: str = ".", limit: int = 10) -> List[Dict]:
    """
    Get recent commit history.

    Args:
        directory: Repository directory
        limit: Number of commits to retrieve

    Returns:
        List of commit info dictionaries
    """
    code, log, _ = git_command([
        "log", f"-{limit}", "--format=%H%n%h%n%s%n%an%n%ar%n---"
    ])

    commits = []
    for block in log.split("---"):
        if not block.strip():
            continue

        lines = block.strip().split("\n")
        if len(lines) >= 5:
            commits.append({
                "hash": lines[0],
                "short": lines[1],
                "message": lines[2],
                "author": lines[3],
                "date": lines[4]
            })

    return commits


def git_assistant_menu() -> None:
    """Display the git assistant menu."""
    from .display import info_panel, error_panel, success_panel, two_column_response

    while True:
        # Check if in git repo
        in_repo = is_git_repo()

        console.clear()
        console.print(Panel(
            "[bold]Git Assistant[/bold]\n\n" +
            ("[green]Git repository detected[/green]" if in_repo else "[yellow]Not in a git repository[/yellow]"),
            title="E.T.O.S Git Assistant",
            border_style="cyan"
        ))

        console.print("\n[bold]Options:[/bold]")
        console.print("  1. Status")
        console.print("  2. Generate Commit Message")
        console.print("  3. Resolve Conflicts")
        console.print("  4. Generate PR Description")
        console.print("  5. Analyze Repository")
        console.print("  6. Commit History")
        console.print("  7. Quick Git Commands")
        console.print("  8. Back\n")

        if not in_repo:
            console.print("[dim]Some options require a git repository[/dim]\n")

        choice = Prompt.ask("Select option", default="1")

        if choice == "1":
            status_flow()
        elif choice == "2":
            commit_message_flow()
        elif choice == "3":
            conflict_flow()
        elif choice == "4":
            pr_description_flow()
        elif choice == "5":
            analyze_repo_flow()
        elif choice == "6":
            history_flow()
        elif choice == "7":
            quick_git_flow()
        elif choice == "8":
            break


def status_flow() -> None:
    """Show git status."""
    console.print("\n[bold cyan]Git Status[/bold cyan]\n")

    status = get_status()

    if not status["success"]:
        error_panel(status.get("error", "Could not get status"))
        Prompt.ask("\nPress Enter to continue")
        return

    console.print(f"[bold]Branch:[/bold] [cyan]{status['branch']}[/cyan]")

    if status["has_changes"]:
        console.print(f"\n[yellow]Changes ({len(status['changes'])}):[/yellow]\n")

        table = Table(show_header=True)
        table.add_column("Status", width=6)
        table.add_column("File")

        for change in status["changes"]:
            table.add_row(change["status"], change["file"])

        console.print(table)
    else:
        console.print("\n[green]Working tree clean[/green]")

    # Show recent commit
    code, last, _ = git_command(["log", "-1", "--oneline"])
    if last:
        console.print(f"\n[dim]Last commit: {last.strip()}[/dim]")

    Prompt.ask("\nPress Enter to continue")


def commit_message_flow() -> None:
    """Generate commit message."""
    console.print("\n[bold cyan]Generate Commit Message[/bold cyan]\n")

    # Check for staged changes
    code, staged, _ = git_command(["diff", "--cached", "--stat"])

    if not staged:
        console.print("[yellow]No staged changes.[/yellow]")

        if Confirm.ask("Stage all changes?"):
            git_command(["add", "-A"])
            code, staged, _ = git_command(["diff", "--cached", "--stat"])

            if not staged:
                error_panel("No changes to commit")
                Prompt.ask("\nPress Enter to continue")
                return

    console.print("[dim]Staged changes:[/dim]")
    console.print(staged[:500])

    console.print("\n[cyan]Generating commit message...[/cyan]")

    message = generate_commit_message()

    console.print(f"\n[bold]Suggested message:[/bold]")
    console.print(Panel(message, border_style="green"))

    if Confirm.ask("\nUse this message?"):
        code, stdout, stderr = git_command(["commit", "-m", message])

        if code == 0:
            success_panel("Commit created!")
        else:
            error_panel(stderr or "Commit failed")

    elif Confirm.ask("Edit message?"):
        edited = Prompt.ask("Enter commit message", default=message)

        if Confirm.ask("Commit with this message?"):
            git_command(["commit", "-m", edited])

    Prompt.ask("\nPress Enter to continue")


def conflict_flow() -> None:
    """Handle merge conflicts."""
    console.print("\n[bold cyan]Resolve Merge Conflicts[/bold cyan]\n")

    conflicts = get_merge_conflicts()

    if not conflicts:
        success_panel("No merge conflicts found!")
        Prompt.ask("\nPress Enter to continue")
        return

    console.print(f"[yellow]Found {len(conflicts)} files with conflicts:[/yellow]\n")

    for i, c in enumerate(conflicts, 1):
        console.print(f"  {i}. {c['file']}")

    choice = Prompt.ask("\nSelect file to resolve", default="1")

    try:
        idx = int(choice) - 1
        if 0 <= idx < len(conflicts):
            filepath = conflicts[idx]["path"]

            console.print(f"\n[cyan]Analyzing {conflicts[idx]['file']}...[/cyan]")

            result = resolve_conflict_with_ai(filepath)

            if result["success"]:
                console.print(Panel(result["analysis"], title="AI Analysis", border_style="cyan"))

                if result.get("resolved_code"):
                    if Confirm.ask("\nApply AI resolution?"):
                        try:
                            with open(filepath, "w") as f:
                                f.write(result["resolved_code"])

                            # Stage the file
                            git_command(["add", conflicts[idx]["file"]])

                            success_panel("Conflict resolved and staged!")
                        except Exception as e:
                            error_panel(f"Failed to apply resolution: {e}")
                    else:
                        console.print("\n[dim]Consider using 'git mergetool' or editing manually[/dim]")
            else:
                error_panel(result.get("error", "Could not resolve conflict"))
    except (ValueError, IndexError):
        console.print("[red]Invalid selection[/red]")

    Prompt.ask("\nPress Enter to continue")


def pr_description_flow() -> None:
    """Generate PR description."""
    console.print("\n[bold cyan]Generate PR Description[/bold cyan]\n")

    if not is_git_repo():
        error_panel("Not in a git repository")
        Prompt.ask("\nPress Enter to continue")
        return

    # Get current and base branch
    code, current, _ = git_command(["branch", "--show-current"])
    current_branch = current.strip()

    base_branch = Prompt.ask("Base branch", default="main")

    console.print(f"\n[cyan]Generating PR description for {current_branch} -> {base_branch}...[/cyan]")

    description = generate_pr_description(base_branch=base_branch)

    console.print()
    info_panel("PR Description", description)

    Prompt.ask("\nPress Enter to continue")


def analyze_repo_flow() -> None:
    """Analyze repository."""
    console.print("\n[bold cyan]Repository Analysis[/bold cyan]\n")

    if not is_git_repo():
        error_panel("Not in a git repository")
        Prompt.ask("\nPress Enter to continue")
        return

    console.print("[cyan]Analyzing repository...[/cyan]")

    result = analyze_repository()

    if result["success"]:
        info_panel("Repository Analysis", result["analysis"])
    else:
        error_panel(result.get("error", "Analysis failed"))

    Prompt.ask("\nPress Enter to continue")


def history_flow() -> None:
    """Show commit history."""
    console.print("\n[bold cyan]Commit History[/bold cyan]\n")

    if not is_git_repo():
        error_panel("Not in a git repository")
        Prompt.ask("\nPress Enter to continue")
        return

    limit = Prompt.ask("Number of commits", default="10")
    try:
        limit = int(limit)
    except ValueError:
        limit = 10

    commits = get_commit_history(limit=limit)

    if commits:
        table = Table(show_header=True)
        table.add_column("Hash", width=8)
        table.add_column("Message", width=50)
        table.add_column("Author", width=15)
        table.add_column("Date")

        for c in commits:
            table.add_row(c["short"], c["message"][:50], c["author"], c["date"])

        console.print(table)
    else:
        console.print("[yellow]No commits found[/yellow]")

    Prompt.ask("\nPress Enter to continue")


def quick_git_flow() -> None:
    """Quick git commands."""
    console.print("\n[bold cyan]Quick Git Commands[/bold cyan]\n")

    if not is_git_repo():
        console.print("[yellow]Not in a git repository. Available commands are limited.[/yellow]\n")

    commands = {
        "1": ("git init", "Initialize repository"),
        "2": ("git add .", "Stage all changes"),
        "3": ("git status", "Show status"),
        "4": ("git pull", "Pull from remote"),
        "5": ("git push", "Push to remote"),
        "6": ("git stash", "Stash changes"),
        "7": ("git stash pop", "Apply stashed changes"),
        "8": ("git branch", "List branches"),
        "9": ("git log --oneline -10", "Recent commits"),
        "10": ("git remote -v", "Show remotes")
    }

    for num, (cmd, desc) in commands.items():
        console.print(f"  {num}. {desc} [dim]({cmd})[/dim]")

    choice = Prompt.ask("\nSelect command", default="3")

    if choice in commands:
        cmd, desc = commands[choice]
        console.print(f"\n[cyan]Executing: {cmd}[/cyan]\n")

        code, stdout, stderr = git_command(cmd.split()[1:])

        if stdout:
            console.print(stdout)
        if stderr and code != 0:
            console.print(f"[red]{stderr}[/red]")

        if code == 0 and not stdout and not stderr:
            console.print("[green]Success[/green]")
    else:
        console.print("[yellow]Invalid selection[/yellow]")

    Prompt.ask("\nPress Enter to continue")
