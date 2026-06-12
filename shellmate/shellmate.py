#!/usr/bin/env python3
"""
E.T.O.S ShellMate - AI-Powered Terminal Assistant for Termux

Main entry point for the application.
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.banner import show_startup_screen, show_goodbye
from modules.menu import show_main_menu, handle_menu_selection
from modules.settings import load_config, get_active_provider_info
from modules.display import set_theme, get_console


def main():
    """Main application entry point."""
    try:
        # Load configuration
        config = load_config()

        # Set theme
        theme = config.get("theme", "neon_dark")
        set_theme(theme)

        # Get active provider info
        active_info = get_active_provider_info()
        active_provider = active_info.get("provider", "groq")
        active_model = active_info.get("model", "llama3-70b-8192")

        # Show startup banner
        show_startup_screen(active_provider, active_model)

        # Main loop
        while True:
            try:
                # Show menu and get selection
                selection = show_main_menu(active_provider, active_model)

                # Handle selection
                should_continue = handle_menu_selection(selection)

                # Reload config to get updates
                config = load_config()
                active_info = get_active_provider_info()
                active_provider = active_info.get("provider", "groq")
                active_model = active_info.get("model", "llama3-70b-8192")

                if not should_continue:
                    break

            except KeyboardInterrupt:
                console = get_console()
                console.print("\n\n[yellow]Use 'exit' to quit ShellMate[/yellow]")
                continue

            except Exception as e:
                console = get_console()
                console.print(f"\n[red]Error: {e}[/red]")
                console.print("[dim]Returning to menu...[/dim]")
                continue

        # Show goodbye message
        show_goodbye()

    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
