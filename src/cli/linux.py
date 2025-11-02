"""Linux system CLI shortcuts for quick diagnostics without LLM overhead."""

import typer
from rich.console import Console
from rich.panel import Panel

from ..tools.linux_tools import (
    analyze_log_file,
    check_cpu_usage,
    check_disk_usage,
    check_memory_usage,
    check_network_connections,
    check_system_logs,
    get_process_list,
    get_system_info,
)
from ..utils.logger import setup_logger

app = typer.Typer(help="Linux system diagnostics (direct commands, no LLM)")
console = Console()
logger = setup_logger("linux_cli")


@app.command("cpu")
def cpu() -> None:
    """Check CPU usage."""
    console.print(Panel("[bold]CPU Usage[/bold]", title="💻 CPU"))
    try:
        result = check_cpu_usage.invoke({})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to check CPU: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("memory")
def memory() -> None:
    """Check memory usage."""
    console.print(Panel("[bold]Memory Usage[/bold]", title="🧠 Memory"))
    try:
        result = check_memory_usage.invoke({})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to check memory: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("disk")
def disk() -> None:
    """Check disk usage."""
    console.print(Panel("[bold]Disk Usage[/bold]", title="💾 Disk"))
    try:
        result = check_disk_usage.invoke({})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to check disk: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("ps")
def ps(
    filter_name: str = typer.Option(None, "-f", "--filter", help="Filter processes by name"),
) -> None:
    """List running processes."""
    console.print(Panel("[bold]Process List[/bold]", title="🔄 Processes"))
    try:
        result = get_process_list.invoke({"filter_name": filter_name})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to list processes: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("logs")
def logs(
    service: str = typer.Option(None, "-s", "--service", help="Systemd service name"),
    lines: int = typer.Option(50, "-n", "--lines", help="Number of lines to show"),
) -> None:
    """Check system logs (journalctl)."""
    console.print(Panel("[bold]System Logs[/bold]", title="📜 Logs"))
    try:
        result = check_system_logs.invoke({"service": service, "lines": lines})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to check logs: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("netstat")
def netstat() -> None:
    """Check network connections."""
    console.print(Panel("[bold]Network Connections[/bold]", title="🌐 Network"))
    try:
        result = check_network_connections.invoke({})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to check network: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("info")
def info() -> None:
    """Get system information."""
    console.print(Panel("[bold]System Information[/bold]", title="ℹ️ System"))
    try:
        result = get_system_info.invoke({})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to get system info: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("analyze-log")
def analyze_log(
    file_path: str = typer.Argument(..., help="Log file path"),
    pattern: str = typer.Option(None, "-p", "--pattern", help="Search pattern (regex)"),
    lines: int = typer.Option(100, "-n", "--lines", help="Number of lines to analyze"),
) -> None:
    """Analyze a log file."""
    console.print(Panel(f"[bold]File: {file_path}[/bold]", title="🔍 Log Analysis"))
    try:
        result = analyze_log_file.invoke({
            "file_path": file_path,
            "pattern": pattern,
            "lines": lines,
        })
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to analyze log: {e}", exc_info=True)
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()

