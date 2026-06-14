"""
Settings Module - Configuration management for E.T.O.S ShellMate

Handles:
- API key storage (base64 encoded)
- Provider/model selection
- Voice settings
- Theme settings
- Custom prompts
"""

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.prompt import Prompt, Confirm
from rich.table import Table
from typing import Optional, Dict, Any
import json
import base64
import os

console = Console()

# Default configuration
DEFAULT_CONFIG = {
    "active_provider": "groq",
    "providers": {
        "groq": {
            "api_key": "",
            "model": "llama3-70b-8192"
        },
        "gemini": {
            "api_key": "",
            "model": "gemini-1.5-flash"
        },
        "deepseek": {
            "api_key": "",
            "model": "deepseek-chat"
        }
    },
    "voice": {
        "input_enabled": True,
        "output_enabled": True,
        "speed": 1.0,
        "pitch": 1.0
    },
    "custom_prompt": "",
    "theme": "neon_dark"
}

# Available models per provider
PROVIDER_MODELS = {
    "groq": [
        "llama3-70b-8192",
        "mixtral-8x7b-32768",
        "gemma2-9b-it",
        "llama3-8b-8192",
        "llama-3.1-70b-versatile",
        "llama-3.1-8b-instant",
        "mixtral-8x22b",
        "llama-guard-3-8b",
        "whisper-large-v3",
        "distil-whisper-large-v3-en",
        "llama3-groq-70b-8192-tool-use-preview",
        "llama3-groq-8b-8192-tool-use-preview"
    ],
    "gemini": [
        "gemini-1.5-flash",
        "gemini-1.5-pro",
        "gemini-1.0-pro",
        "gemini-1.0-pro-vision",
        "gemini-1.5-flash-8b",
        "gemini-1.5-pro-latest",
        "gemini-2.0-flash-exp",
        "gemini-exp-1206"
    ],
    "deepseek": [
        "deepseek-chat",
        "deepseek-coder",
        "deepseek-reasoner",
        "deepseek-v3",
        "deepseek-r1",
        "deepseek-coder-v2-instruct",
        "deepseek-coder-v2-lite-instruct",
        "deepseek-llm-67b-chat",
        "deepseek-math-7b-instruct",
        "deepseek-v2.5"
    ]
}

# Available themes
THEMES = ["neon_dark", "ocean_blue", "matrix_green", "sunset_orange"]

# Config file path
CONFIG_DIR = os.path.expanduser("~/.shellmate")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")


def ensure_config_dir() -> None:
    """Ensure the config directory exists."""
    os.makedirs(CONFIG_DIR, exist_ok=True)


def encode_key(key: str) -> str:
    """Encode API key using base64 (basic obfuscation).

    Args:
        key: Plain text API key

    Returns:
        Base64 encoded key
    """
    if not key:
        return ""
    return base64.b64encode(key.encode()).decode()


def decode_key(encoded: str) -> str:
    """Decode API key from base64.

    Args:
        encoded: Base64 encoded key

    Returns:
        Plain text API key
    """
    if not encoded:
        return ""
    try:
        return base64.b64decode(encoded.encode()).decode()
    except Exception:
        return encoded


def mask_key(key: str) -> str:
    """Mask API key for display (show only last 4 chars).

    Args:
        key: API key to mask

    Returns:
        Masked key string
    """
    if not key:
        return "not set"
    if len(key) <= 4:
        return "*" * len(key)
    return "*" * (len(key) - 4) + key[-4:]


def load_config() -> Dict[str, Any]:
    """Load configuration from file.

    Returns:
        Configuration dictionary
    """
    ensure_config_dir()

    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                config = json.load(f)
            # Merge with defaults for any missing keys
            return {**DEFAULT_CONFIG, **config}
        except Exception:
            return DEFAULT_CONFIG.copy()

    return DEFAULT_CONFIG.copy()


def save_config(config: Dict[str, Any]) -> bool:
    """Save configuration to file.

    Args:
        config: Configuration dictionary to save

    Returns:
        True if successful, False otherwise
    """
    ensure_config_dir()
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=2)
        return True
    except Exception as e:
        console.print(f"[red]Error saving config: {e}[/red]")
        return False


