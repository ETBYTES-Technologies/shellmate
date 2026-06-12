"""
Review Module - Code review for E.T.O.S ShellMate

Features:
- Bug detection
- Security vulnerability scanning
- Performance analysis
- Best practices check
"""

from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table
from rich.prompt import Prompt, Confirm
import os
import re
from typing import Dict, List, Optional, Tuple

console = Console()

# Review categories
REVIEW_CATEGORIES = {
    "bugs": "Logical errors, off-by-one errors, null references, edge cases",
    "security": "Injection vulnerabilities, hardcoded secrets, unsafe input handling",
    "performance": "Inefficient algorithms, memory leaks, unnecessary operations",
    "best_practices": "Naming conventions, code structure, documentation",
    "maintainability": "Code complexity, duplication, modularity"
}

# Severity levels
SEVERITY_LEVELS = {
    "critical": ("red", "CRITICAL"),
    "high": ("orange1", "HIGH"),
    "medium": ("yellow", "MEDIUM"),
    "low": ("cyan", "LOW"),
    "info": ("dim", "INFO")
}


def review_code(code: str, language: str = "python", categories: List[str] = None) -> Dict:
    """
    Perform comprehensive code review.

    Args:
        code: Source code to review
        language: Programming language
        categories: Review categories to focus on (all if None)

    Returns:
        Dictionary with review findings
    """
    from .ai_core import call_ai

    if not categories:
        categories = list(REVIEW_CATEGORIES.keys())

    # Build category descriptions
    category_desc = "\n".join([f"- {cat}: {REVIEW_CATEGORIES[cat]}" for cat in categories])

    prompt = f"""Perform a thorough code review of this {language} code:
```
{code}
```

Review the following aspects:
{category_desc}

For each issue found, provide:
1. **Severity**: CRITICAL, HIGH, MEDIUM, LOW, or INFO
2. **Line**: The line number or line range
3. **Category**: bugs, security, performance, best_practices, or maintainability
4. **Issue**: Brief description of the problem
5. **Fix**: Suggested fix or improvement

Format each finding as:
[SEVERITY] Line X: [Category] Issue description
Suggested fix: ...

End with an overall summary and score (1-10)."""

    console.print("[cyan]Reviewing code...[/cyan]")
    result = call_ai(prompt, max_tokens=4000)

    if result["success"]:
        # Parse findings
        findings = parse_review_findings(result["content"])

        return {
            "success": True,
            "review": result["content"],
            "findings": findings,
            "language": language
        }

    return {
        "success": False,
        "error": result.get("error", "Review failed")
    }


def review_file(file_path: str, categories: List[str] = None) -> Dict:
    """
    Review a code file.

    Args:
        file_path: Path to the code file
        categories: Review categories

    Returns:
        Dictionary with review results
    """
    if not os.path.exists(file_path):
        return {
            "success": False,
            "error": f"File not found: {file_path}"
        }

    # Detect language from extension
    language = detect_language(file_path)

    try:
        with open(file_path, "r") as f:
            code = f.read()
    except Exception as e:
        return {
            "success": False,
            "error": f"Could not read file: {e}"
        }

    result = review_code(code, language, categories)
    result["file_path"] = file_path

    return result


def detect_language(file_path: str) -> str:
    """
    Detect programming language from file extension.

    Args:
        file_path: Path to file

    Returns:
        Language name
    """
    ext_to_lang = {
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".jsx": "javascript",
        ".tsx": "typescript",
        ".go": "go",
        ".rs": "rust",
        ".java": "java",
        ".c": "c",
        ".cpp": "cpp",
        ".h": "c",
        ".hpp": "cpp",
        ".rb": "ruby",
        ".php": "php",
        ".sh": "bash",
        ".html": "html",
        ".css": "css",
        ".sql": "sql"
    }

    _, ext = os.path.splitext(file_path)
    return ext_to_lang.get(ext.lower(), "text")


def parse_review_findings(review_text: str) -> List[Dict]:
    """
    Parse review text to extract structured findings.

    Args:
        review_text: Raw review output from AI

    Returns:
        List of finding dictionaries
    """
    findings = []

    # Pattern to match findings
    # [SEVERITY] Line X: [Category] Description
    pattern = r'\[(CRITICAL|HIGH|MEDIUM|LOW|INFO)\]\s*(?:Line\s+(\d+(?:-\d+)?))?:?\s*\[?(\w+)\]?\s*(.+?)(?=\nSuggested fix:|$)'

    matches = re.finditer(pattern, review_text, re.IGNORECASE | re.MULTILINE)

    for match in matches:
        severity = match.group(1).upper()
        line = match.group(2)
        category = match.group(3)
        description = match.group(4).strip()

        findings.append({
            "severity": severity,
            "line": line,
            "category": category.lower(),
            "description": description
        })

    return findings


