"""
Termux Management Module - Termux system management for E.T.O.S ShellMate

Features:
- Package management (pkg, pip, npm, cargo)
- System diagnostics
- Process management
- Network troubleshooting
- Termux-specific support
"""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn
import subprocess
import os
import re
import shutil
from typing import Dict, List, Optional, Tuple

console = Console()


def is_termux() -> bool:
    """Check if running in Termux environment."""
    return os.path.exists("/data/data/com.termux") or "termux" in os.environ.get("PREFIX", "").lower()


def run_command(cmd: str, timeout: int = 30) -> Tuple[int, str, str]:
    """
    Run a shell command.

    Args:
        cmd: Command to execute
        timeout: Timeout in seconds

    Returns:
        Tuple of (exit_code, stdout, stderr)
    """
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "Command timed out"
    except Exception as e:
        return -1, "", str(e)


def get_system_info() -> Dict:
    """
    Gather system diagnostics information.

    Returns:
        Dictionary with system info
    """
    info = {
        "cpu": get_cpu_info(),
        "memory": get_memory_info(),
        "storage": get_storage_info(),
        "battery": get_battery_info(),
        "network": get_network_info(),
        "android": get_android_info(),
        "uptime": get_uptime()
    }

    return info


def get_cpu_info() -> Dict:
    """Get CPU information."""
    cpu_info = {"cores": os.cpu_count() or 1}

    # Try to get CPU model
    try:
        with open("/proc/cpuinfo", "r") as f:
            content = f.read()
            # Look for model name
            match = re.search(r"model name\s*:\s*(.+)", content)
            if match:
                cpu_info["model"] = match.group(1).strip()
            # Alternative for ARM
            match = re.search(r"Hardware\s*:\s*(.+)", content)
            if match:
                cpu_info["model"] = match.group(1).strip()
    except Exception:
        pass

    # Try to get CPU usage
    code, stdout, _ = run_command("grep 'cpu ' /proc/stat | awk '{print $2, $3, $4, $5}'")
    if stdout:
        parts = stdout.strip().split()
        if len(parts) >= 4:
            try:
                idle = int(parts[3])
                total = sum(int(x) for x in parts)
                used = total - idle
                cpu_info["usage"] = round(used / total * 100, 1) if total > 0 else 0
            except Exception:
                pass

    return cpu_info


def get_memory_info() -> Dict:
    """Get memory information."""
    mem_info = {"total": 0, "used": 0, "free": 0, "available": 0}

    try:
        with open("/proc/meminfo", "r") as f:
            for line in f:
                if "MemTotal" in line:
                    mem_info["total"] = int(re.search(r'\d+', line).group()) * 1024
                elif "MemFree" in line:
                    mem_info["free"] = int(re.search(r'\d+', line).group()) * 1024
                elif "MemAvailable" in line:
                    mem_info["available"] = int(re.search(r'\d+', line).group()) * 1024

        mem_info["used"] = mem_info["total"] - mem_info["available"]

    except Exception:
        # Fallback to free command
        code, stdout, _ = run_command("free -b")
        if stdout:
            parts = stdout.split("\n")
            if len(parts) >= 2:
                values = parts[1].split()
                if len(values) >= 4:
                    try:
                        mem_info["total"] = int(values[1])
                        mem_info["used"] = int(values[2])
                        mem_info["free"] = int(values[3])
                    except Exception:
                        pass

    return mem_info


def get_storage_info() -> Dict:
    """Get storage information."""
    storage = []

    code, stdout, _ = run_command("df -B1 -h")

    if stdout:
        for line in stdout.split("\n")[1:]:
            parts = line.split()
            if len(parts) >= 6:
                try:
                    storage.append({
                        "filesystem": parts[0],
                        "size": parts[1],
                        "used": parts[2],
                        "available": parts[3],
                        "percent": parts[4],
                        "mount": parts[5]
                    })
                except Exception:
                    continue

    return storage