def get_config() -> Dict[str, Any]:
    """Get current configuration."""
    return load_config()


def set_active_provider(provider: str) -> bool:
    """Set the active AI provider.

    Args:
        provider: Provider name (groq, gemini, deepseek)

    Returns:
        True if successful, False if provider invalid
    """
    config = load_config()
    provider = provider.lower()

    if provider not in config["providers"]:
        return False

    config["active_provider"] = provider
    return save_config(config)


def set_provider_model(provider: str, model: str) -> bool:
    """Set model for a specific provider.

    Args:
        provider: Provider name
        model: Model name

    Returns:
        True if successful
    """
    config = load_config()
    provider = provider.lower()

    if provider in config["providers"]:
        config["providers"][provider]["model"] = model
        return save_config(config)
    return False


def set_provider_key(provider: str, api_key: str) -> bool:
    """Set API key for a provider.

    Args:
        provider: Provider name
        api_key: API key

    Returns:
        True if successful
    """
    config = load_config()
    provider = provider.lower()

    if provider in config["providers"]:
        config["providers"][provider]["api_key"] = encode_key(api_key)
        return save_config(config)
    return False


def get_provider_key(provider: str) -> str:
    """Get decoded API key for a provider.

    Args:
        provider: Provider name

    Returns:
        Decoded API key or empty string
    """
    config = load_config()
    provider = provider.lower()

    if provider in config["providers"]:
        encoded = config["providers"][provider].get("api_key", "")
        return decode_key(encoded)
    return ""


def get_active_provider_info() -> Dict[str, str]:
    """Get current active provider and model info.

    Returns:
        Dictionary with provider and model names
    """
    config = load_config()
    active = config.get("active_provider", "groq")
    provider_config = config.get("providers", {}).get(active, {})

    return {
        "provider": active,
        "model": provider_config.get("model", ""),
        "has_key": bool(provider_config.get("api_key"))
    }


def set_voice_settings(input_enabled: bool = None, output_enabled: bool = None,
                       speed: float = None, pitch: float = None) -> bool:
    """Update voice settings.

    Args:
        input_enabled: Enable/disable voice input
        output_enabled: Enable/disable voice output
        speed: Voice speed
        pitch: Voice pitch

    Returns:
        True if successful
    """
    config = load_config()

    if input_enabled is not None:
        config["voice"]["input_enabled"] = input_enabled
    if output_enabled is not None:
        config["voice"]["output_enabled"] = output_enabled
    if speed is not None:
        config["voice"]["speed"] = speed
    if pitch is not None:
        config["voice"]["pitch"] = pitch

    return save_config(config)


def set_theme(theme: str) -> bool:
    """Set UI theme.

    Args:
        theme: Theme name

    Returns:
        True if successful
    """
    config = load_config()

    if theme.lower() in [t.lower() for t in THEMES]:
        config["theme"] = theme.lower()
        return save_config(config)
    return False


def set_custom_prompt(prompt: str) -> bool:
    """Set custom AI system prompt.

    Args:
        prompt: Custom prompt text

    Returns:
        True if successful
    """
    config = load_config()
    config["custom_prompt"] = prompt
    return save_config(config)


def get_custom_prompt() -> str:
    """Get custom prompt."""
    config = load_config()
    return config.get("custom_prompt", "")


