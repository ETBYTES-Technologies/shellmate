"""
Shell Module - Interactive shell and command execution for E.T.O.S ShellMate

Features:
- Natural language to command conversion
- Command execution with output capture
- Contextual suggestions
- Error analysis and auto-fix
"""

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text
from rich.syntax import Syntax
import subprocess
import os
import re
from typing import Dict, Tuple, List, Optional

console = Console()

# Natural language command mappings
NL_COMMAND_PATTERNS = {
    # Disk and storage
    r"(show|display|what('s| is))?( the)? disk usage": "df -h",
    r"(show|display|list)?( the)? disk usage": "df -h",
    r"how much (disk|storage) space( is (left|available|free))?": "df -h",
    r"disk space": "df -h",

    # File finding
    r"find (all )?(large|big) files (over|larger than|bigger than) (\d+)(MB|GB|KB)?": "find . -size +{size}",
    r"find files (modified|changed) (in the last |within )?(\d+) (days?|hours?|minutes?)": "find . -mtime -{time}",
    r"find (.+) files": "find . -name '*{pattern}*'",

    # Memory and processes
    r"(what'?s?|show|display)?( is)?( eating| using)?( my)? (memory|ram)": "ps aux --sort=-%mem | head -10",
    r"(show|display|list)?( the)? top (\d+)?( cpu| memory| mem)?( consuming| using)? process": "ps aux --sort=-{sort}",
    r"(kill|stop|terminate) (the )?process (using|on) port (\d+)": "kill $(lsof -t -i:{port})",
    r"(show|display|list)?( all)? python process": "ps aux | grep python",
    r"(show|display|list)?( all)? (running)? process": "ps aux",

    # Network
    r"(what'?s?|what is|show|display)?( my)?( public)? ip( address)?": "curl -s ifconfig.me",
    r"ping (.+) (\d+)? times?": "ping -c {count} {host}",
    r"ping (.+)": "ping -c 5 {host}",
    r"(check|test)?( if)? port (\d+) is open (on|for) (.+)": "nc -zv {host} {port}",
    r"(trace|traceroute|tracert) (to )?(.+)": "traceroute {host}",
    r"(show|display|list)?( my)? network( info)?": "ifconfig || ip addr",

    # Compression
    r"compress (.+)": "tar -czf archive.tar.gz {path}",
    r"(create|make)?( a)? (zip|archive) (of|for) (.+)": "tar -czf archive.tar.gz {path}",
    r"(extract|unzip|unpack) (.+)": "tar -xzf {archive}",

    # Git
    r"(show|display|what'?s?)?( the)? git status": "git status",
    r"(show|display|list)?( the)? git log": "git log --oneline -10",
    r"git (diff|changes)": "git diff",
    r"(show|display|list)?( the)? current (git )?branch": "git branch --show-current",

    # File operations
    r"(show|display|cat|read) (.+)": "cat {file}",
    r"(list|ls|show)?( files| contents)?( in| of)?( the)? (current )?dir(ectory)?": "ls -la",
    r"(go|cd|change|switch) (to )?(the )?(.+) directory": "cd {dir}",
    r"(create|make) (a )?(new )?dir(ectory)? (.+)": "mkdir -p {dir}",
    r"(remove|delete|rm) (.+)": "rm -ri {path}",

    # System info
    r"(show|display|what('?s| is))?( the)? system info": "uname -a",
    r"(show|display|what('?s| is))?( the)? uptime": "uptime",
    r"(show|display|list)?( the)?( current)? user( name)?": "whoami",
    r"(show|display)?( the)? environment( variables)?": "env",

    # Package management
    r"(install|add) (.+)": "pip install {package}",
    r"(update|upgrade) (all )?(packages|dependencies)": "pip install --upgrade pip",
    r"(search|find) (for )?(package )?(.+)": "pip search {package}*",

    # Python
    r"run (.+\.py)": "python {script}",
    r"execute (.+)": "python {script}",

    # Services
    r"(start|stop|restart|status) (.+) service": "service {service} {action}",
}


