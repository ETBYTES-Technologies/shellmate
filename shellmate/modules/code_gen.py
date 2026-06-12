"""
Code Generation Module - Code generation and project scaffolding for E.T.O.S ShellMate

Features:
- Multi-language code generation (Python, JS, Go, Rust, Java, C/C++, HTML/CSS)
- Project scaffolding with proper structure
- Automatic dependency file generation
- Git initialization
"""

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.syntax import Syntax
import os
import json
from typing import Dict, List, Optional

console = Console()

# Supported languages
SUPPORTED_LANGUAGES = {
    "python": {"ext": ".py", "package_file": "requirements.txt"},
    "javascript": {"ext": ".js", "package_file": "package.json"},
    "typescript": {"ext": ".ts", "package_file": "package.json"},
    "go": {"ext": ".go", "package_file": "go.mod"},
    "rust": {"ext": ".rs", "package_file": "Cargo.toml"},
    "java": {"ext": ".java", "package_file": "pom.xml"},
    "c": {"ext": ".c", "package_file": None},
    "cpp": {"ext": ".cpp", "package_file": None},
    "html": {"ext": ".html", "package_file": None},
    "css": {"ext": ".css", "package_file": None},
    "bash": {"ext": ".sh", "package_file": None},
}

# Project templates
PROJECT_TEMPLATES = {
    "python_cli": {
        "files": {
            "README.md": "# {project_name}\n\nA Python CLI application.\n\n## Usage\n\n```bash\npython {project_name}.py\n```",
            ".gitignore": "__pycache__/\n*.pyc\n*.pyo\n.env\nvenv/\n.venv/",
            "{project_name}.py": 'import argparse\n\ndef main():\n    parser = argparse.ArgumentParser(description="{description}")\n    parser.add_argument("--version", action="version", version="1.0.0")\n    args = parser.parse_args()\n    print("Hello from {project_name}!")\n\nif __name__ == "__main__":\n    main()\n',
            "requirements.txt": "",
        }
    },
    "flask_app": {
        "files": {
            "README.md": "# {project_name}\n\nFlask web application.\n\n## Setup\n\n```bash\npip install -r requirements.txt\npython app.py\n```",
            ".gitignore": "__pycache__/\n*.pyc\n.env\nvenv/\ninstance/\n.db",
            "app.py": '''from flask import Flask, jsonify, request

app = Flask(__name__)

@app.route("/")
def index():
    return jsonify({{"message": "Welcome to {project_name}"}})

@app.route("/health")
def health():
    return jsonify({{"status": "healthy"}})

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
''',
            "requirements.txt": "flask>=2.0.0\npython-dotenv>=1.0.0",
            "config.py": '''import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
DEBUG = os.getenv("DEBUG", "True").lower() == "true"
''',
            ".env.example": "SECRET_KEY=your-secret-key\nDEBUG=True",
        }
    },
    "fastapi_app": {
        "files": {
            "README.md": "# {project_name}\n\nFastAPI application.\n\n## Setup\n\n```bash\npip install -r requirements.txt\nuvicorn main:app --reload\n```",
            ".gitignore": "__pycache__/\n*.pyc\n.env\nvenv/\n",
            "main.py": '''from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="{project_name}")

class Item(BaseModel):
    name: str
    description: str = None

@app.get("/")
def read_root():
    return {{"message": "Welcome to {project_name}"}}

@app.get("/health")
def health():
    return {{"status": "healthy"}}

@app.post("/items")
def create_item(item: Item):
    return {{"item": item}}
''',
            "requirements.txt": "fastapi>=0.100.0\nuvicorn>=0.23.0\npython-dotenv>=1.0.0",
        }
    },
    "node_app": {
        "files": {
            "README.md": "# {project_name}\n\nNode.js application.\n\n## Setup\n\n```bash\nnpm install\nnpm start\n```",
            ".gitignore": "node_modules/\n.env\ndist/\n",
            "index.js": '''const express = require('express');
const app = express();
const PORT = process.env.PORT || 3000;

app.use(express.json());

app.get('/', (req, res) => {{
    res.json({{ message: 'Welcome to {project_name}' }});
}});

app.get('/health', (req, res) => {{
    res.json({{ status: 'healthy' }});
}});

app.listen(PORT, () => {{
    console.log(`Server running on port ${{PORT}}`);
}});
''',
            "package.json": '''{{
  "name": "{project_name}",
  "version": "1.0.0",
  "main": "index.js",
  "scripts": {{
    "start": "node index.js",
    "dev": "nodemon index.js"
  }},
  "dependencies": {{
    "express": "^4.18.0"
  }},
  "devDependencies": {{
    "nodemon": "^3.0.0"
  }}
}}''',
        }
    },
    "react_app": {
        "files": {
            "README.md": "# {project_name}\n\nReact application created with E.T.O.S ShellMate.",
        },
        "note": "React apps should be created with: npx create-react-app {project_name}"
    },
    "go_cli": {
        "files": {
            "README.md": "# {project_name}\n\nGo CLI application.\n\n## Setup\n\n```bash\ngo mod tidy\ngo run main.go\n```",
            ".gitignore": "{project_name}\n*.exe\n",
            "main.go": '''package main

import (
    "fmt"
    "flag"
)

func main() {{
    help := flag.Bool("help", false, "Show help")
    flag.Parse()

    if *help {{
        fmt.Println("{project_name} - A Go CLI tool")
        return
    }}

    fmt.Println("Hello from {project_name}!")
}}
''',
            "go.mod": '''module {project_name}

go 1.21
''',
        }
    },
    "rust_cli": {
        "files": {
            "README.md": "# {project_name}\n\nRust CLI application.\n\n## Setup\n\n```bash\ncargo build --release\ncargo run\n```",
            ".gitignore": "target/\nCargo.lock\n",
            "src/main.rs": '''fn main() {{
    println!("Hello from {project_name}!");
}}
''',
            "Cargo.toml": '''[package]
name = "{project_name}"
version = "0.1.0"
edition = "2021"

[dependencies]
''',
        }
    },
}