def provider_settings_menu(provider: str) -> None:
    """Display provider-specific settings menu.

    Args:
        provider: Provider name (groq, gemini, deepseek)
    """
    provider_icons = {"groq": "Groq", "gemini": "Gemini", "deepseek": "DeepSeek"}
    icon = provider_icons.get(provider, provider)

    while True:
        console.clear()
        config = load_config()
        provider_config = config["providers"].get(provider, {})
        current_model = provider_config.get("model", "")
        key = decode_key(provider_config.get("api_key", ""))
        masked_key = mask_key(key)
        is_active = config.get("active_provider") == provider

        # Build header
        header = f"{icon} Settings"
        if is_active:
            header += " [green](Active)[/green]"

        console.print(Panel(
            f"Current Model: [bold]{current_model}[/bold]\n"
            f"API Key: [dim]{masked_key}[/dim]\n"
            f"Active: {'[green]Yes[/green]' if is_active else '[dim]No[/dim]'}",
            title=header,
            border_style="cyan"
        ))

        # Menu options
        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Option", style="cyan")
        table.add_column("Action")

        table.add_row("1", "Set/Change API Key")
        table.add_row("2", "Choose Model")
        table.add_row("3", "Copy Current Model Name")
        table.add_row("4", "Copy Current API Key")
        table.add_row("5", "Test Connection")
        table.add_row("6", "Set as Active Provider")
        table.add_row("7", "Back to Settings")

        console.print(table)
        console.print()

        choice = Prompt.ask("Select option", default="7")

        if choice == "1":
            new_key = Prompt.ask("Enter API key", password=True)
            if new_key:
                if set_provider_key(provider, new_key):
                    console.print("[green]API key saved successfully![/green]")
                else:
                    console.print("[red]Failed to save API key.[/red]")
            Prompt.ask("Press Enter to continue")

        elif choice == "2":
            select_model_menu(provider)

        elif choice == "3":
            import pyperclip
            try:
                pyperclip.copy(current_model)
                console.print(f"[green]Copied model name: {current_model}[/green]")
            except Exception:
                console.print(f"[yellow]Model name: {current_model}[/yellow]")
            Prompt.ask("Press Enter to continue")

        elif choice == "4":
            import pyperclip
            if key:
                try:
                    pyperclip.copy(key)
                    console.print("[green]API key copied to clipboard![/green]")
                except Exception:
                    console.print("[yellow]Could not copy to clipboard[/yellow]")
            else:
                console.print("[yellow]No API key set[/yellow]")
            Prompt.ask("Press Enter to continue")

        elif choice == "5":
            test_provider_connection(provider)

        elif choice == "6":
            if key:
                if set_active_provider(provider):
                    console.print(f"[green]{icon} is now the active provider![/green]")
                else:
                    console.print("[red]Failed to set active provider.[/red]")
            else:
                console.print("[yellow]Please set an API key first.[/yellow]")
            Prompt.ask("Press Enter to continue")

        elif choice == "7":
            return

        else:
            console.print("[yellow]Invalid option. Try again.[/yellow]")


def select_model_menu(provider: str) -> None:
    """Display model selection menu for a provider.

    Args:
        provider: Provider name
    """
    models = PROVIDER_MODELS.get(provider, [])

    while True:
        console.clear()
        console.print(Panel(
            f"Select a model for {provider.capitalize()}",
            title="Model Selection",
            border_style="cyan"
        ))

        config = load_config()
        current_model = config["providers"].get(provider, {}).get("model", "")

        # Display models in a table
        table = Table(show_header=True, box=None, padding=(0, 2))
        table.add_column("#", style="dim", width=4)
        table.add_column("Model Name", style="cyan")
        table.add_column("Status", width=10)

        for i, model in enumerate(models, 1):
            status = "[green]Current[/green]" if model == current_model else ""
            table.add_row(str(i), model, status)

        console.print(table)
        console.print()
        console.print("[dim]Press Enter without number to go back[/dim]")

        choice = Prompt.ask("Select model", default="")

        if not choice:
            return

        try:
            idx = int(choice) - 1
            if 0 <= idx < len(models):
                selected = models[idx]
                if set_provider_model(provider, selected):
                    console.print(f"[green]Model set to: {selected}[/green]")
                else:
                    console.print("[red]Failed to save model selection.[/red]")
                Prompt.ask("Press Enter to continue")
                return
            else:
                console.print("[yellow]Invalid selection.[/yellow]")
        except ValueError:
            console.print("[yellow]Please enter a number.[/yellow]")


