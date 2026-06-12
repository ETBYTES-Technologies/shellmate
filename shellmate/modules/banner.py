"""
Banner Module - Animated neon banner for E.T.O.S ShellMate

Renders the application startup banner with animated color cycling
using pyfiglet and Rich Live display.
"""

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.live import Live
from rich.align import Align
from rich import box
import pyfiglet
import time
import sys
import os

console = Console()

# Neon colors for animation cycle
NEON_COLORS = ['cyan', 'magenta', 'yellow', 'blue', 'cyan']

# Application metadata
APP_NAME = "E.T.O.S ShellMate"
APP_TAGLINE = "Your AI-Powered Terminal Companion"
VERSION = "1.0.0"


def get_banner_text(color: str = 'cyan') -> Text:
    """
    Generate the banner text with specified color.

    Args:
        color: Color name for the banner text

    Returns:
        Rich Text object with styled banner
    """
    try:
        # Try 'slant' font first, fall back to 'standard' if not available
        try:
            ascii_art = pyfiglet.figlet_format(APP_NAME, font="slant")
        except pyfiglet.FontNotFound:
            ascii_art = pyfiglet.figlet_format(APP_NAME, font="standard")

        return Text(ascii_art, style=f"bold {color}")
    except Exception:
        # Fallback if pyfiglet fails completely
        return Text(APP_NAME, style=f"bold {color}")


def animate_banner(duration: float = 3.0, cycles: int = 5) -> None:
    """
    Display animated color-cycling banner.

    Args:
        duration: Total animation duration in seconds
        cycles: Number of color cycles to complete
    """
    frame_delay = duration / (len(NEON_COLORS) * cycles)
    total_frames = int(duration / frame_delay)

    with Live(console=console, refresh_per_second=4) as live:
        for i in range(total_frames):
            color = NEON_COLORS[i % len(NEON_COLORS)]
            banner_text = get_banner_text(color)

            # Create the panel with the current colored banner
            panel = Panel(
                Align.center(banner_text),
                border_style=color,
                box=box.ROUNDED,
                padding=(1, 2)
            )

            live.update(panel)
            time.sleep(frame_delay)


def show_startup_screen(active_provider: str = "groq", active_model: str = "llama3-70b-8192") -> None:
    """
    Display the complete startup screen with animated banner and info.

    Args:
        active_provider: Currently active AI provider
        active_model: Currently active AI model
    """
    # Clear screen
    os.system('clear' if os.name == 'posix' else 'cls')

    # Show animated banner
    animate_banner(duration=2.0, cycles=3)

    # Show final banner in cyan
    console.print()
    banner_text = get_banner_text('cyan')
    final_panel = Panel(
        Align.center(banner_text),
        border_style='cyan',
        box=box.ROUNDED,
        padding=(1, 2)
    )
    console.print(final_panel)

    # Show tagline
    console.print()
    tagline = Text(APP_TAGLINE, style='dim italic')
    console.print(Align.center(tagline))

    # Show version and provider info
    console.print()
    info_text = Text()
    info_text.append("Version: ", style="dim")
    info_text.append(f"{VERSION}", style="bold cyan")
    info_text.append("  |  ", style="dim")
    info_text.append("Active: ", style="dim")
    info_text.append(f"{active_provider.capitalize()}", style="bold green")
    info_text.append("  |  ", style="dim")
    info_text.append("Model: ", style="dim")
    info_text.append(f"{active_model}", style="bold yellow")
    console.print(Align.center(info_text))

    # Prompt to continue
    console.print()
    continue_text = Text("Press any key to continue...", style="dim cyan")
    console.print(Align.center(continue_text))

    # Wait for keypress
    wait_for_keypress()


def wait_for_keypress() -> None:
    """Wait for user to press any key to continue."""
    try:
        # Try to use a simple input approach
        import termios
        import tty

        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(sys.stdin.fileno())
            sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    except (ImportError, AttributeError):
        # Fallback for environments without termios (like some Termux setups)
        try:
            input()
        except Exception:
            time.sleep(1)


def show_simple_banner(active_provider: str = "groq", active_model: str = "llama3-70b-8192") -> None:
    """
    Display a simpler, non-animated banner for slower terminals.

    Args:
        active_provider: Currently active AI provider
        active_model: Currently active AI model
    """
    # Clear screen
    os.system('clear' if os.name == 'posix' else 'cls')

    # Show static banner
    console.print()
    banner_text = get_banner_text('cyan')
    panel = Panel(
        Align.center(banner_text),
        border_style='cyan',
        box=box.ROUNDED,
        padding=(1, 2)
    )
    console.print(panel)

    # Show tagline
    console.print()
    tagline = Text(APP_TAGLINE, style='dim italic')
    console.print(Align.center(tagline))

    # Show version and provider info
    console.print()
    info_text = Text()
    info_text.append("Version: ", style="dim")
    info_text.append(f"{VERSION}", style="bold cyan")
    info_text.append("  |  ", style="dim")
    info_text.append("Active: ", style="dim")
    info_text.append(f"{active_provider.capitalize()}", style="bold green")
    info_text.append("  |  ", style="dim")
    info_text.append("Model: ", style="dim")
    info_text.append(f"{active_model}", style="bold yellow")
    console.print(Align.center(info_text))

    # Prompt to continue
    console.print()
    console.print(Align.center(Text("Press Enter to continue...", style="dim cyan")))
    try:
        input()
    except Exception:
        time.sleep(1)


def show_goodbye() -> None:
    """Display a goodbye message when exiting."""
    os.system('clear' if os.name == 'posix' else 'cls')

    goodbye_text = Text()
    try:
        ascii_art = pyfiglet.figlet_format("Goodbye!", font="slant")
        goodbye_text = Text(ascii_art, style="bold cyan")
    except Exception:
        goodbye_text = Text("Goodbye!", style="bold cyan")

    panel = Panel(
        Align.center(goodbye_text),
        subtitle="Thanks for using E.T.O.S ShellMate!",
        border_style='cyan',
        box=box.ROUNDED,
        padding=(1, 2)
    )
    console.print(panel)
    console.print()


if __name__ == "__main__":
    # Test the banner
    show_startup_screen()
