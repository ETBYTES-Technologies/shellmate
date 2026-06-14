"""
Menu Module - Main menu and navigation for E.T.O.S ShellMate

Handles:
- Main menu display
- Navigation between modules
- Direct command handling
"""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich.text import Text
from rich import box
import os
import json

console = Console()


def show_main_menu(active_provider: str = "groq", active_model: str = "llama3-70b-8192") -> str:
    """
    Display the main menu and get user selection.

    Args:
        active_provider: Currently active AI provider
        active_model: Currently active AI model

    Returns:
        User's menu selection
    """
    from .display import current_theme

    console.clear()

    # Build header
    header = f"[bold]E.T.O.S ShellMate - Main Menu[/bold]"
    active_info = f"Active: [cyan]{active_provider.capitalize()}[/cyan] | Model: [yellow]{active_model}[/yellow]"

    # Build menu table
    table = Table(
        show_header=True,
        box=box.ROUNDED,
        border_style=current_theme["primary"],
        padding=(0, 2)
    )

    table.add_column("AI ASSISTANT", style="cyan", width=35)
    table.add_column("DEVELOPMENT TOOLS", style="magenta", width=40)

    # Left column items
    left_items = [
        "1. Ask AI / Chat",
        "2. Voice Input",
        "3. Interactive Shell",
        "4. File Manager",
        "5. System Diagnostics",
        "6. Settings",
    ]

    # Right column items
    right_items = [
        "7. Generate Code",
        "8. Debug Error",
        "9. Code Review",
        "10. Git Assistant",
        "11. API Tester",
        "12. Package Manager",
    ]

    # Add rows
    for i in range(max(len(left_items), len(right_items))):
        left = left_items[i] if i < len(left_items) else ""
        right = right_items[i] if i < len(right_items) else ""
        table.add_row(left, right)

    # Display
    console.print(Panel(
        f"{header}\n{active_info}",
        border_style=current_theme["primary"],
        box=box.DOUBLE
    ))

    console.print(table)

    # Footer
    footer = Text()
    footer.append("Type a number, natural language command, or 'exit' to quit")
    console.print(f"\n[dim]{footer}[/dim]\n")

    # Get input
    prompt = Text("ShellMate >", style="bold cyan")
    user_input = Prompt.ask(prompt, default="")

    return user_input.strip()


def handle_menu_selection(selection: str) -> bool:
    """
    Handle user's menu selection.

    Args:
        selection: User input (number, command, or 'exit')

    Returns:
        True to continue, False to exit
    """
    from .ai_core import call_ai
    from .display import two_column_response, error_panel
    from .history import log_command

    # Handle exit
    if selection.lower() in ["exit", "quit", "q"]:
        return False

    # Handle numeric selection
    if selection.isdigit():
        return handle_numeric_selection(int(selection))

    # Handle natural language
    if selection:
        return handle_natural_language(selection)

    # Empty input - continue
    return True


def handle_numeric_selection(num: int) -> bool:
    """
    Handle numeric menu selection.

    Args:
        num: Menu option number

    Returns:
        True to continue
    """
    menu_handlers = {
        1: open_chat,
        2: open_voice,
        3: open_shell,
        4: open_file_manager,
        5: open_diagnostics,
        6: open_settings,
        7: open_code_gen,
        8: open_debugger,
        9: open_review,
        10: open_git,
        11: open_api_tester,
        12: open_package_manager,
        13: open_history,
    }

    handler = menu_handlers.get(num)

    if handler:
        handler()
    else:
        console.print("[yellow]Invalid option. Try again.[/yellow]")
        Prompt.ask("Press Enter to continue")

    return True