def test_provider_connection(provider: str) -> None:
    """Test connection to an AI provider.

    Args:
        provider: Provider name
    """
    from .ai_core import test_api_connection

    console.print(f"[cyan]Testing connection to {provider}...[/cyan]")

    config = load_config()
    provider_config = config["providers"].get(provider, {})

    if not provider_config.get("api_key"):
        console.print("[red]No API key configured for this provider.[/red]")
        Prompt.ask("Press Enter to continue")
        return

    result = test_api_connection(provider)

    if result["success"]:
        console.print(f"[green]Connection successful![/green]")
        console.print(f"[dim]Response time: {result.get('latency', 'N/A')}[/dim]")
    else:
        console.print(f"[red]Connection failed:[/red] {result.get('error', 'Unknown error')}")

    Prompt.ask("Press Enter to continue")


def voice_settings_menu() -> None:
    """Display voice settings menu."""
    while True:
        console.clear()
        config = load_config()
        voice = config.get("voice", {})

        console.print(Panel(
            f"Voice Input: {'[green]Enabled[/green]' if voice.get('input_enabled') else '[red]Disabled[/red]'}\n"
            f"Voice Output: {'[green]Enabled[/green]' if voice.get('output_enabled') else '[red]Disabled[/red]'}\n"
            f"Speed: {voice.get('speed', 1.0)}\n"
            f"Pitch: {voice.get('pitch', 1.0)}",
            title="Voice Settings",
            border_style="cyan"
        ))

        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Option", style="cyan")
        table.add_column("Action")

        table.add_row("1", "Toggle Voice Input")
        table.add_row("2", "Toggle Voice Output")
        table.add_row("3", "Set Speed")
        table.add_row("4", "Set Pitch")
        table.add_row("5", "Back to Settings")

        console.print(table)
        console.print()

        choice = Prompt.ask("Select option", default="5")

        if choice == "1":
            set_voice_settings(input_enabled=not voice.get("input_enabled", True))
        elif choice == "2":
            set_voice_settings(output_enabled=not voice.get("output_enabled", True))
        elif choice == "3":
            speed = Prompt.ask("Enter speed (0.5-2.0)", default=str(voice.get("speed", 1.0)))
            try:
                speed_val = float(speed)
                if 0.5 <= speed_val <= 2.0:
                    set_voice_settings(speed=speed_val)
                else:
                    console.print("[yellow]Speed must be between 0.5 and 2.0[/yellow]")
            except ValueError:
                console.print("[red]Invalid speed value.[/red]")
        elif choice == "4":
            pitch = Prompt.ask("Enter pitch (0.5-2.0)", default=str(voice.get("pitch", 1.0)))
            try:
                pitch_val = float(pitch)
                if 0.5 <= pitch_val <= 2.0:
                    set_voice_settings(pitch=pitch_val)
                else:
                    console.print("[yellow]Pitch must be between 0.5 and 2.0[/yellow]")
            except ValueError:
                console.print("[red]Invalid pitch value.[/red]")
        elif choice == "5":
            return


def custom_prompt_menu() -> None:
    """Display custom prompt editor."""
    console.clear()
    config = load_config()
    current_prompt = config.get("custom_prompt", "")

    default_prompt = """You are E.T.O.S ShellMate, an expert developer assistant running in Termux on Android.
You are a professional full-stack developer with deep knowledge of Python, Bash, JavaScript,
Go, Rust, C/C++, Java, and web technologies."""

    console.print(Panel(
        "Edit the system prompt that shapes AI behavior.\n"
        "[dim]Leave empty to use the default prompt.[/dim]",
        title="Custom AI Prompt",
        border_style="cyan"
    ))

    if current_prompt:
        console.print(f"\n[bold]Current custom prompt:[/bold]")
        console.print(Panel(current_prompt, border_style="dim"))

    console.print("\n[bold]Default prompt:[/bold]")
    console.print(Panel(default_prompt, border_style="dim"))

    console.print("\n[dim]Enter your custom prompt (press Enter twice to finish, or 'reset' to restore default):[/dim]")

    lines = []
    empty_count = 0
    while True:
        try:
            line = input()
            if line.lower() == "reset":
                set_custom_prompt("")
                console.print("[green]Prompt reset to default.[/green]")
                Prompt.ask("Press Enter to continue")
                return
            if line == "":
                empty_count += 1
                if empty_count >= 2:
                    break
            else:
                empty_count = 0
            lines.append(line)
        except EOFError:
            break

    new_prompt = "\n".join(lines).strip()
    if new_prompt:
        if set_custom_prompt(new_prompt):
            console.print("[green]Custom prompt saved![/green]")
        else:
            console.print("[red]Failed to save prompt.[/red]")
    else:
        console.print("[dim]No changes made.[/dim]")

    Prompt.ask("Press Enter to continue")


