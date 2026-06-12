"""
Debugger Module - Error analysis and auto-fix for E.T.O.S ShellMate

Features:
- Error trace analysis
- Root cause identification
- Code fix suggestions
- Auto-apply fixes with backup
"""

from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.prompt import Prompt, Confirm
import os
import re
import shutil
from typing import Dict, List, Optional, Tuple

console = Console()

# Common error patterns
ERROR_PATTERNS = {
    "python": {
        "IndentationError": r"IndentationError: (.+)",
        "SyntaxError": r"SyntaxError: (.+)",
        "NameError": r"NameError: name '(\w+)' is not defined",
        "TypeError": r"TypeError: (.+)",
        "ImportError": r"ImportError: (.+)",
        "ModuleNotFound": r"ModuleNotFoundError: No module named '(\w+)'",
        "IndexError": r"IndexError: (.+)",
        "KeyError": r"KeyError: (.+)",
        "AttributeError": r"AttributeError: (.+)",
        "FileNotFoundError": r"FileNotFoundError: (.+)",
    },
    "javascript": {
        "SyntaxError": r"SyntaxError: (.+)",
        "ReferenceError": r"ReferenceError: (.+) is not defined",
        "TypeError": r"TypeError: (.+)",
    },
    "general": {
        "command_not_found": r"command not found: (\w+)",
        "permission_denied": r"Permission denied",
        "no_such_file": r"No such file or directory",
    }
}


def analyze_error(error_text: str, file_path: str = None, language: str = "python") -> Dict:
    """
    Analyze an error and identify the root cause.

    Args:
        error_text: Error message or traceback
        file_path: Optional path to the problematic file
        language: Programming language

    Returns:
        Dictionary with analysis results
    """
    from .ai_core import call_ai

    # Try to extract error details
    error_type, error_message, line_number = extract_error_details(error_text, language)

    # Build analysis prompt
    prompt = f"""Analyze this {language} error and provide:

1. Root Cause: Brief explanation of what caused the error
2. Location: Where in the code the error occurs
3. Fix: Exact code fix needed
4. Prevention: How to prevent this error in the future

Error Details:
Type: {error_type or 'Unknown'}
Message: {error_message or error_text}
Line: {line_number or 'Unknown'}
Language: {language}

"""

    if file_path and os.path.exists(file_path):
        try:
            with open(file_path, "r") as f:
                content = f.read()

            if line_number:
                # Include context around the error line
                lines = content.split("\n")
                start = max(0, line_number - 5)
                end = min(len(lines), line_number + 5)
                context = "\n".join(f"{i+1}: {lines[i]}" for i in range(start, end))
                prompt += f"Code Context:\n{context}\n\n"

            prompt += f"Full File Content:\n{content}\n"
        except Exception as e:
            prompt += f"\n(Could not read file: {e})\n"

    prompt += "\nProvide your response in a clear, structured format."

    console.print("[cyan]Analyzing error...[/cyan]")
    result = call_ai(prompt, max_tokens=2000)

    if result["success"]:
        return {
            "success": True,
            "analysis": result["content"],
            "error_type": error_type,
            "error_message": error_message,
            "line_number": line_number,
            "file_path": file_path
        }

    return {
        "success": False,
        "error": result.get("error", "Analysis failed")
    }


def extract_error_details(error_text: str, language: str = "python") -> Tuple[Optional[str], Optional[str], Optional[int]]:
    """
    Extract error type, message, and line number from error text.

    Args:
        error_text: Error message/traceback
        language: Programming language

    Returns:
        Tuple of (error_type, error_message, line_number)
    """
    error_type = None
    error_message = None
    line_number = None

    # Extract line number from traceback
    line_match = re.search(r"line (\d+)", error_text)
    if line_match:
        line_number = int(line_match.group(1))

    # Extract file from traceback
    file_match = re.search(r'File "([^"]+)"', error_text)
    file_path = file_match.group(1) if file_match else None

    # Match error patterns
    patterns = ERROR_PATTERNS.get(language, ERROR_PATTERNS.get("python", {}))

    for err_type, pattern in patterns.items():
        match = re.search(pattern, error_text)
        if match:
            error_type = err_type
            error_message = match.group(0)
            break

    # Use general patterns as fallback
    if not error_type:
        patterns = ERROR_PATTERNS.get("general", {})
        for err_type, pattern in patterns.items():
            match = re.search(pattern, error_text)
            if match:
                error_type = err_type
                error_message = match.group(0)
                break

    # Extract first error line if not found
    if not error_message:
        error_lines = error_text.strip().split("\n")
        if error_lines:
            error_message = error_lines[-1]

    return error_type, error_message, line_number