def handle_natural_language(input_text: str) -> bool:
    """
    Handle natural language input from main menu.

    Args:
        input_text: User's natural language input

    Returns:
        True to continue
    """
    from .shell import is_command, convert_nl_to_command, execute_command
    from .ai_core import call_ai
    from .display import two_column_response, error_panel
    from .history import log_command

    input_lower = input_text.lower()

    # Check for settings/config commands
    if any(word in input_lower for word in ["settings", "config", "configure", "setup"]):
        open_settings()
        return True

    # Check for history commands
    if "history" in input_lower:
        open_history()
        return True

    # Check for git commands
    if input_lower.startswith("git ") or "git status" in input_lower:
        open_git()
        return True

    # Check for file commands
    if any(input_lower.startswith(cmd) for cmd in ["ls", "cd", "cat", "find", "file"]):
        open_file_manager()
        return True

    # Check for code generation
    if any(word in input_lower for word in ["generate", "create code", "write code", "scaffold"]):
        open_code_gen()
        return True

    # Check for debug
    if any(word in input_lower for word in ["debug", "error", "fix"]):
        open_debugger()
        return True

    # Check if it looks like a shell command
    if is_command(input_text):
        console.print(f"\n[cyan]Executing: {input_text}[/cyan]\n")
        exit_code, stdout, stderr = execute_command(input_text)

        from .display import command_output_panel
        command_output_panel(input_text, stdout or stderr, exit_code)

        log_command(input_text, exit_code == 0, (stdout or stderr)[:200])
        Prompt.ask("\nPress Enter to continue")
        return True

    # Try NL to command conversion
    converted, params = convert_nl_to_command(input_text)

    if converted:
        console.print(f"\n[cyan]Executing: {converted}[/cyan]\n")
        exit_code, stdout, stderr = execute_command(converted)

        from .display import command_output_panel
        command_output_panel(converted, stdout or stderr, exit_code)

        log_command(converted, exit_code == 0, (stdout or stderr)[:200])
        Prompt.ask("\nPress Enter to continue")
        return True

    # Default: send to AI
    console.print("\n[cyan]Thinking...[/cyan]")

    result = call_ai(input_text)

    if result["success"]:
        # Get explanation
        from .ai_core import call_ai
        explain_result = call_ai(
            f"Briefly explain in 1-2 sentences: {result['content'][:200]}",
            max_tokens=100
        )

        explanation = explain_result.get("content", "") if explain_result.get("success") else ""

        two_column_response(result["content"], explanation)
        log_command(input_text, True, result["content"][:200])
    else:
        error_panel(result.get("error", "AI request failed"))

    Prompt.ask("\nPress Enter to continue")
    return True


# Menu handlers
def open_chat() -> None:
    """Open AI chat interface."""
    from .ai_core import call_ai
    from .display import two_column_response, error_panel
    from .history import log_command

    console.clear()
    console.print(Panel(
        "[bold]AI Chat[/bold]\n\n"
        "Ask anything. Type 'exit' to return to menu.\n"
        "[dim]'explain' after a response for more detail.[/dim]",
        title="E.T.O.S AI Assistant",
        border_style="cyan"
    ))

    conversation = []

    while True:
        console.print()
        user_input = Prompt.ask("[bold cyan]You[/bold cyan]")

        if user_input.lower() in ["exit", "quit", "back"]:
            break

        if not user_input:
            continue

        # Check for explain
        if user_input.lower() == "explain" and conversation:
            last_response = conversation[-1].get("content", "") if conversation else ""
            explain_result = call_ai(
                f"Explain in detail: {last_response[:500]}",
                max_tokens=500
            )
            if explain_result["success"]:
                console.print(f"\n[bold]Explanation:[/bold]\n{explain_result['content']}")
            continue

        console.print("\n[cyan]Thinking...[/cyan]")

        result = call_ai(user_input, conversation)

        if result["success"]:
            conversation.append({"role": "user", "content": user_input})
            conversation.append({"role": "assistant", "content": result["content"]})

            # Limit history
            if len(conversation) > 20:
                conversation = conversation[-20:]

            # Get brief explanation
            explain_result = call_ai(
                f"One sentence summary of this answer: {result['content'][:100]}",
                max_tokens=50
            )
            explanation = explain_result.get("content", "") if explain_result.get("success") else ""

            two_column_response(result["content"], explanation)
            log_command(user_input, True, result["content"][:200])
        else:
            error_panel(result.get("error", "Failed"))

        console.print()


def open_voice() -> None:
    """Open voice input mode."""
    from .voice import voice_input_flow, show_voice_setup_status

    console.clear()
    console.print(Panel(
        "[bold]Voice Input[/bold]\n\n"
        "Use your voice to interact with ShellMate.",
        title="E.T.O.S Voice Mode",
        border_style="cyan"
    ))

    # Check setup
    show_voice_setup_status()

    from rich.prompt import Confirm
    if not Confirm.ask("\nContinue with voice input?"):
        return

    text = voice_input_flow()

    if text:
        console.print(f"\n[cyan]You said: {text}[/cyan]")

        from .ai_core import call_ai
        from .display import two_column_response

        result = call_ai(text)

        if result["success"]:
            two_column_response(result["content"], "Response to your voice query")

            # Speak response
            from .voice import speak_text
            speak_text(result["content"][:500])

    Prompt.ask("\nPress Enter to continue")


def open_shell() -> None:
    """Open interactive shell."""
    from .shell import interactive_shell
    interactive_shell()


def open_file_manager() -> None:
    """Open file manager."""
    from .file_manager import file_manager_menu
    file_manager_menu()


def open_diagnostics() -> None:
    """Open system diagnostics."""
    from .termux_mgmt import diagnostics_flow
    diagnostics_flow()


def open_settings() -> None:
    """Open settings menu."""
    from .settings import settings_menu
    settings_menu()


def open_code_gen() -> None:
    """Open code generation menu."""
    from .code_gen import code_generation_menu
    code_generation_menu()


def open_debugger() -> None:
    """Open debugger menu."""
    from .debugger import debug_menu
    debug_menu()


def open_review() -> None:
    """Open code review menu."""
    from .review import review_menu
    review_menu()