def theme_menu() -> None:
    """Display theme selection menu."""
    while True:
        console.clear()
        config = load_config()
        current_theme = config.get("theme", "neon_dark")

        console.print(Panel(
            "Choose your preferred color theme",
            title="UI Theme",
            border_style="cyan"
        ))

        table = Table(show_header=True, box=None, padding=(0, 2))
        table.add_column("#", style="dim", width=4)
        table.add_column("Theme", style="cyan")
        table.add_column("Description")
        table.add_column("Status", width=10)

        descriptions = {
            "neon_dark": "Cyan, magenta, yellow on dark background",
            "ocean_blue": "Blue and cyan tones",
            "matrix_green": "Green on black (hacker style)",
            "sunset_orange": "Orange and warm tones"
        }

        for i, theme in enumerate(THEMES, 1):
            status = "[green]Current[/green]" if theme == current_theme else ""
            table.add_row(str(i), theme, descriptions.get(theme, ""), status)

        console.print(table)
        console.print()
        console.print("[dim]Press Enter without number to go back[/dim]")

        choice = Prompt.ask("Select theme", default="")

        if not choice:
            return

        try:
            idx = int(choice) - 1
            if 0 <= idx < len(THEMES):
                selected = THEMES[idx]
                if set_theme(selected):
                    console.print(f"[green]Theme changed to: {selected}[/green]")
                    # Update display module's theme
                    from . import display
                    display.set_theme(selected)
                else:
                    console.print("[red]Failed to save theme.[/red]")
                Prompt.ask("Press Enter to continue")
                return
            else:
                console.print("[yellow]Invalid selection.[/yellow]")
        except ValueError:
            console.print("[yellow]Please enter a number.[/yellow]")


def show_config() -> None:
    """Display current configuration."""
    from rich.json import JSON

    console.clear()
    config = load_config()

    console.print(Panel(
        "Current ShellMate Configuration",
        border_style="cyan"
    ))

    console.print(f"\n[bold]Active Provider:[/bold] [cyan]{config.get('active_provider', 'groq')}[/cyan]")

    for provider, info in config.get("providers", {}).items():
        api_key = decode_key(info.get("api_key", ""))
        masked = mask_key(api_key)
        status = "[green]Configured[/green]" if api_key else "[yellow]Not set[/yellow]"
        console.print(f"\n[bold]{provider.upper()}:[/bold]")
        console.print(f"  Model: {info.get('model', 'N/A')}")
        console.print(f"  API Key: {masked} ({status})")

    voice = config.get("voice", {})
    console.print(f"\n[bold]Voice Settings:[/bold]")
    console.print(f"  Input: {'Enabled' if voice.get('input_enabled') else 'Disabled'}")
    console.print(f"  Output: {'Enabled' if voice.get('output_enabled') else 'Disabled'}")

    console.print(f"\n[bold]Theme:[/bold] {config.get('theme', 'neon_dark')}")

    if config.get('custom_prompt'):
        console.print(f"\n[bold]Custom Prompt:[/bold] [dim]Set ({len(config['custom_prompt'])} chars)[/dim]")
    else:
        console.print(f"\n[bold]Custom Prompt:[/bold] [dim]Not set (using default)[/dim]")

    Prompt.ask("\nPress Enter to continue")


def settings_menu() -> None:
    """Display the main settings menu."""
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
            provider_settings_menu("groq")
        elif choice == "2":
            provider_settings_menu("gemini")
        elif choice == "3":
            provider_settings_menu("deepseek")
        elif choice == "4":
            voice_settings_menu()
        elif choice == "5":
            custom_prompt_menu()
        elif choice == "6":
            theme_menu()
        elif choice == "7":
            show_config()
        elif choice == "8":
            break