def suggest_fix(error_text: str, file_path: str = None, language: str = "python") -> Dict:
    """
    Suggest a fix for the error.

    Args:
        error_text: Error message
        file_path: Optional file path
        language: Programming language

    Returns:
        Dictionary with fix suggestion
    """
    from .ai_core import call_ai

    prompt = f"""Suggest an exact code fix for this {language} error:

{error_text}

"""

    if file_path and os.path.exists(file_path):
        try:
            with open(file_path, "r") as f:
                content = f.read()
            prompt += f"Current file content:\n{content}\n\n"
        except Exception:
            pass

    prompt += """Provide:
1. The problematic code (marked with what needs to change)
2. The corrected code
3. Brief explanation of the fix

Format your response clearly with code blocks."""

    result = call_ai(prompt, max_tokens=2000)

    if result["success"]:
        return {
            "success": True,
            "fix": result["content"],
            "file_path": file_path
        }

    return {
        "success": False,
        "error": result.get("error", "Failed to get fix suggestion")
    }


def apply_fix(file_path: str, fix_code: str, create_backup: bool = True) -> Dict:
    """
    Apply a fix to a file with optional backup.

    Args:
        file_path: Path to file
        fix_code: Fixed code content
        create_backup: Whether to create backup before modifying

    Returns:
        Dictionary with result
    """
    if not os.path.exists(file_path):
        return {
            "success": False,
            "error": f"File not found: {file_path}"
        }

    backup_path = None

    # Create backup if requested
    if create_backup:
        timestamp = str(int(os.path.getmtime(file_path)))
        backup_path = f"{file_path}.backup.{timestamp}"
        try:
            shutil.copy2(file_path, backup_path)
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to create backup: {e}"
            }

    # Apply the fix
    try:
        with open(file_path, "w") as f:
            f.write(fix_code)

        return {
            "success": True,
            "file": file_path,
            "backup": backup_path
        }

    except Exception as e:
        # Restore from backup if write failed
        if backup_path and os.path.exists(backup_path):
            shutil.copy2(backup_path, file_path)

        return {
            "success": False,
            "error": f"Failed to apply fix: {e}"
        }


def auto_fix(file_path: str, error_text: str = None, language: str = "python") -> Dict:
    """
    Automatically analyze error and fix the file.

    Args:
        file_path: Path to file
        error_text: Optional error message (will try to run file if not provided)
        language: Programming language

    Returns:
        Dictionary with fix result
    """
    from .history import log_command

    # Run file to get error if not provided
    if not error_text:
        error_text = run_and_capture_error(file_path, language)

        if not error_text:
            return {
                "success": False,
                "error": "No errors found in file"
            }

    # Analyze error
    analysis = analyze_error(error_text, file_path, language)

    if not analysis["success"]:
        return analysis

    # Get fix suggestion
    fix = suggest_fix(error_text, file_path, language)

    if not fix["success"]:
        return fix

    # Check if we can extract the fixed code from the suggestion
    fix_content = extract_code_from_suggestion(fix["fix"], language)

    if not fix_content:
        # Need user to manually apply
        return {
            "success": True,
            "analysis": analysis["analysis"],
            "suggestion": fix["fix"],
            "auto_applied": False,
            "message": "Could not extract exact fix code. Manual application required."
        }

    # Apply the fix
    result = apply_fix(file_path, fix_content)

    if result["success"]:
        # Verify the fix by running the file again
        new_error = run_and_capture_error(file_path, language)

        if new_error:
            # Fix introduced new error - restore backup
            if result.get("backup") and os.path.exists(result["backup"]):
                shutil.copy2(result["backup"], file_path)

            return {
                "success": False,
                "error": "Fix introduced new error",
                "new_error": new_error,
                "original_error": error_text
            }

        log_command(f"auto-fix {file_path}", True, "Fixed successfully")

        return {
            "success": True,
            "auto_applied": True,
            "backup": result.get("backup"),
            "original_error": error_text
        }

    return result


def run_and_capture_error(file_path: str, language: str = "python") -> Optional[str]:
    """
    Run a file and capture any errors.

    Args:
        file_path: Path to file
        language: Programming language

    Returns:
        Error text or None if no error
    """
    import subprocess

    try:
        if language.lower() == "python":
            result = subprocess.run(
                ["python", file_path],
                capture_output=True,
                text=True,
                timeout=30
            )
        elif language.lower() in ["javascript", "js"]:
            result = subprocess.run(
                ["node", file_path],
                capture_output=True,
                text=True,
                timeout=30
            )
        else:
            return None

        if result.returncode != 0:
            return result.stderr or result.stdout

        return None

    except subprocess.TimeoutExpired:
        return "Execution timed out"
    except FileNotFoundError:
        return f"No interpreter found for {language}"
    except Exception as e:
        return str(e)


def extract_code_from_suggestion(suggestion: str, language: str = "python") -> Optional[str]:
    """
    Extract code from a fix suggestion.

    Args:
        suggestion: AI's fix suggestion
        language: Programming language

    Returns:
        Extracted code or None
    """
    # Look for code blocks with "corrected" or "fixed" keywords
    code_block_pattern = r"```(?:\w+)?\s*(.*?)\s*```"

    matches = re.findall(code_block_pattern, suggestion, re.DOTALL)

    if matches:
        # Return the longest code block (likely the full fixed code)
        full_code = max(matches, key=len)

        # Check if it looks like complete code
        lines = full_code.strip().split("\n")
        if len(lines) > 3:
            return full_code.strip()

    return None


