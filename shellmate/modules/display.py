"""
Display Module - Rich-powered two-column output formatter

This module provides beautiful, consistent UI components for E.T.O.S ShellMate.
All panels, tables, and outputs use Rich formatting with neon color themes.
"""

from rich.console import Console
from rich.panel import Panel
from rich.columns import Columns
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text
from rich.layout import Layout
from rich.style import Style
from rich import print as rprint
from typing import Optional, Tuple, List
import os

# Initialize console
console = Console()

# Theme color schemes
THEMES = {
    "neon_dark": {
        "primary": "#00ffff",      # Cyan
        "secondary": "#ff00ff",    # Magenta
        "accent": "#ffff00",       # Yellow
        "success": "#00ff00",      # Green
        "error": "#ff0000",        # Red
        "warning": "#ffa500",      # Orange
        "left_border": "#0066ff",  # Blue
        "right_border": "#00aa00", # Green
        "left_bg": "#001133",      # Dark blue tint
        "right_bg": "#220033",     # Dark purple tint
    },
    "ocean_blue": {
        "primary": "#0099ff",
        "secondary": "#00ccff",
        "accent": "#66ffff",
        "success": "#00ff88",
        "error": "#ff4444",
        "warning": "#ffaa00",
        "left_border": "#0077cc",
        "right_border": "#00aa77",
        "left_bg": "#001144",
        "right_bg": "#002244",
    },
    "matrix_green": {
        "primary": "#00ff00",
        "secondary": "#00cc00",
        "accent": "#88ff88",
        "success": "#00ff00",
        "error": "#ff3333",
        "warning": "#ffff00",
        "left_border": "#00aa00",
        "right_border": "#008800",
        "left_bg": "#001100",
        "right_bg": "#002200",
    },
    "sunset_orange": {
        "primary": "#ff6600",
        "secondary": "#ff9933",
        "accent": "#ffcc00",
        "success": "#00cc66",
        "error": "#ff3333",
        "warning": "#ffaa00",
        "left_border": "#ff5500",
        "right_border": "#ff8844",
        "left_bg": "#331100",
        "right_bg": "#441100",
    }
}

# Current theme (default: neon_dark)
current_theme = THEMES["neon_dark"]


def set_theme(theme_name: str) -> bool:
    """Set the current color theme.

    Args:
        theme_name: Name of the theme to apply

    Returns:
        True if theme exists, False otherwise
    """
    global current_theme
    if theme_name.lower() in {k.lower() for k in THEMES}:
        # Find the actual key (case-insensitive match)
        for key in THEMES:
            if key.lower() == theme_name.lower():
                current_theme = THEMES[key]
                return True
    return False


def get_theme_colors() -> dict:
    """Get current theme color dictionary."""
    return current_theme


def two_column_response(
    response: str,
    explanation: str,
    left_title: str = "RESPONSE",
    right_title: str = "EXPLANATION",
    code_language: Optional[str] = None,
    left_width: int = 70,
    right_width: int = 30
) -> None:
    """
    Display AI response in stunning two-column layout.

    Args:
        response: Main AI response (code, command output)
        explanation: Explanation/insights about the response
        left_title: Title for the left panel
        right_title: Title for the right panel
        code_language: If response is code, specify language for syntax highlighting
        left_width: Width percentage for left panel (default 70%)
        right_width: Width percentage for right panel (default 30%)
    """
    # Calculate panel widths
    total_width = console.width
    left_panel_width = int(total_width * (left_width / 100))
    right_panel_width = int(total_width * (right_width / 100))

    # Create left panel content
    left_content = []
    if code_language:
        # Syntax highlight the code
        try:
            syntax = Syntax(
                response,
                code_language,
                theme="monokai",
                line_numbers=True,
                word_wrap=True
            )
            left_panel = Panel(
                syntax,
                title=f"  {left_title}  ",
                border_style=current_theme["left_border"],
                padding=(1, 1),
                width=left_panel_width
            )
        except Exception:
            left_panel = Panel(
                response,
                title=f"  {left_title}  ",
                border_style=current_theme["left_border"],
                padding=(1, 1),
                width=left_panel_width
            )
    else:
        left_panel = Panel(
            response,
            title=f"  {left_title}  ",
            border_style=current_theme["left_border"],
            padding=(1, 1),
            width=left_panel_width
        )

    # Create right panel
    right_panel = Panel(
        explanation,
        title=f"  {right_title}  ",
        border_style=current_theme["right_border"],
        padding=(1, 1),
        width=right_panel_width
    )

    # Display columns side by side
    columns = Columns([left_panel, right_panel], expand=True)
    console.print(columns)