def generate_code(prompt: str, language: str = "python", output_file: str = None) -> Dict:
    """
    Generate code based on user prompt using AI.

    Args:
        prompt: Description of what code to generate
        language: Target programming language
        output_file: Optional file path to save code

    Returns:
        Dictionary with generated code and metadata
    """
    from .ai_core import call_ai

    lang_key = language.lower()
    if lang_key not in SUPPORTED_LANGUAGES:
        return {
            "success": False,
            "error": f"Unsupported language: {language}. Supported: {', '.join(SUPPORTED_LANGUAGES.keys())}"
        }

    lang_config = SUPPORTED_LANGUAGES[lang_key]
    ext = lang_config["ext"]

    # Build the prompt for AI
    generation_prompt = f"""Generate production-ready {language} code based on this request:

{prompt}

Requirements:
1. Include proper error handling
2. Add helpful comments
3. Follow {language} best practices
4. Make the code production-ready
5. Include any necessary imports
6. Add a main entry point if applicable

Output ONLY the code, no explanations outside the code."""

    console.print(f"[cyan]Generating {language} code...[/cyan]")
    result = call_ai(generation_prompt, max_tokens=4000)

    if not result["success"]:
        return {
            "success": False,
            "error": result.get("error", "AI call failed")
        }

    code = result["content"]

    # Clean code blocks if present
    if "```" in code:
        lines = code.split("\n")
        cleaned_lines = []
        in_code_block = False
        for line in lines:
            if line.startswith("```"):
                if in_code_block:
                    in_code_block = False
                else:
                    in_code_block = True
                continue
            if in_code_block or not line.startswith("```"):
                cleaned_lines.append(line)
        code = "\n".join(cleaned_lines)

    code = code.strip()

    # Save to file if specified
    if output_file:
        # Add extension if not present
        if not output_file.endswith(ext):
            output_file = output_file + ext

        try:
            with open(output_file, "w") as f:
                f.write(code)
            file_saved = True
        except Exception as e:
            return {
                "success": True,
                "code": code,
                "error": f"Code generated but failed to save: {e}"
            }
    else:
        file_saved = False
        output_file = None

    return {
        "success": True,
        "code": code,
        "language": language,
        "file": output_file,
        "file_saved": file_saved
    }