def debug_menu() -> None:
    """Display the debug menu."""
    from .display import two_column_response, error_panel, success_panel, code_panel

    while True:
        console.clear()
        console.print(Panel(
            "[bold]Code Debugger[/bold]\n\n"
            "Analyze errors and get auto-fix suggestions.",
            title="E.T.O.S Debugger",
            border_style="red"
        ))

        console.print("\n[bold]Options:[/bold]")
        console.print("  1. Paste Error")
        console.print("  2. Analyze File")
        console.print("  3. Auto-Fix File")
        console.print("  4. Back\n")

        choice = Prompt.ask("Select option", default="1")

        if choice == "1":
            paste_error_flow()
        elif choice == "2":
            analyze_file_flow()
        elif choice == "3":
            auto_fix_flow()
        elif choice == "4":
            break


def paste_error_flow() -> None:
    """Flow for pasting and analyzing an error."""
    from .display import info_panel

    console.print("\n[bold cyan]Paste Error Analysis[/bold cyan]\n")
    console.print("[dim]Paste your error message. Press Enter twice when done:[/dim]\n")

    lines = []
    empty_count = 0
    while True:
        try:
            line = input()
            if line == "":
                empty_count += 1
                if empty_count >= 2:
                    break
            else:
                empty_count = 0
            lines.append(line)
        except EOFError:
            break

    error_text = "\n".join(lines).strip()

    if not error_text:
        console.print("[yellow]No error text provided[/yellow]")
        Prompt.ask("Press Enter to continue")
        return

    language = Prompt.ask("Language (python/javascript/etc)", default="python")
    file_path = Prompt.ask("File path (optional)", default="")

    result = analyze_error(error_text, file_path if file_path else None, language)

    if result["success"]:
        console.print()
        info_panel("Error Analysis", result["analysis"])

        # Offer to suggest fix
        if Confirm.ask("\nWould you like a fix suggestion?"):
            fix_result = suggest_fix(error_text, file_path if file_path else None, language)

            if fix_result["success"]:
                console.print()
                info_panel("Fix Suggestion", fix_result["fix"])
    else:
        error_panel(result.get("error", "Analysis failed"))

    Prompt.ask("\nPress Enter to continue")


def analyze_file_flow() -> None:
    """Flow for analyzing a file for potential errors."""
    from .display import info_panel, code_panel

    console.print("\n[bold cyan]File Analysis[/bold cyan]\n")

    file_path = Prompt.ask("File path")

    if not os.path.exists(file_path):
        error_panel(f"File not found: {file_path}")
        Prompt.ask("Press Enter to continue")
        return

    language = Prompt.ask("Language", default="python")

    # Run file to get errors
    error_text = run_and_capture_error(file_path, language)

    if not error_text:
        success_panel("No errors found in file!")
        Prompt.ask("Press Enter to continue")
        return

    result = analyze_error(error_text, file_path, language)

    if result["success"]:
        console.print()
        info_panel("Error Analysis", result["analysis"])

        # Show problematic code
        if result.get("line_number"):
            try:
                with open(file_path, "r") as f:
                    lines = f.readlines()

                start = max(0, result["line_number"] - 3)
                end = min(len(lines), result["line_number"] + 2)
                context = "".join(lines[start:end])

                console.print(f"\n[cyan]Code around line {result['line_number']}:[/cyan]")
                code_panel(context, language, title=f"Lines {start+1}-{end}")
            except Exception:
                pass
    else:
        error_panel(result.get("error", "Analysis failed"))

    Prompt.ask("\nPress Enter to continue")


def auto_fix_flow() -> None:
    """Flow for auto-fixing a file."""
    from .display import success_panel, info_panel

    console.print("\n[bold cyan]Auto-Fix File[/bold cyan]\n")

    file_path = Prompt.ask("File path to fix")

    if not os.path.exists(file_path):
        error_panel(f"File not found: {file_path}")
        Prompt.ask("Press Enter to continue")
        return

    language = Prompt.ask("Language", default="python")

    # Ask for error if known
    has_error = Confirm.ask("Do you have the error message?")

    error_text = None
    if has_error:
        console.print("[dim]Paste error message (Enter twice to finish):[/dim]")
        lines = []
        empty = 0
        while True:
            try:
                line = input()
                if line == "":
                    empty += 1
                    if empty >= 2:
                        break
                else:
                    empty = 0
                lines.append(line)
            except EOFError:
                break
        error_text = "\n".join(lines).strip()

    console.print("\n[cyan]Analyzing and fixing...[/cyan]")

    result = auto_fix(file_path, error_text, language)

    if result["success"]:
        if result.get("auto_applied"):
            success_panel(
                "Fix applied successfully!",
                f"Backup saved: {result.get('backup', 'N/A')}"
            )
        else:
            info_panel("Fix Suggestion", result.get("suggestion", ""))
    else:
        error_panel(result.get("error", "Auto-fix failed"))

        if result.get("new_error"):
            console.print(f"\n[yellow]New error introduced:[/yellow]\n{result['new_error']}")

    Prompt.ask("\nPress Enter to continue")
