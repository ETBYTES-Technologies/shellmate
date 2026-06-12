"""
Voice Module - Voice input/output for E.T.O.S ShellMate

Uses Termux-API for:
- Voice recording (termux-microphone-record)
- Text-to-speech (termux-tts-speak)
- Speech recognition (Google Speech Recognition)
"""

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
import subprocess
import os
import tempfile

console = Console()

# Voice recording settings
DEFAULT_RECORD_DURATION = 5  # seconds
VOICE_WAV_PATH = "/tmp/shellmate_voice.wav"

# Check if Termux-API is available
def is_termux_api_available() -> bool:
    """Check if Termux-API is installed and available.

    Returns:
        True if termux-api commands are available
    """
    try:
        result = subprocess.run(
            ["termux-info"],
            capture_output=True,
            timeout=5
        )
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False


def show_termux_api_install_instructions() -> None:
    """Display instructions for installing Termux-API."""
    console.print(Panel(
        "[bold]Termux-API Installation Required[/bold]\n\n"
        "Voice features require the Termux:API app and package.\n\n"
        "[cyan]Installation steps:[/cyan]\n"
        "1. Install Termux:API from F-Droid\n"
        "   [dim]https://f-droid.org/packages/com.termux.api/[/dim]\n"
        "2. Install the package in Termux:\n"
        "   [bold]pkg install termux-api[/bold]\n"
        "3. Grant microphone permissions in Android settings\n\n"
        "[yellow]Note:[/yellow] Termux:API from F-Droid is required. "
        "The Play Store version may not work.",
        border_style="yellow"
    ))


def record_voice(duration: int = None) -> str:
    """
    Record voice using Termux microphone and transcribe it.

    Args:
        duration: Recording duration in seconds

    Returns:
        Transcribed text or empty string on failure
    """
    from .settings import load_config

    config = load_config()
    voice_config = config.get("voice", {})
    duration = duration or int(voice_config.get("default_duration", DEFAULT_RECORD_DURATION))

    # Check Termux-API availability
    if not is_termux_api_available():
        show_termux_api_install_instructions()
        return ""

    # Check if speech_recognition is available
    try:
        import speech_recognition as sr
    except ImportError:
        console.print("[yellow]Installing speech recognition library...[/yellow]")
        try:
            subprocess.run(["pip", "install", "SpeechRecognition"], check=True)
            import speech_recognition as sr
        except Exception:
            console.print("[red]Failed to install SpeechRecognition. Install with:[/red]")
            console.print("pip install SpeechRecognition")
            return ""

    console.print(Panel(
        f"[bold]Voice Recording[/bold]\n\n"
        f"Recording for {duration} seconds...\n"
        "[dim]Speak clearly into your microphone[/dim]",
        border_style="cyan"
    ))

    # Start recording
    try:
        # Use termux-microphone-record to record
        subprocess.run([
            "termux-microphone-record",
            "-f", VOICE_WAV_PATH,
            "-l", str(duration),
            "-r", "16000",  # Sample rate
            "-c", "1"       # Mono
        ], check=True, timeout=duration + 5)

        console.print("[green]Recording saved![/green]")
        console.print("[cyan]Transcribing...[/cyan]")

    except subprocess.TimeoutExpired:
        console.print("[yellow]Recording timed out, using available audio[/yellow]")
    except FileNotFoundError:
        show_termux_api_install_instructions()
        return ""
    except subprocess.CalledProcessError as e:
        console.print(f"[red]Recording failed: {e}[/red]")
        return ""
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        return ""

    # Transcribe using Google Speech Recognition
    try:
        recognizer = sr.Recognizer()

        with sr.AudioFile(VOICE_WAV_PATH) as source:
            # Adjust for ambient noise
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio = recognizer.record(source)

        # Try Google Speech Recognition
        text = recognizer.recognize_google(audio)

        console.print(f"\n[bold green]You said:[/bold green] {text}")
        return text

    except sr.UnknownValueError:
        console.print("[red]Could not understand audio. Please try again.[/red]")
        return ""
    except sr.RequestError as e:
        console.print(f"[red]Speech recognition service error: {e}[/red]")
        return ""
    except FileNotFoundError:
        console.print("[red]No audio file found.[/red]")
        return ""
    except Exception as e:
        console.print(f"[red]Transcription error: {e}[/red]")
        return ""


def speak_text(text: str) -> bool:
    """
    Speak text aloud using Termux TTS.

    Args:
        text: Text to speak

    Returns:
        True if successful
    """
    from .settings import load_config

    config = load_config()
    voice_config = config.get("voice", {})

    # Check if voice output is enabled
    if not voice_config.get("output_enabled", True):
        return False

    # Check Termux-API availability
    if not is_termux_api_available():
        console.print("[yellow]Termux-API not available for TTS[/yellow]")
        return False

    # Get voice settings
    speed = voice_config.get("speed", 1.0)
    # pitch = voice_config.get("pitch", 1.0)  # termux-tts doesn't support pitch

    try:
        # Use termux-tts-speak with settings
        cmd = ["termux-tts-speak"]

        # Add language if available
        if speed != 1.0:
            # Convert speed to termux rate (rough approximation)
            rate = int(speed * 100)
            cmd.extend(["-r", str(rate)])

        cmd.append(text)

        subprocess.run(cmd, check=True, timeout=30)
        return True

    except FileNotFoundError:
        console.print("[yellow]TTS not available. Install with: pkg install termux-api[/yellow]")
        return False
    except subprocess.TimeoutExpired:
        console.print("[yellow]TTS timed out[/yellow]")
        return False
    except Exception as e:
        console.print(f"[red]TTS error: {e}[/red]")
        return False