def create_project(project_name: str, template: str, description: str = "") -> Dict:
    """
    Create a new project with proper scaffolding.

    Args:
        project_name: Name of the project
        template: Project template type
        description: Project description

    Returns:
        Dictionary with creation status and details
    """
    from .history import log_command

    template_key = template.lower().replace("-", "_")
    if template_key not in PROJECT_TEMPLATES:
        return {
            "success": False,
            "error": f"Unknown template: {template}. Available: {', '.join(PROJECT_TEMPLATES.keys())}"
        }

    template_config = PROJECT_TEMPLATES[template_key]

    # Check for special notes
    if "note" in template_config:
        return {
            "success": False,
            "error": template_config["note"]
        }

    # Create project directory
    project_dir = os.path.join(os.getcwd(), project_name)

    if os.path.exists(project_dir):
        return {
            "success": False,
            "error": f"Directory '{project_name}' already exists"
        }

    try:
        os.makedirs(project_dir, exist_ok=True)
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to create directory: {e}"
        }

    # Create files
    files_created = []

    for filename, content in template_config.get("files", {}).items():
        # Replace placeholders
        file_path = filename.format(project_name=project_name, description=description)
        file_content = content.format(project_name=project_name, description=description)

        full_path = os.path.join(project_dir, file_path)

        # Create subdirectories if needed
        dir_path = os.path.dirname(full_path)
        if dir_path:
            os.makedirs(dir_path, exist_ok=True)

        try:
            with open(full_path, "w") as f:
                f.write(file_content)
            files_created.append(file_path)
        except Exception as e:
            console.print(f"[yellow]Warning: Could not create {file_path}: {e}[/yellow]")

    # Initialize git
    git_init = Confirm.ask("Initialize Git repository?", default=True)

    if git_init:
        import subprocess
        try:
            subprocess.run(["git", "init"], cwd=project_dir, capture_output=True)
            subprocess.run(["git", "add", "."], cwd=project_dir, capture_output=True)
            subprocess.run(
                ["git", "commit", "-m", f"Initial commit: {project_name}"],
                cwd=project_dir,
                capture_output=True
            )
            git_initialized = True
        except Exception:
            git_initialized = False
    else:
        git_initialized = False

    log_command(f"create project {project_name}", True, f"Template: {template}")

    return {
        "success": True,
        "project_name": project_name,
        "template": template,
        "path": project_dir,
        "files_created": files_created,
        "git_initialized": git_initialized
    }


def code_generation_menu() -> None:
    """Display the code generation menu."""
    from .display import two_column_response, info_panel, error_panel, success_panel
    from .ai_core import call_ai

    while True:
        console.clear()
        console.print(Panel(
            "[bold]Code Generation[/bold]\n\n"
            "Generate production-ready code in multiple languages.\n"
            "Create complete projects with proper scaffolding.",
            title="E.T.O.S Code Generator",
            border_style="cyan"
        ))

        console.print("\n[bold]Options:[/bold]")
        console.print("  1. Generate Code")
        console.print("  2. Create Project")
        console.print("  3. View Templates")
        console.print("  4. Back\n")

        choice = Prompt.ask("Select option", default="1")

        if choice == "1":
            generate_code_flow()
        elif choice == "2":
            create_project_flow()
        elif choice == "3":
            show_templates()
        elif choice == "4":
            break


def generate_code_flow() -> None:
    """Interactive code generation flow."""
    from .display import two_column_response, code_panel, success_panel

    console.print("\n[bold cyan]Code Generation[/bold cyan]\n")

    # Get language
    console.print("[dim]Supported languages: python, javascript, typescript, go, rust, java, c, cpp, html, css, bash[/dim]")
    language = Prompt.ask("Language", default="python")

    # Get description
    description = Prompt.ask("Describe the code you want")

    if not description:
        console.print("[yellow]Description required[/yellow]")
        return

    # Get output file (optional)
    output_file = Prompt.ask("Output filename (optional, press Enter to skip)", default="")

    # Generate
    result = generate_code(description, language, output_file if output_file else None)

    if result["success"]:
        code = result["code"]

        # Display the code
        try:
            code_panel(code, language, title="Generated Code")
        except Exception:
            console.print(Panel(code, title="Generated Code"))

        # Show file status
        if result.get("file_saved"):
            success_panel(f"Code saved to {result['file']}")
        else:
            console.print("\n[yellow]Code not saved to file[/yellow]")
            save = Confirm.ask("Save to file?")
            if save:
                filename = Prompt.ask("Filename", default=f"generated{SUPPORTED_LANGUAGES.get(language, {}).get('ext', '')}")
                try:
                    with open(filename, "w") as f:
                        f.write(code)
                    success_panel(f"Saved to {filename}")
                except Exception as e:
                    console.print(f"[red]Failed to save: {e}[/red]")

        # Get explanation
        explanation_result = call_ai(
            f"Explain in 2-3 sentences what this {language} code does:\n{code[:500]}",
            max_tokens=150
        )
        explanation = explanation_result.get("content", "") if explanation_result.get("success") else ""

        console.print()
        info_panel("Code Explanation", explanation)

    else:
        error_panel(result.get("error", "Generation failed"))

    Prompt.ask("\nPress Enter to continue")