def convert_nl_to_command(nl_input: str) -> Tuple[Optional[str], Dict[str, str]]:
    """
    Convert natural language input to shell command.

    Args:
        nl_input: Natural language input from user

    Returns:
        Tuple of (command, extracted_params)
    """
    nl_lower = nl_input.lower().strip()

    for pattern, command_template in NL_COMMAND_PATTERNS.items():
        match = re.search(pattern, nl_lower)
        if match:
            params = {}

            # Extract parameters from groups
            groups = match.groups()

            # Process based on command template
            if "{size}" in command_template:
                # Extract size number
                size_match = re.search(r"(\d+)(MB|GB|KB)?", nl_lower)
                if size_match:
                    size = size_match.group(1)
                    unit = size_match.group(2) or "M"
                    params["size"] = f"+{size}{unit[0].upper()}"
                    command = command_template.replace("{size}", params["size"])
                    return command, params

            elif "{time}" in command_template:
                # Extract time
                time_match = re.search(r"(\d+)\s*(days?|hours?|minutes?)", nl_lower)
                if time_match:
                    time_val = time_match.group(1)
                    unit = time_match.group(2)
                    if "day" in unit:
                        params["time"] = time_val
                    elif "hour" in unit:
                        params["time"] = str(int(time_val) / 24)
                    elif "minute" in unit:
                        params["time"] = str(int(time_val) / 1440)
                    command = command_template.replace("{time}", params["time"])
                    return command, params

            elif "{sort}" in command_template:
                if "memory" in nl_lower or "mem" in nl_lower:
                    params["sort"] = "-%mem"
                else:
                    params["sort"] = "-%cpu"
                return command_template.replace("{sort}", params["sort"]), params

            elif "{port}" in command_template:
                port_match = re.search(r"port (\d+)", nl_lower)
                if port_match:
                    params["port"] = port_match.group(1)
                    return command_template.replace("{port}", params["port"]), params

            elif "{host}" in command_template:
                # Extract host/domain
                host_match = re.search(r"(?:ping|trace|check|to)\s+([a-zA-Z0-9.-]+)", nl_lower)
                if host_match:
                    params["host"] = host_match.group(1)
                    command = command_template.replace("{host}", params["host"])
                    if "{count}" in command:
                        count_match = re.search(r"(\d+)\s*times?", nl_lower)
                        params["count"] = count_match.group(1) if count_match else "5"
                        command = command.replace("{count}", params["count"])
                    return command, params

            elif "{path}" in command_template:
                path_match = re.search(r"(?:compress|archive|zip)\s+(.+?)(?:\s*$|\s+to\s+)", nl_lower)
                if path_match:
                    params["path"] = path_match.group(1).strip()
                    return command_template.replace("{path}", params["path"]), params

            elif "{file}" in command_template:
                file_match = re.search(r"(?:show|cat|read|display)\s+(.+)", nl_lower)
                if file_match:
                    params["file"] = file_match.group(1).strip()
                    return command_template.replace("{file}", params["file"]), params

            elif "{dir}" in command_template:
                dir_match = re.search(r"(?:cd|go|change|switch)(?:\s+to)?\s+(.+?)(?:\s+dir)?", nl_lower)
                if not dir_match:
                    dir_match = re.search(r"(?:mkdir|create).*?dir.*?(\S+)", nl_lower)
                if dir_match:
                    params["dir"] = dir_match.group(1).strip()
                    return command_template.replace("{dir}", params["dir"]), params

            elif "{script}" in command_template:
                script_match = re.search(r"(?:run|execute)\s+(.+\.py)", nl_lower)
                if script_match:
                    params["script"] = script_match.group(1)
                    return command_template.replace("{script}", params["script"]), params

            elif "{package}" in command_template:
                pkg_match = re.search(r"(?:install|search)\s+(.+?)(?:\s*$|\s+package)", nl_lower)
                if pkg_match:
                    params["package"] = pkg_match.group(1).strip()
                    return command_template.replace("{package}", params["package"]), params

            elif "{action}" in command_template and "{service}" in command_template:
                action_match = re.search(r"(start|stop|restart|status)", nl_lower)
                service_match = re.search(r"\s+(\w+)\s+service", nl_lower)
                if action_match and service_match:
                    params["action"] = action_match.group(1)
                    params["service"] = service_match.group(1)
                    command = command_template.replace("{action}", params["action"])
                    return command.replace("{service}", params["service"]), params

            else:
                # No dynamic parameters, return as-is
                return command_template, params

    return None, {}