def open_git() -> None:
    """Open git assistant."""
    from .git_assistant import git_assistant_menu
    git_assistant_menu()


def open_api_tester() -> None:
    """Open API tester."""
    from .display import info_panel, two_column_response
    from rich.syntax import Syntax

    console.clear()
    console.print(Panel(
        "[bold]API Tester[/bold]\n\n"
        "Test REST APIs and generate curl commands.",
        title="E.T.O.S API Tester",
        border_style="cyan"
    ))

    while True:
        console.print("\n[bold]Options:[/bold]")
        console.print("  1. Generate curl command")
        console.print("  2. Execute API call")
        console.print("  3. Analyze JSON response")
        console.print("  4. Back\n")

        choice = Prompt.ask("Select", default="1")

        if choice == "1":
            console.print("\n[dim]Describe your API request:[/dim]")
            description = Prompt.ask("Description (e.g., POST to users endpoint with name and email)")

            from .ai_core import call_ai
            result = call_ai(
                f"Generate a curl command for: {description}\n"
                f"Use example.com as placeholder. Show the full curl command.",
                max_tokens=500
            )

            if result["success"]:
                console.print()
                console.print(Panel(result["content"], title="Generated curl", border_style="green"))

        elif choice == "2":
            url = Prompt.ask("URL")
            method = Prompt.ask("Method", default="GET", choices=["GET", "POST", "PUT", "DELETE"])

            import requests

            try:
                if method == "GET":
                    resp = requests.get(url, timeout=10)
                elif method == "POST":
                    body = Prompt.ask("JSON body (optional)", default="")
                    resp = requests.post(url, json=json.loads(body) if body else {}, timeout=10)
                elif method == "PUT":
                    body = Prompt.ask("JSON body", default="{}")
                    resp = requests.put(url, json=json.loads(body), timeout=10)
                elif method == "DELETE":
                    resp = requests.delete(url, timeout=10)

                status_color = "green" if 200 <= resp.status_code < 300 else "red"
                console.print(f"\n[bold]Status:[/bold] [{status_color}]{resp.status_code}[/{status_color}]")

                try:
                    json_response = json.dumps(resp.json(), indent=2)
                    console.print(Panel(json_response, title="Response", border_style="cyan"))
                except Exception:
                    console.print(Panel(resp.text[:500], title="Response"))

            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")

        elif choice == "3":
            console.print("\n[dim]Paste JSON response. Enter twice when done:[/dim]")
            lines = []
            empty = 0
            while True:
                line = input()
                if line == "":
                    empty += 1
                    if empty >= 2:
                        break
                else:
                    empty = 0
                lines.append(line)

            json_text = "\n".join(lines)

            from .ai_core import call_ai
            result = call_ai(
                f"Analyze this JSON response and explain:\n1. Structure\n2. Key fields\n3. Any issues\n\n{json_text[:2000]}",
                max_tokens=500
            )

            if result["success"]:
                info_panel("JSON Analysis", result["content"])

        elif choice == "4":
            break


def open_package_manager() -> None:
    """Open package manager."""
    from .termux_mgmt import package_manager_flow
    package_manager_flow()


def open_history() -> None:
    """Open command history."""
    from .history import history_menu
    history_menu()


def settings_menu() -> None:
    """Display the main settings menu."""
    from .settings import load_config
    from .display import menu_panel

    while True:
        config = load_config()
        active = config.get("active_provider", "groq")

        console.clear()
        console.print(Panel(
            "[bold]Settings[/bold]",
            border_style="cyan"
        ))

        console.print("\n[bold]Options:[/bold]")
        console.print(f"  1. Groq Settings [dim]{'(Active)' if active == 'groq' else ''}[/dim]")
        console.print(f"  2. Gemini Settings [dim]{'(Active)' if active == 'gemini' else ''}[/dim]")
        console.print(f"  3. DeepSeek Settings [dim]{'(Active)' if active == 'deepseek' else ''}[/dim]")
        console.print("  4. Voice Settings")
        console.print("  5. Custom AI Prompt")
        console.print("  6. UI Theme")
        console.print("  7. View Current Config")
        console.print("  8. Back to Main Menu\n")

        choice = Prompt.ask("Select option", default="8")

        if choice == "1":
            from .settings import provider_settings_menu
            provider_settings_menu("groq")
        elif choice == "2":
            from .settings import provider_settings_menu
            provider_settings_menu("gemini")
        elif choice == "3":
            from .settings import provider_settings_menu
            provider_settings_menu("deepseek")
        elif choice == "4":
            from .settings import voice_settings_menu
            voice_settings_menu()
        elif choice == "5":
            from .settings import custom_prompt_menu
            custom_prompt_menu()
        elif choice == "6":
            from .settings import theme_menu
            theme_menu()
        elif choice == "7":
            from .settings import show_config
            show_config()
        elif choice == "8":
            break