def display_review_results(result: Dict) -> None:
    """
    Display review results in formatted output.

    Args:
        result: Review result dictionary
    """
    from .display import two_column_response, table_display

    if not result.get("success"):
        console.print(f"[red]Review failed: {result.get('error', 'Unknown error')}[/red]")
        return

    findings = result.get("findings", [])
    review_text = result.get("review", "")
    file_path = result.get("file_path", "Code")
    language = result.get("language", "unknown")

    # Show summary header
    console.print(Panel(
        f"[bold]Code Review: {os.path.basename(file_path)}[/bold]\n"
        f"Language: {language} | Findings: {len(findings)}",
        border_style="cyan"
    ))

    # Show findings table if any
    if findings:
        table = Table(
            title="Review Findings",
            show_header=True,
            border_style="cyan"
        )
        table.add_column("Severity", style="bold", width=10)
        table.add_column("Line", width=8)
        table.add_column("Category", width=15)
        table.add_column("Issue", width=50)

        for finding in findings:
            severity = finding.get("severity", "INFO")
            color, _ = SEVERITY_LEVELS.get(severity.lower(), ("dim", severity))

            severity_text = f"[{color}]{severity}[/{color}]"
            table.add_row(
                severity_text,
                finding.get("line", "-"),
                finding.get("category", "general"),
                finding.get("description", "")[:50]
            )

        console.print(table)
        console.print()

    # Show review summary in two-column layout
    summary_prompt = f"Summarize in 2-3 sentences: {review_text}"
    from .ai_core import call_ai
    summary_result = call_ai(summary_prompt, max_tokens=200)
    summary = summary_result.get("content", "Review completed.") if summary_result.get("success") else ""

    two_column_response(review_text, summary, left_title="Full Review", right_title="Summary")


def quick_security_scan(code: str, language: str = "python") -> List[Dict]:
    """
    Quick security scan for common vulnerabilities.

    Args:
        code: Source code
        language: Programming language

    Returns:
        List of potential security issues
    """
    issues = []

    # Common security patterns to check
    security_patterns = {
        "python": [
            (r"eval\s*\(", "Use of eval() - potential code injection risk"),
            (r"exec\s*\(", "Use of exec() - potential code injection risk"),
            (r"__import__\s*\(", "Dynamic import - verify input"),
            (r"pickle\.loads?\s*\(", "Pickle operations - potential deserialization vulnerability"),
            (r"subprocess\..*shell\s*=\s*True", "Shell=True in subprocess - command injection risk"),
            (r'f["\'].*SELECT.*{', "Possible SQL injection in f-string"),
            (r'password\s*=\s*["\'][^"\']+["\']', "Hardcoded password detected"),
            (r'api_key\s*=\s*["\'][^"\']+["\']', "Hardcoded API key detected"),
            (r'secret\s*=\s*["\'][^"\']+["\']', "Hardcoded secret detected"),
            (r"input\s*\([^)]*\)", "Input without validation - verify sanitization"),
        ],
        "javascript": [
            (r"eval\s*\(", "Use of eval() - potential code injection"),
            (r'innerHTML\s*=', "innerHTML assignment - potential XSS"),
            (r'document\.write\s*\(', "document.write - potential XSS"),
            (r'password\s*[:=]\s*["\'][^"\']+["\']', "Hardcoded password"),
        ]
    }

    patterns = security_patterns.get(language, security_patterns.get("python", []))

    lines = code.split("\n")
    for i, line in enumerate(lines, 1):
        for pattern, message in patterns:
            if re.search(pattern, line, re.IGNORECASE):
                issues.append({
                    "line": i,
                    "severity": "HIGH",
                    "category": "security",
                    "description": message,
                    "code": line.strip()[:50]
                })

    return issues


def review_menu() -> None:
    """Display the code review menu."""
    from .display import info_panel, error_panel, success_panel

    while True:
        console.clear()
        console.print(Panel(
            "[bold]Code Review[/bold]\n\n"
            "Analyze code for bugs, security issues, performance problems,\n"
            "and best practices violations.",
            title="E.T.O.S Code Reviewer",
            border_style="cyan"
        ))

        console.print("\n[bold]Options:[/bold]")
        console.print("  1. Review File")
        console.print("  2. Review Code Snippet")
        console.print("  3. Quick Security Scan")
        console.print("  4. Review with Specific Categories")
        console.print("  5. Back\n")

        choice = Prompt.ask("Select option", default="1")

        if choice == "1":
            review_file_flow()
        elif choice == "2":
            review_snippet_flow()
        elif choice == "3":
            security_scan_flow()
        elif choice == "4":
            review_categories_flow()
        elif choice == "5":
            break