def get_battery_info() -> Dict:
    """Get battery information (Android/Termux specific)."""
    battery = {"percent": None, "status": None, "temperature": None}

    if is_termux():
        # Try termux-battery-status
        code, stdout, _ = run_command("termux-battery-status")
        if code == 0 and stdout:
            try:
                import json
                data = json.loads(stdout)
                battery["percent"] = data.get("percentage")
                battery["status"] = data.get("status")
                battery["temperature"] = data.get("temperature")
            except Exception:
                pass

    return battery


def get_network_info() -> Dict:
    """Get network information."""
    network = {"type": "Unknown", "ip": None, "interface": None}

    # Get IP address
    code, stdout, _ = run_command("ip route get 1 | awk '{print $7}'")
    if stdout:
        network["ip"] = stdout.strip()

    # Try alternative
    if not network["ip"]:
        code, stdout, _ = run_command("hostname -I 2>/dev/null || ifconfig | grep 'inet ' | grep -v 127.0.0.1 | head -1 | awk '{print $2}'")
        if stdout:
            network["ip"] = stdout.strip()

    # Check if WiFi or mobile
    if is_termux():
        code, stdout, _ = run_command("termux-wifi-connectioninfo 2>/dev/null | head -1")
        if code == 0:
            network["type"] = "WiFi"
        else:
            network["type"] = "Mobile"

    return network


def get_android_info() -> Dict:
    """Get Android/Termux version info."""
    android = {"version": None, "termux_version": None}

    # Try getprop for Android version
    code, stdout, _ = run_command("getprop ro.build.version.release")
    if stdout:
        android["version"] = stdout.strip()

    # Termux version
    if is_termux():
        try:
            with open("/data/data/com.termux/files/usr/lib/termux-info", "r") as f:
                android["termux_version"] = f.read().strip()
        except Exception:
            pass

    return android


