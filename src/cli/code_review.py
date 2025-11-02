"""Code review CLI shortcuts for quick analysis without LLM overhead."""

import typer
from rich.console import Console
from rich.panel import Panel

from ..tools.code_review_tools import (
    analyze_file_structure,
    check_code_complexity,
    check_code_coverage,
    check_dependencies,
    read_file_content,
    run_mypy_check,
    run_ruff_check,
    run_security_scan,
)
from ..utils.logger import setup_logger

app = typer.Typer(help="Code review and analysis (static tools, no LLM)")
console = Console()
logger = setup_logger("code_review_cli")


@app.command("lint")
def lint(
    path: str = typer.Argument(".", help="Path to Python file or directory"),
    fix: bool = typer.Option(False, "--fix", help="Automatically fix issues"),
) -> None:
    """Run Ruff linter on Python code."""
    console.print(Panel(f"[bold]Linting: {path}[/bold]", title="🔍 Ruff Lint"))
    try:
        result = run_ruff_check.invoke({"path": path, "fix": fix})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to run linter: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("types")
def types(
    path: str = typer.Argument(".", help="Path to Python file or directory"),
) -> None:
    """Run MyPy type checker."""
    console.print(Panel(f"[bold]Type checking: {path}[/bold]", title="🔬 MyPy"))
    try:
        result = run_mypy_check.invoke({"path": path})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to run type checker: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("security")
def security(
    path: str = typer.Argument(".", help="Path to Python file or directory"),
) -> None:
    """Run security vulnerability scan."""
    console.print(Panel(f"[bold]Security scan: {path}[/bold]", title="🔒 Security"))
    try:
        result = run_security_scan.invoke({"path": path})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to run security scan: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("complexity")
def complexity(
    path: str = typer.Argument(".", help="Path to Python file or directory"),
) -> None:
    """Analyze code complexity."""
    console.print(Panel(f"[bold]Complexity: {path}[/bold]", title="📊 Complexity"))
    try:
        result = check_code_complexity.invoke({"path": path})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to check complexity: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("coverage")
def coverage(
    path: str = typer.Argument("src", help="Source code path"),
    tests: str = typer.Option("tests", "-t", "--tests", help="Tests directory"),
) -> None:
    """Check test coverage."""
    console.print(Panel(f"[bold]Coverage: {path}[/bold]", title="✅ Coverage"))
    try:
        result = check_code_coverage.invoke({"path": path, "test_path": tests})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to check coverage: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("structure")
def structure(
    path: str = typer.Argument(".", help="Project directory"),
) -> None:
    """Analyze project file structure."""
    console.print(Panel(f"[bold]Structure: {path}[/bold]", title="📁 Structure"))
    try:
        result = analyze_file_structure.invoke({"path": path})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to analyze structure: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("deps")
def deps(
    path: str = typer.Argument(".", help="Project directory"),
) -> None:
    """Check dependencies for security vulnerabilities."""
    console.print(Panel(f"[bold]Dependencies: {path}[/bold]", title="📦 Dependencies"))
    try:
        result = check_dependencies.invoke({"path": path})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to check dependencies: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("read")
def read(
    file_path: str = typer.Argument(..., help="File path to read"),
    max_lines: int = typer.Option(500, "-n", "--lines", help="Max lines to read"),
) -> None:
    """Read file content for manual review."""
    console.print(Panel(f"[bold]File: {file_path}[/bold]", title="📄 Read"))
    try:
        result = read_file_content.invoke({"file_path": file_path, "max_lines": max_lines})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to read file: {e}", exc_info=True)
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()