def execute_command(command: str, timeout: int = 60) -> Tuple[int, str, str]:
    """
    Execute a shell command and capture output.

    Args:
        command: Shell command to execute
        timeout: Maximum execution time in seconds

    Returns:
        Tuple of (exit_code, stdout, stderr)
    """
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=os.getcwd()
        )
        return result.returncode, result.stdout, result.stderr

    except subprocess.TimeoutExpired:
        return -1, "", "Command timed out"
    except Exception as e:
        return -1, "", str(e)


def get_contextual_suggestion() -> Optional[str]:
    """
    Get contextual suggestion based on current directory and state.

    Returns:
        Suggested command or None
    """
    cwd = os.getcwd()

    # Check for git repository
    if os.path.exists(os.path.join(cwd, ".git")):
        return "git status - See repository status"

    # Check for Python project
    if os.path.exists(os.path.join(cwd, "requirements.txt")):
        return "pip list - Show installed packages"

    if os.path.exists(os.path.join(cwd, "setup.py")):
        return "python setup.py --help - Show setup options"

    # Check for Node.js project
    if os.path.exists(os.path.join(cwd, "package.json")):
        return "npm list - Show npm packages"

    # Check for Go project
    if os.path.exists(os.path.join(cwd, "go.mod")):
        return "go mod tidy - Clean go modules"

    # Check for Rust project
    if os.path.exists(os.path.join(cwd, "Cargo.toml")):
        return "cargo build - Build Rust project"

    # Check for common files
    if os.path.exists(os.path.join(cwd, "README.md")):
        return "cat README.md - View project documentation"

    # Default suggestion
    return "ls -la - List files in current directory"


def is_command(input_str: str) -> bool:
    """
    Check if input looks like a shell command.

    Args:
        input_str: User input string

    Returns:
        True if input appears to be a command
    """
    # Common command prefixes
    command_prefixes = [
        "ls", "cd", "cat", "rm", "cp", "mv", "mkdir", "touch",
        "git", "python", "pip", "npm", "node", "go", "cargo",
        "grep", "find", "find", "awk", "sed", "curl", "wget",
        "tar", "zip", "unzip", "chmod", "chown", "sudo",
        "ps", "kill", "top", "htop", "df", "du", "free",
        "ping", "netstat", "ss", "ifconfig", "ip",
        "vim", "nano", "less", "more", "head", "tail",
        "echo", "export", "source", "alias"
    ]

    first_word = input_str.strip().split()[0] if input_str.strip() else ""
    return first_word in command_prefixes or first_word.endswith("/") or input_str.startswith("./")