def info_panel(title: str, content: str, style: Optional[str] = None) -> None:
    """Display an information panel with consistent styling.

    Args:
        title: Panel title
        content: Panel content
        style: Optional border style color
    """
    border_style = style or current_theme["primary"]
    console.print(Panel(
        content,
        title=f"  {title}  ",
        border_style=border_style,
        padding=(1, 2)
    ))


def error_panel(message: str, suggestion: Optional[str] = None) -> None:
    """Display an error message in a styled panel.

    Args:
        message: Error message
        suggestion: Optional suggestion for fixing the error
    """
    content = f"[bold red]Error:[/bold red] {message}"
    if suggestion:
        content += f"\n\n[dim]Suggestion: {suggestion}[/dim]"

    console.print(Panel(
        content,
        title="  Error  ",
        border_style=current_theme["error"],
        padding=(1, 2)
    ))


def success_panel(message: str, details: Optional[str] = None) -> None:
    """Display a success message in a styled panel.

    Args:
        message: Success message
        details: Optional additional details
    """
    content = f"[bold green]Success:[/bold green] {message}"
    if details:
        content += f"\n\n{details}"

    console.print(Panel(
        content,
        title="  Success  ",
        border_style=current_theme["success"],
        padding=(1, 2)
    ))


def warning_panel(message: str, details: Optional[str] = None) -> None:
    """Display a warning message in a styled panel.

    Args:
        message: Warning message
        details: Optional additional details
    """
    content = f"[bold yellow]Warning:[/bold yellow] {message}"
    if details:
        content += f"\n\n{details}"

    console.print(Panel(
        content,
        title="  Warning  ",
        border_style=current_theme["warning"],
        padding=(1, 2)
    ))


def menu_panel(
    title: str,
    left_column: List[Tuple[str, str]],
    right_column: List[Tuple[str, str]],
    subtitle: Optional[str] = None,
    active_info: Optional[str] = None
) -> None:
    """Display a two-column menu panel.

    Args:
        title: Menu title
        left_column: List of (number, label) tuples for left column
        right_column: List of (number, label) tuples for right column
        subtitle: Optional subtitle below title
        active_info: Optional info about active provider/model
    """
    # Build header
    header_lines = [f"[bold]{title}[/bold]"]
    if active_info:
        header_lines.append(f"[dim]{active_info}[/dim]")

    # Build left column items
    left_items = []
    for num, label in left_column:
        left_items.append(f"  {num}. {label}")

    # Build right column items
    right_items = []
    for num, label in right_column:
        right_items.append(f"  {num}. {label}")

    # Calculate widths
    total_width = console.width
    col_width = (total_width - 4) // 2

    # Build the menu content using a table-like layout
    table = Table(
        show_header=False,
        show_edge=True,
        expand=True,
        border_style=current_theme["primary"],
        box=None
    )

    table.add_column("Left", width=col_width)
    table.add_column("Right", width=col_width)

    # Add header row
    if active_info:
        full_header = "\n".join(header_lines)
        table.add_row(full_header, "")

    # Add menu items
    max_rows = max(len(left_items), len(right_items))
    for i in range(max_rows):
        left = left_items[i] if i < len(left_items) else ""
        right = right_items[i] if i < len(right_items) else ""
        table.add_row(left, right)

    # Wrap in panel
    panel = Panel(
        table,
        title=f"  {title}  ",
        border_style=current_theme["primary"],
        padding=(0, 1)
    )

    console.print(panel)

    # Add footer instruction
    footer = "\\[Type a number, natural language command, or 'exit' to quit]"
    console.print(f"\n[dim]{footer}[/dim]\n")