def voice_input_flow() -> str:
    """
    Complete voice input flow with confirmation.

    Returns:
        Confirmed transcribed text or empty string
    """
    while True:
        console.print("\n[cyan]Press Enter to start recording, or 'q' to cancel...[/cyan]")

        try:
            choice = input().strip().lower()
            if choice == 'q':
                return ""

            # Record voice
            text = record_voice()

            if not text:
                retry = Prompt.ask("Try again?", choices=["y", "n"], default="y")
                if retry.lower() != 'y':
                    return ""
                continue

            # Confirm the transcription
            confirm = Prompt.ask(
                f"Use '{text}'?",
                choices=["y", "n", "r"],
                default="y"
            )

            if confirm.lower() == 'y':
                return text
            elif confirm.lower() == 'r':
                continue  # Re-record
            else:
                return ""

        except KeyboardInterrupt:
            return ""
        except EOFError:
            return ""


def speak_response_with_explanation(response: str, explanation: str = None) -> None:
    """
    Speak the AI's response, optionally with explanation.

    Args:
        response: Main response text
        explanation: Optional explanation to speak
    """
    from .settings import load_config

    config = load_config()
    voice_config = config.get("voice", {})

    # Check if output is enabled
    if not voice_config.get("output_enabled", True):
        return

    # Clean response for speech
    # Remove code blocks and special characters
    clean_response = response.replace("```", "").replace("**", "").replace("*", "")

    # Limit speech length to avoid long TTS sessions
    max_speech_length = 500

    if len(clean_response) > max_speech_length:
        # Speak first part
        short_response = clean_response[:max_speech_length] + "..."
        speak_text(short_response)
    else:
        speak_text(clean_response)

    # Optionally speak explanation
    if explanation and len(explanation) < 300:
        speak_text(f"Explanation: {explanation}")


def record_with_countdown(duration: int = 5) -> str:
    """
    Record with visual countdown progress bar.

    Args:
        duration: Recording duration in seconds

    Returns:
        Transcribed text
    """
    from .settings import load_config

    console.print()

    # Check Termux-API
    if not is_termux_api_available():
        show_termux_api_install_instructions()
        return ""

    config = load_config()
    voice_config = config.get("voice", {})

    try:
        import speech_recognition as sr
    except ImportError:
        console.print("[red]SpeechRecognition not installed[/red]")
        return ""

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(complete_style="cyan", finished_style="green"),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        console=console
    ) as progress:
        task = progress.add_task("[cyan]Recording...", total=duration)

        # Start recording in background
        import threading

        def record_audio():
            try:
                subprocess.run([
                    "termux-microphone-record",
                    "-f", VOICE_WAV_PATH,
                    "-l", str(duration),
                    "-r", "16000",
                    "-c", "1"
                ], capture_output=True, timeout=duration + 2)
            except Exception:
                pass

        record_thread = threading.Thread(target=record_audio)
        record_thread.start()

        # Update progress bar
        import time
        for i in range(duration):
            time.sleep(1)
            progress.update(task, advance=1)

        progress.update(task, description="[green]Recording complete!")

        # Wait for recording to finish
        record_thread.join(timeout=2)

    # Transcribe
    console.print("[cyan]Transcribing...[/cyan]")

    try:
        recognizer = sr.Recognizer()

        with sr.AudioFile(VOICE_WAV_PATH) as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.record(source)

        text = recognizer.recognize_google(audio)

        console.print(f"\n[bold green]You said:[/bold green] {text}")
        return text

    except sr.UnknownValueError:
        console.print("[red]Could not understand audio[/red]")
        return ""
    except sr.RequestError as e:
        console.print(f"[red]Speech recognition error: {e}[/red]")
        return ""
    except FileNotFoundError:
        console.print("[red]No audio file found[/red]")
        return ""
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        return ""


def check_voice_setup() -> Dict[str, bool]:
    """
    Check if voice features are properly set up.

    Returns:
        Dictionary with setup status
    """
    status = {
        "termux_api": is_termux_api_available(),
        "speech_recognition": False,
        "microphone": False,
        "tts": False
    }

    # Check speech recognition
    try:
        import speech_recognition
        status["speech_recognition"] = True
    except ImportError:
        pass

    # Check microphone (by trying to use it briefly)
    if status["termux_api"]:
        try:
            # Quick test recording
            result = subprocess.run(
                ["termux-microphone-record", "-f", "/tmp/test_mic.wav", "-l", "1"],
                capture_output=True,
                timeout=3
            )
            if result.returncode == 0:
                status["microphone"] = True
                # Cleanup
                try:
                    os.remove("/tmp/test_mic.wav")
                except Exception:
                    pass
        except Exception:
            pass

    # Check TTS
    if status["termux_api"]:
        try:
            result = subprocess.run(
                ["termux-tts-speak", "--help"],
                capture_output=True,
                timeout=2
            )
            status["tts"] = True
        except Exception:
            pass

    return status


def show_voice_setup_status() -> None:
    """Display voice setup status and requirements."""
    status = check_voice_setup()

    table_rows = []
    for feature, available in status.items():
        status_text = "[green]Available[/green]" if available else "[red]Not available[/red]"
        table_rows.append([feature.replace("_", " ").title(), status_text])

    from .display import table_display
    table_display("Voice Setup Status", ["Feature", "Status"], table_rows)

    if not all(status.values()):
        console.print("\n[yellow]Missing components detected. Run the following:[/yellow]")
        if not status["termux_api"]:
            console.print("  pkg install termux-api")
        if not status["speech_recognition"]:
            console.print("  pip install SpeechRecognition")


if __name__ == "__main__":
    # Test voice features
    show_voice_setup_status()