def create_project_flow() -> None:
    """Interactive project creation flow."""
    from .display import success_panel, error_panel, table_display

    console.print("\n[bold cyan]Project Creation[/bold cyan]\n")

    # Show available templates
    console.print("[dim]Available templates:\n")
    for i, template in enumerate(PROJECT_TEMPLATES.keys(), 1):
        console.print(f"  {i}. {template}")

    template = Prompt.ask("\nSelect template", default="python_cli")

    # Validate template
    if template.isdigit():
        idx = int(template) - 1
        templates = list(PROJECT_TEMPLATES.keys())
        if 0 <= idx < len(templates):
            template = templates[idx]
        else:
            console.print("[red]Invalid template number[/red]")
            Prompt.ask("Press Enter to continue")
            return

    # Get project details
    project_name = Prompt.ask("Project name")

    if not project_name:
        console.print("[yellow]Project name required[/yellow]")
        Prompt.ask("Press Enter to continue")
        return

    description = Prompt.ask("Description (optional)", default="")

    # Create project
    result = create_project(project_name, template, description)

    if result["success"]:
        console.print()
        success_panel(
            f"Project '{project_name}' created successfully!",
            f"Path: {result['path']}\n"
            f"Files: {len(result['files_created'])}\n"
            f"Git: {'Initialized' if result['git_initialized'] else 'Skipped'}"
        )

        console.print("\n[bold]Files created:[/bold]")
        for f in result["files_created"]:
            console.print(f"  - {f}")

        console.print(f"\n[cyan]cd {project_name} to start working![/cyan]")
    else:
        error_panel(result.get("error", "Project creation failed"))

    Prompt.ask("\nPress Enter to continue")


def show_templates() -> None:
    """Display available project templates."""
    from .display import table_display

    console.print("\n[bold cyan]Available Project Templates[/bold cyan]\n")

    rows = []
    for template, config in PROJECT_TEMPLATES.items():
        file_count = len(config.get("files", {}))
        note = config.get("note", "")
        status = "[dim]See note[/dim]" if note else f"{file_count} files"
        rows.append([template, status])

    table_display("Templates", ["Template", "Files"], rows)
    Prompt.ask("\nPress Enter to continue")


def generate_function(language: str, function_description: str) -> Dict:
    """
    Generate a single function.

    Args:
        language: Programming language
        function_description: Description of function behavior

    Returns:
        Dictionary with generated function
    """
    from .ai_core import call_ai

    prompt = f"""Generate a well-documented {language} function that:
{function_description}

Include:
1. Proper parameter types/annotations
2. Return type/annotation
3. Docstring/documentation
4. Error handling
5. Example usage in comments

Output ONLY the function code."""

    result = call_ai(prompt, max_tokens=2000)

    return result


def generate_class(language: str, class_description: str) -> Dict:
    """
    Generate a class definition.

    Args:
        language: Programming language
        class_description: Description of class and its methods

    Returns:
        Dictionary with generated class
    """
    from .ai_core import call_ai

    prompt = f"""Generate a well-designed {language} class that:
{class_description}

Include:
1. Constructor with proper parameters
2. Key methods
3. Properties/accessors
4. Docstrings/documentation
5. Type hints/annotations
6. Example usage in comments

Output ONLY the class code."""

    result = call_ai(prompt, max_tokens=3000)

    return result


def generate_test(code: str, language: str = "python") -> Dict:
    """
    Generate unit tests for given code.

    Args:
        code: Code to generate tests for
        language: Programming language

    Returns:
        Dictionary with generated tests
    """
    from .ai_core import call_ai

    prompt = f"""Generate comprehensive unit tests for this {language} code:

{code}

Include:
1. Test cases for normal operation
2. Edge cases
3. Error cases
4. Setup/teardown if needed

Use appropriate testing framework for {language}:
- Python: pytest
- JavaScript: Jest
- Java: JUnit
- Go: testing package
- Rust: #[cfg(test)]

Output ONLY the test code."""

    result = call_ai(prompt, max_tokens=3000)

    return result