def get_uptime() -> str:
    """Get system uptime."""
    try:
        with open("/proc/uptime", "r") as f:
            uptime_seconds = float(f.read().split()[0])

        days = int(uptime_seconds // 86400)
        hours = int((uptime_seconds % 86400) // 3600)
        minutes = int((uptime_seconds % 3600) // 60)

        parts = []
        if days > 0:
            parts.append(f"{days} day{'s' if days > 1 else ''}")
        if hours > 0:
            parts.append(f"{hours} hour{'s' if hours > 1 else ''}")
        if minutes > 0:
            parts.append(f"{minutes} min{'s' if minutes > 1 else ''}")

        return ", ".join(parts) if parts else "Less than a minute"

    except Exception:
        return "Unknown"


def get_top_processes(sort_by: str = "cpu", limit: int = 10) -> List[Dict]:
    """Get top processes by CPU or memory usage."""
    processes = []

    args = "--sort=-%cpu" if sort_by == "cpu" else "--sort=-%mem"

    code, stdout, _ = run_command(f"ps aux {args} | head -{limit+1}")

    if stdout:
        for line in stdout.split("\n")[1:limit+1]:
            parts = line.split()
            if len(parts) >= 11:
                try:
                    processes.append({
                        "user": parts[0],
                        "pid": parts[1],
                        "cpu": parts[2],
                        "mem": parts[3],
                        "command": " ".join(parts[10:])
                    })
                except Exception:
                    continue

    return processes


def check_package_updates() -> Dict:
    """Check for available package updates."""
    updates = {"pkg": [], "pip": [], "npm": []}

    # Termux pkg
    if is_termux():
        code, stdout, _ = run_command("pkg list-upgradable")
        if stdout:
            for line in stdout.split("\n"):
                if line and not line.startswith("Listing"):
                    parts = line.split()
                    if len(parts) >= 3:
                        updates["pkg"].append({
                            "package": parts[0],
                            "current": parts[1],
                            "new": parts[2]
                        })

    # pip packages
    code, stdout, _ = run_command("pip list --outdated 2>/dev/null")
    if stdout:
        for line in stdout.split("\n")[2:]:
            if line:
                parts = line.split()
                if len(parts) >= 3:
                    updates["pip"].append({
                        "package": parts[0],
                        "current": parts[1],
                        "new": parts[2]
                    })

    # npm packages (if package.json exists)
    if os.path.exists("package.json"):
        code, stdout, _ = run_command("npm outdated --json 2>/dev/null")
        if stdout:
            try:
                import json
                npm_data = json.loads(stdout)
                for pkg, info in npm_data.items():
                    updates["npm"].append({
                        "package": pkg,
                        "current": info.get("current", ""),
                        "new": info.get("latest", "")
                    })
            except Exception:
                pass

    return updates


def termux_management_menu() -> None:
    """Display the Termux management menu."""
    from .display import info_panel, error_panel, success_panel, table_display

    while True:
        in_termux = is_termux()

        console.clear()
        console.print(Panel(
            "[bold]Termux Management[/bold]\n\n" +
            ("[green]Running in Termux[/green]" if in_termux else "[yellow]Not in Termux environment[/yellow]"),
            title="E.T.O.S Termux Manager",
            border_style="cyan"
        ))

        console.print("\n[bold]Options:[/bold]")
        console.print("  1. System Diagnostics")
        console.print("  2. Process Manager")
        console.print("  3. Package Manager")
        console.print("  4. Check Updates")
        console.print("  5. Network Tools")
        console.print("  6. Storage Permissions" if in_termux else "  6. (Storage Permissions - Termux only)")
        console.print("  7. Termux API Help" if in_termux else "  7. (Termux API Help - Termux only)")
        console.print("  8. Back\n")

        choice = Prompt.ask("Select option", default="1")

        if choice == "1":
            diagnostics_flow()
        elif choice == "2":
            process_manager_flow()
        elif choice == "3":
            package_manager_flow()
        elif choice == "4":
            check_updates_flow()
        elif choice == "5":
            network_tools_flow()
        elif choice == "6":
            if in_termux:
                storage_permissions_flow()
            else:
                console.print("[yellow]This feature is only available in Termux[/yellow]")
                Prompt.ask("Press Enter to continue")
        elif choice == "7":
            if in_termux:
                termux_api_help_flow()
            else:
                console.print("[yellow]This feature is only available in Termux[/yellow]")
                Prompt.ask("Press Enter to continue")
        elif choice == "8":
            break


def diagnostics_flow() -> None:
    """Show system diagnostics."""
    console.print("\n[bold cyan]System Diagnostics[/bold cyan]\n")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("[cyan]Gathering system info...", total=None)
        info = get_system_info()

    # Build display
    lines = []

    # CPU
    cpu = info.get("cpu", {})
    cpu_line = f"CPU: {cpu.get('model', 'Unknown')}"
    if cpu.get("cores"):
        cpu_line += f" ({cpu['cores']} cores)"
    if cpu.get("usage") is not None:
        cpu_line += f" | Usage: {cpu['usage']}%"
    lines.append(cpu_line)

    # Memory
    mem = info.get("memory", {})
    total_mb = mem.get("total", 0) / (1024 * 1024)
    used_mb = mem.get("used", 0) / (1024 * 1024)
    if total_mb > 0:
        percent = (used_mb / total_mb * 100)
        lines.append(f"RAM: {used_mb:.0f} MB / {total_mb:.0f} MB ({percent:.1f}%)")

    # Storage
    storage = info.get("storage", [])
    for s in storage[:3]:
        if '/' in s.get("mount", ""):
            lines.append(f"Disk {s['mount']}: {s['used']} / {s['size']} ({s['percent']})")

    # Battery
    battery = info.get("battery", {})
    if battery.get("percent"):
        battery_line = f"Battery: {battery['percent']}%"
        if battery.get("status"):
            battery_line += f" ({battery['status']})"
        lines.append(battery_line)

    # Network
    network = info.get("network", {})
    if network.get("ip"):
        lines.append(f"Network: {network.get('type', 'Unknown')} | IP: {network['ip']}")

    # Android
    android = info.get("android", {})
    if android.get("version"):
        lines.append(f"Android: {android['version']}")
    if android.get("termux_version"):
        lines.append(f"Termux: {android['termux_version']}")

    # Uptime
    lines.append(f"Uptime: {info.get('uptime', 'Unknown')}")

    console.print(Panel("\n".join(lines), title="System Info", border_style="cyan"))

    Prompt.ask("\nPress Enter to continue")


def process_manager_flow() -> None:
    """Process manager interface."""
    while True:
        console.print("\n[bold cyan]Process Manager[/bold cyan]\n")
        console.print("  1. Top CPU processes")
        console.print("  2. Top Memory processes")
        console.print("  3. Kill by PID")
        console.print("  4. Kill by name")
        console.print("  5. Back\n")

        choice = Prompt.ask("Select option", default="1")

        if choice in ["1", "2"]:
            sort_by = "cpu" if choice == "1" else "mem"
            limit = Prompt.ask("Number of processes", default="10")

            try:
                limit = int(limit)
            except ValueError:
                limit = 10

            processes = get_top_processes(sort_by=sort_by, limit=limit)

            if processes:
                table = Table(show_header=True)
                table.add_column("PID", width=8)
                table.add_column("CPU%", width=7)
                table.add_column("MEM%", width=7)
                table.add_column("User", width=10)
                table.add_column("Command")

                for p in processes:
                    table.add_row(p["pid"], p["cpu"], p["mem"], p["user"], p["command"][:40])

                console.print(table)
            else:
                console.print("[yellow]No processes found[/yellow]")

            Prompt.ask("\nPress Enter to continue")

        elif choice == "3":
            pid = Prompt.ask("Enter PID to kill")
            if pid.isdigit():
                force = Confirm.ask("Force kill (SIGKILL)?")
                sig = "9" if force else "15"
                code, _, stderr = run_command(f"kill -{sig} {pid}")

                if code == 0:
                    console.print(f"[green]Process {pid} killed[/green]")
                else:
                    console.print(f"[red]Failed to kill: {stderr}[/red]")

            Prompt.ask("Press Enter to continue")

        elif choice == "4":
            name = Prompt.ask("Process name to kill")
            if name:
                code, stdout, stderr = run_command(f"pkill -f {name}")

                if code == 0:
                    console.print(f"[green]Processes matching '{name}' killed[/green]")
                else:
                    console.print(f"[red]Failed: {stderr}[/red]")

            Prompt.ask("Press Enter to continue")

        elif choice == "5":
            break


def package_manager_flow() -> None:
    """Package manager interface."""
    while True:
        console.print("\n[bold cyan]Package Manager[/bold cyan]\n")
        console.print("  1. Search package")
        console.print("  2. Install package (pkg)")
        console.print("  3. Install package (pip)")
        console.print("  4. Install package (npm)")
        console.print("  5. Update packages")
        console.print("  6. Remove package")
        console.print("  7. List installed")
        console.print("  8. Back\n")

        choice = Prompt.ask("Select option", default="1")

        if choice == "1":
            query = Prompt.ask("Search query")
            console.print("\n[cyan]Searching...[/cyan]\n")

            # Search in pkg
            code, stdout, _ = run_command(f"pkg search {query}")
            if stdout:
                console.print("[bold]Termux packages:[/bold]")
                console.print(stdout[:500])

            # Search in pip
            code, stdout, _ = run_command(f"pip search {query} 2>/dev/null || pip index versions {query} 2>/dev/null")
            if stdout:
                console.print("\n[bold]Python packages:[/bold]")
                console.print(stdout[:500])

            Prompt.ask("\nPress Enter to continue")

        elif choice == "2":
            pkg = Prompt.ask("Package name")
            console.print(f"\n[cyan]Installing {pkg}...[/cyan]\n")
            code, stdout, stderr = run_command(f"pkg install -y {pkg}")
            console.print(stdout or stderr)
            Prompt.ask("\nPress Enter to continue")

        elif choice == "3":
            pkg = Prompt.ask("Package name")
            console.print(f"\n[cyan]Installing {pkg}...[/cyan]\n")
            code, stdout, stderr = run_command(f"pip install {pkg}")
            console.print(stdout or stderr)
            Prompt.ask("\nPress Enter to continue")

        elif choice == "4":
            pkg = Prompt.ask("Package name")
            console.print(f"\n[cyan]Installing {pkg}...[/cyan]\n")
            code, stdout, stderr = run_command(f"npm install {pkg}")
            console.print(stdout or stderr)
            Prompt.ask("\nPress Enter to continue")

        elif choice == "5":
            console.print("\n[cyan]Updating packages...[/cyan]\n")

            if is_termux():
                console.print("[dim]Updating Termux packages...[/dim]")
                run_command("pkg update -y")

            console.print("[dim]Updating pip packages...[/dim]")
            run_command("pip install --upgrade pip")

            success_panel("Packages updated")
            Prompt.ask("\nPress Enter to continue")

        elif choice == "6":
            pkg = Prompt.ask("Package name")
            console.print("\nChoose removal method:")
            console.print("  1. pkg uninstall")
            console.print("  2. pip uninstall")
            console.print("  3. npm uninstall")

            method = Prompt.ask("Select", default="1")

            if method == "1":
                run_command(f"pkg uninstall -y {pkg}")
            elif method == "2":
                run_command(f"pip uninstall -y {pkg}")
            elif method == "3":
                run_command(f"npm uninstall {pkg}")

            Prompt.ask("\nPress Enter to continue")

        elif choice == "7":
            console.print("\n[cyan]Installed packages:[/cyan]\n")

            if is_termux():
                console.print("[bold]Termux:[/bold]")
                run_command("pkg list-installed | head -20")

            console.print("\n[bold]Python:[/bold]")
            run_command("pip list 2>/dev/null | head -20")

            Prompt.ask("\nPress Enter to continue")

        elif choice == "8":
            break


def check_updates_flow() -> None:
    """Check for package updates."""
    console.print("\n[bold cyan]Checking for Updates[/bold cyan]\n")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("[cyan]Checking...", total=None)
        updates = check_package_updates()

    total = sum(len(v) for v in updates.values())

    if total == 0:
        success_panel("All packages are up to date!")
    else:
        console.print(f"[yellow]Found {total} updates available[/yellow]\n")

        for manager, pkgs in updates.items():
            if pkgs:
                console.print(f"\n[bold]{manager.upper()}:[/bold]")
                for p in pkgs:
                    console.print(f"  {p['package']}: {p['current']} -> {p['new']}")

        if Confirm.ask("\nUpdate all packages?"):
            if updates["pkg"]:
                console.print("[cyan]Updating Termux packages...[/cyan]")
                run_command("pkg upgrade -y")

            if updates["pip"]:
                console.print("[cyan]Updating Python packages...[/cyan]")
                for p in updates["pip"]:
                    run_command(f"pip install --upgrade {p['package']}")

            if updates["npm"]:
                run_command("npm update")

            success_panel("Updates complete!")

    Prompt.ask("\nPress Enter to continue")


def network_tools_flow() -> None:
    """Network troubleshooting tools."""
    while True:
        console.print("\n[bold cyan]Network Tools[/bold cyan]\n")
        console.print("  1. Show IP address")
        console.print("  2. Ping host")
        console.print("  3. Check port")
        console.print("  4. DNS lookup")
        console.print("  5. Network interfaces")
        console.print("  6. Back\n")

        choice = Prompt.ask("Select option", default="1")

        if choice == "1":
            console.print("\n[cyan]Your IP addresses:[/cyan]\n")
            run_command("hostname -I 2>/dev/null || ip addr show | grep 'inet ' | awk '{print $2}'")

            console.print("\n[dim]Public IP:[/dim]")
            run_command("curl -s ifconfig.me")

            Prompt.ask("\nPress Enter to continue")

        elif choice == "2":
            host = Prompt.ask("Host to ping")
            count = Prompt.ask("Count", default="5")
            console.print(f"\n[cyan]Pinging {host}...[/cyan]\n")
            run_command(f"ping -c {count} {host}")
            Prompt.ask("\nPress Enter to continue")

        elif choice == "3":
            host = Prompt.ask("Host")
            port = Prompt.ask("Port")
            console.print(f"\n[cyan]Checking {host}:{port}...[/cyan]\n")
            run_command(f"nc -zv {host} {port} 2>&1 || echo 'Port check failed'")
            Prompt.ask("\nPress Enter to continue")

        elif choice == "4":
            domain = Prompt.ask("Domain")
            console.print(f"\n[cyan]Looking up {domain}...[/cyan]\n")
            run_command(f"nslookup {domain} 2>/dev/null || dig {domain}")
            Prompt.ask("\nPress Enter to continue")

        elif choice == "5":
            console.print("\n[cyan]Network interfaces:[/cyan]\n")
            run_command("ifconfig 2>/dev/null || ip addr show")
            Prompt.ask("\nPress Enter to continue")

        elif choice == "6":
            break


def storage_permissions_flow() -> None:
    """Setup Termux storage permissions."""
    console.print("\n[bold cyan]Storage Permissions Setup[/bold cyan]\n")

    console.print(Panel(
        "To access your device's shared storage in Termux:\n\n"
        "1. Run: [bold]termux-setup-storage[/bold]\n"
        "2. Accept the permission request when prompted\n"
        "3. A '~/storage' directory will be created\n\n"
        "[dim]The storage directory contains symlinks to common folders like Downloads, DCIM, etc.[/dim]",
        border_style="cyan"
    ))

    if Confirm.ask("\nRun termux-setup-storage now?"):
        code, stdout, stderr = run_command("termux-setup-storage")

        if code == 0:
            success_panel("Storage setup complete!\nAccess your files in ~/storage/")
        else:
            console.print(f"[red]Setup failed or cancelled: {stderr}[/red]")

    Prompt.ask("\nPress Enter to continue")


def termux_api_help_flow() -> None:
    """Show Termux API help and examples."""
    console.print(Panel(
        """[bold]Termux API Commands[/bold]

[bold cyan]Battery:[/bold]
  termux-battery-status - Show battery info

[bold cyan]Clipboard:[/bold]
  termux-clipboard-get - Get clipboard content
  termux-clipboard-set "text" - Set clipboard

[bold cyan]Device Info:[/bold]
  termux-telephony-deviceinfo - Device info
  termux-wifi-connectioninfo - WiFi info

[bold cyan]File Sharing:[/bold]
  termux-share file.txt - Share a file
  termux-open file.txt - Open with default app

[bold cyan]Media:[/bold]
  termux-camera-photo -c 1 photo.jpg - Take photo
  termux-media-player play file.mp3 - Play audio
  termux-media-scan file - Add to gallery

[bold cyan]Notifications:[/bold]
  termux-notification --title "Test" --content "Hello"

[bold cyan]Sensors:[/bold]
  termux-sensor -s "accelerometer" -d 1000 - Get sensor data

[bold cyan]TTS (Text-to-Speech):[/bold]
  termux-tts-speak "Hello world" - Speak text

[bold cyan]Voice:[/bold]
  termux-microphone-record -f output.wav -l 5 - Record audio

[bold cyan]Vibration:[/bold]
  termux-vibrate -d 500 - Vibrate for 500ms

[bold cyan]WiFi:[/bold]
  termux-wifi-enable true - Enable WiFi
  termux-wifi-scan - Scan networks

[dim]Install: pkg install termux-api[/dim]""",
        title="Termux API Reference",
        border_style="cyan"
    ))

    Prompt.ask("\nPress Enter to continue")