def command_output_panel(
    command: str,
    output: str,
    exit_code: int = 0
) -> None:
    """Display command execution output in a styled panel.

    Args:
        command: The executed command
        output: Command output
        exit_code: Command exit code
    """
    # Determine border color based on exit code
    border_style = current_theme["success"] if exit_code == 0 else current_theme["error"]

    content = f"[bold]$ {command}[/bold]\n\n{output}"
    if exit_code != 0:
        content += f"\n\n[dim]Exit code: {exit_code}[/dim]"

    console.print(Panel(
        content,
        title="  Command Output  ",
        border_style=border_style,
        padding=(1, 1)
    ))


def code_panel(
    code: str,
    language: str,
    title: str = "Code",
    show_line_numbers: bool = True
) -> None:
    """Display syntax-highlighted code in a panel.

    Args:
        code: Source code to display
        language: Programming language for syntax highlighting
        title: Panel title
        show_line_numbers: Whether to show line numbers
    """
    try:
        syntax = Syntax(
            code,
            language,
            theme="monokai",
            line_numbers=show_line_numbers,
            word_wrap=True
        )
        console.print(Panel(
            syntax,
            title=f"  {title}  ",
            border_style=current_theme["accent"],
            padding=(1, 1)
        ))
    except Exception:
        # Fallback to plain text if syntax highlighting fails
        console.print(Panel(
            code,
            title=f"  {title}  ",
            border_style=current_theme["accent"],
            padding=(1, 1)
        ))


def table_display(
    title: str,
    headers: List[str],
    rows: List[List[str]],
    show_lines: bool = True
) -> None:
    """Display data in a formatted table.

    Args:
        title: Table title
        headers: Column headers
        rows: Data rows
        show_lines: Whether to show row separators
    """
    table = Table(
        title=title,
        border_style=current_theme["primary"],
        show_lines=show_lines,
        padding=(0, 1)
    )

    # Add columns
    for header in headers:
        table.add_column(header, style=current_theme["accent"])

    # Add rows
    for row in rows:
        table.add_row(*row)

    console.print(table)


def progress_message(message: str, color: str = None) -> None:
    """Display a progress/status message.

    Args:
        message: Status message
        color: Optional color override
    """
    style = color or current_theme["primary"]
    console.print(f"[{style}]*[/{style}] {message}")


def clear_screen() -> None:
    """Clear the terminal screen."""
    os.system('clear' if os.name == 'posix' else 'cls')


def print_divider(style: str = None) -> None:
    """Print a horizontal divider line.

    Args:
        style: Optional style color for the divider
    """
    color = style or current_theme["primary"]
    width = console.width
    console.print(Text("─" * width, style=color))


def styled_prompt(prompt: str, default: str = None) -> Text:
    """Create a styled prompt string.

    Args:
        prompt: Prompt text
        default: Default value to display

    Returns:
        Styled Text object
    """
    if default:
        return Text(f"{prompt} [{default}]: ", style=current_theme["primary"])
    return Text(f"{prompt}: ", style=current_theme["primary"])


def get_console() -> Console:
    """Get the global Console instance."""
    return console


def print_centered(text: str, style: str = None) -> None:
    """Print centered text.

    Args:
        text: Text to center
        style: Optional style
    """
    styled_text = Text(text, style=style or current_theme["accent"])
    console.print(styled_text, justify="center")