def review_file_flow() -> None:
    """Flow for reviewing a file."""
    console.print("\n[bold cyan]Review File[/bold cyan]\n")

    file_path = Prompt.ask("File path")

    if not os.path.exists(file_path):
        console.print(f"[red]File not found: {file_path}[/red]")
        Prompt.ask("Press Enter to continue")
        return

    console.print(f"[cyan]Reviewing {file_path}...[/cyan]")

    result = review_file(file_path)

    if result["success"]:
        display_review_results(result)
    else:
        error_panel(result.get("error", "Review failed"))

    Prompt.ask("\nPress Enter to continue")


def review_snippet_flow() -> None:
    """Flow for reviewing a code snippet."""
    console.print("\n[bold cyan]Review Code Snippet[/bold cyan]\n")
    console.print("[dim]Paste your code. Press Enter twice when done:[/dim]\n")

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

    code = "\n".join(lines).strip()

    if not code:
        console.print("[yellow]No code provided[/yellow]")
        Prompt.ask("Press Enter to continue")
        return

    language = Prompt.ask("Language", default="python")

    console.print("\n[cyan]Reviewing code...[/cyan]")

    result = review_code(code, language)

    if result["success"]:
        display_review_results(result)
    else:
        error_panel(result.get("error", "Review failed"))

    Prompt.ask("\nPress Enter to continue")


def security_scan_flow() -> None:
    """Flow for quick security scan."""
    console.print("\n[bold cyan]Quick Security Scan[/bold cyan]\n")

    file_path = Prompt.ask("File path (or leave empty to paste code)", default="")

    if file_path and os.path.exists(file_path):
        try:
            with open(file_path, "r") as f:
                code = f.read()
            language = detect_language(file_path)
        except Exception as e:
            console.print(f"[red]Error reading file: {e}[/red]")
            Prompt.ask("Press Enter to continue")
            return
    else:
        # Paste code
        console.print("[dim]Paste code (Enter twice to finish):[/dim]")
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
        code = "\n".join(lines).strip()
        language = Prompt.ask("Language", default="python")

    console.print("\n[cyan]Scanning for security issues...[/cyan]")

    issues = quick_security_scan(code, language)

    if issues:
        console.print(f"\n[yellow]Found {len(issues)} potential security issues:[/yellow]\n")

        table = Table(show_header=True)
        table.add_column("Line", width=6)
        table.add_column("Issue", width=80)

        for issue in issues:
            table.add_row(str(issue["line"]), issue["description"])

        console.print(table)

        if Confirm.ask("\nGet detailed analysis?"):
            from .ai_core import call_ai

            prompt = f"""Analyze these security concerns in detail:
{chr(10).join([f"Line {i['line']}: {i['description']}" for i in issues])}

Code:
{code}

For each issue, explain:
1. Why it's a security risk
2. How it could be exploited
3. How to fix it properly"""

            result = call_ai(prompt, max_tokens=2000)

            if result["success"]:
                info_panel("Security Analysis", result["content"])
    else:
        success_panel("No obvious security issues detected!")

    Prompt.ask("\nPress Enter to continue")


def review_categories_flow() -> None:
    """Flow for reviewing with specific categories."""
    console.print("\n[bold cyan]Review with Categories[/bold cyan]\n")

    console.print("Available categories:")
    for i, (cat, desc) in enumerate(REVIEW_CATEGORIES.items(), 1):
        console.print(f"  {i}. {cat} - {desc}")

    console.print("\n[dim]Enter category numbers separated by commas, or 'all'[/dim]")
    categories_input = Prompt.ask("Categories", default="all")

    if categories_input.lower() == "all":
        selected_categories = list(REVIEW_CATEGORIES.keys())
    else:
        try:
            indices = [int(x.strip()) for x in categories_input.split(",")]
            cat_list = list(REVIEW_CATEGORIES.keys())
            selected_categories = [cat_list[i-1] for i in indices if 0 < i <= len(cat_list)]
        except (ValueError, IndexError):
            selected_categories = list(REVIEW_CATEGORIES.keys())

    file_path = Prompt.ask("File path")

    if not os.path.exists(file_path):
        console.print(f"[red]File not found: {file_path}[/red]")
        Prompt.ask("Press Enter to continue")
        return

    console.print(f"\n[cyan]Reviewing {file_path} for {', '.join(selected_categories)}...[/cyan]")

    result = review_file(file_path, selected_categories)

    if result["success"]:
        display_review_results(result)
    else:
        error_panel(result.get("error", "Review failed"))

    Prompt.ask("\nPress Enter to continue")