def interactive_shell() -> None:
    """
    Run the interactive shell mode.

    Allows users to:
    - Type natural language commands
    - Type raw shell commands
    - Ask questions to AI
    - Execute with explanation
    """
    from .ai_core import call_ai, get_system_prompt
    from .display import two_column_response, error_panel, success_panel, command_output_panel
    from .history import log_command

    console.clear()
    console.print(Panel(
        "[bold]Interactive Shell Mode[/bold]\n\n"
        "Type commands or questions naturally.\n"
        "[dim]Commands are executed directly.[/dim]\n"
        "[dim]Questions are sent to AI.[/dim]\n"
        "[cyan]'exit' to return to menu[/cyan]",
        title="E.T.O.S Shell - Interactive Mode",
        border_style="cyan"
    ))

    # Show current directory
    console.print(f"\n[bold cyan]Current Directory:[/bold cyan] {os.getcwd()}\n")

    conversation_history = []

    while True:
        try:
            # Show suggestion
            suggestion = get_contextual_suggestion()
            if suggestion:
                console.print(f"[dim]Suggestion: {suggestion}[/dim]")

            # Get user input
            prompt_text = Text("ShellMate $ ", style="bold cyan")
            user_input = Prompt.ask(prompt_text).strip()

            if not user_input:
                continue

            # Check for exit
            if user_input.lower() in ["exit", "quit", "q"]:
                console.print("[cyan]Exiting shell mode...[/cyan]")
                break

            # Check for built-in commands
            if user_input.lower() in ["clear", "cls"]:
                console.clear()
                continue

            if user_input.lower() == "help":
                show_shell_help()
                continue

            # Check if 'explain' was requested
            explain_mode = user_input.lower().endswith(" explain")
            if explain_mode:
                user_input = user_input[:-8].strip()

            # Check if 'fix' was requested
            fix_mode = user_input.lower().endswith(" fix")
            if fix_mode:
                user_input = user_input[:-4].strip()

            # Try to convert NL to command
            converted_cmd, params = convert_nl_to_command(user_input)

            # Check if it's a direct command
            if is_command(user_input):
                # Execute as-is
                exit_code, stdout, stderr = execute_command(user_input)
                log_command(user_input, exit_code == 0, stdout[:200] if stdout else stderr[:200])

                command_output_panel(user_input, stdout or stderr, exit_code)

                if explain_mode and exit_code == 0:
                    # Get explanation
                    console.print("[cyan]Getting explanation...[/cyan]")
                    result = call_ai(f"Explain this command and its output:\nCommand: {user_input}\nOutput: {stdout}")

                    if result["success"]:
                        two_column_response(
                            stdout,
                            result["content"],
                            left_title="Command Output",
                            right_title="Explanation"
                        )
                    else:
                        console.print(f"[red]{result.get('error', 'Failed to get explanation')}[/red]")

                if fix_mode and exit_code != 0:
                    # Get fix suggestion
                    console.print("[cyan]Analyzing error and suggesting fix...[/cyan]")
                    result = call_ai(f"This command failed:\n{user_input}\nError: {stderr}\nSuggest a fix.")

                    if result["success"]:
                        two_column_response(
                            result["content"],
                            "Fix suggestion based on error analysis",
                            left_title="Suggested Fix"
                        )

            elif converted_cmd:
                # Execute converted command
                console.print(f"[dim]Executing: {converted_cmd}[/dim]")
                exit_code, stdout, stderr = execute_command(converted_cmd)
                log_command(converted_cmd, exit_code == 0, stdout[:200] if stdout else stderr[:200])

                command_output_panel(converted_cmd, stdout or stderr, exit_code)

                if explain_mode:
                    result = call_ai(f"Explain this command:\n{converted_cmd}\nOutput: {stdout}")

                    if result["success"]:
                        two_column_response(stdout, result["content"], left_title="Output", right_title="Explanation")

            else:
                # Send to AI
                console.print("[cyan]Thinking...[/cyan]")

                result = call_ai(user_input, conversation_history)

                if result["success"]:
                    # Add to conversation history
                    conversation_history.append({"role": "user", "content": user_input})
                    conversation_history.append({"role": "assistant", "content": result["content"]})

                    # Limit history
                    if len(conversation_history) > 10:
                        conversation_history = conversation_history[-10:]

                    # Get explanation
                    explanation_result = call_ai(
                        f"Provide a brief 1-2 sentence explanation of why you gave this answer: {result['content'][:200]}",
                        max_tokens=100
                    )

                    explanation = explanation_result.get("content", "") if explanation_result.get("success") else ""

                    two_column_response(result["content"], explanation)
                    log_command(user_input, True, result["content"][:200])
                else:
                    error_panel(result.get("error", "Failed to get AI response"))

        except KeyboardInterrupt:
            console.print("\n[yellow]Use 'exit' to leave shell mode[/yellow]")
            continue
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")


def show_shell_help() -> None:
    """Display help for shell mode."""
    from .display import info_panel

    help_text = """
[bold]Shell Mode Commands:[/bold]

[yellow]Natural Language:[/yellow]
  - "show disk usage"
  - "find large files over 100MB"
  - "what's using memory"
  - "ping google.com"
  - "compress this folder"

[yellow]Direct Commands:[/yellow]
  - ls, cd, cat, grep, python, etc.
  - Any shell command works directly

[yellow]Special Modifiers:[/yellow]
  - "command [u]explain[/u]" - Get explanation after running
  - "command [u]fix[/u]" - Get fix suggestions for failed commands

[yellow]Built-in:[/yellow]
  - "clear" - Clear screen
  - "exit" - Return to menu
  - "help" - Show this help
"""
    info_panel("Shell Help", help_text)
