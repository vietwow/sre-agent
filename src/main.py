"""Main entry point for the SRE multi-agent system."""

import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from .utils.config import get_settings
from .utils.logger import setup_logger
from .workflows.supervisor import run_sre_workflow

app = typer.Typer(help="SRE Multi-Agent System for DevOps troubleshooting")
console = Console()
logger = setup_logger("main")

# Import CLI modules for registration
from .cli import k8s as k8s_cli
from .cli import iac as iac_cli
from .cli import cloud as cloud_cli
from .cli import linux as linux_cli
from .cli import code_review as code_review_cli

# Global flag to track if we want interactive mode
_interactive_mode = False
_task_arg = None
_output_file = None


@app.callback(invoke_without_command=True)
def main_callback(
    ctx: typer.Context,
    interactive: bool = typer.Option(False, "--interactive", "-i", help="Run in interactive mode"),
    output_file: Optional[Path] = typer.Option(None, "--output", "-o", help="Save output to file"),
    provider: Optional[str] = typer.Option(None, "--provider", help="Force LLM provider: openai|anthropic"),
):
    """SRE Multi-Agent System for DevOps troubleshooting.

    This callback also supports running tasks directly without specifying the 'run' subcommand,
    so both of these are valid:
      - python -m src.main --interactive
      - python -m src.main "Investigate pod restarts"
    """
    # If a subcommand was invoked, do nothing here (avoid conflicting root args)
    if ctx.invoked_subcommand:
        return

    # If no direct execution requested, show help-like guidance
    if not interactive:
        console.print("[yellow]Please provide a task or use --interactive mode[/yellow]")
        console.print("\nExamples:")
        console.print("  python -m src.main run --interactive")
        console.print('  python -m src.main run "How do I check pod logs?"')
        console.print("\nOther commands:")
        console.print("  python -m src.main validate")
        console.print("  python -m src.main info")
        raise typer.Exit(code=0)

    # Otherwise, execute as if 'run' was called (interactive mode only)
    _execute(None, interactive, output_file, provider)


@app.command(name="run", hidden=True)
def run_command(
    task: Optional[str] = typer.Argument(None, help="Task description for the SRE agents"),
    interactive: bool = typer.Option(False, "--interactive", "-i", help="Run in interactive mode"),
    output_file: Optional[Path] = typer.Option(None, "--output", "-o", help="Save output to file"),
    provider: Optional[str] = typer.Option(None, "--provider", help="Force LLM provider: openai|anthropic"),
):
    """
    Run the SRE multi-agent system with a task.

    Examples:
        python -m src.main --interactive
        python -m src.main "How do I check pod logs?"
    """
    if not task and not interactive:
        console.print("[yellow]Please provide a task or use --interactive mode[/yellow]")
        console.print("\nExamples:")
        console.print("  python -m src.main --interactive")
        console.print('  python -m src.main "How do I check pod logs?"')
        console.print("\nOther commands:")
        console.print("  python -m src.main validate")
        console.print("  python -m src.main info")
        raise typer.Exit(code=0)

    _execute(task, interactive, output_file, provider)


def _execute(task: Optional[str], interactive: bool, output_file: Optional[Path], provider: Optional[str]) -> None:
    """Common execution path for root callback and 'run' subcommand."""
    settings = get_settings()

    # Optional per-run provider override
    if provider in {"openai", "anthropic"}:
        try:
            settings.default_llm_provider = provider  # type: ignore[attr-defined]
        except Exception:
            pass

    # Validate credentials only when running tasks
    if not settings.validate_provider_credentials():
        console.print(
            "[red]Error:[/red] No LLM API key configured. "
            "Please set OPENAI_API_KEY or ANTHROPIC_API_KEY in .env file",
            style="bold red",
        )
        raise typer.Exit(code=1)

    # Determine effective provider/model from resolved config (may fall back)
    effective_llm_config = settings.get_llm_config()

    console.print(
        Panel(
            "[bold cyan]SRE Multi-Agent System[/bold cyan]\n"
            f"Provider: {effective_llm_config['provider']}\n"
            f"Model: {effective_llm_config['model']}",
            title="🤖 Initialization",
        )
    )

    if interactive:
        run_interactive_mode()
    elif task:
        run_single_task(task, output_file)
    else:
        console.print("[yellow]Please provide a task or use --interactive mode[/yellow]")
        raise typer.Exit(code=1)


def run_single_task(task: str, output_file: Optional[Path] = None) -> None:
    """
    Execute a single task.

    Args:
        task: Task description
        output_file: Optional file to save output
    """
    console.print(f"\n[bold]Task:[/bold] {task}\n")

    with console.status("[bold green]Analyzing task and coordinating agents...", spinner="dots"):
        try:
            result = run_sre_workflow(task)
        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] {str(e)}")
            logger.error(f"Workflow execution failed: {e}", exc_info=True)
            raise typer.Exit(code=1)

    # Display results
    final_response = result.get("final_response", "No response generated")

    if result.get("error"):
        console.print(
            Panel(
                f"[red]Error occurred:[/red]\n{result['error']}",
                title="❌ Execution Error",
                border_style="red",
            )
        )
    else:
        console.print("\n")
        console.print(Markdown(final_response))

    # Save to file if requested
    if output_file:
        output_file.write_text(final_response)
        console.print(f"\n[green]✓[/green] Output saved to {output_file}")


def run_interactive_mode() -> None:
    """Run in interactive mode with continuous conversation."""
    console.print(
        Panel(
            "[bold cyan]Interactive Mode[/bold cyan]\n"
            "Type your SRE tasks and the agents will help you troubleshoot.\n"
            "Type 'exit' or 'quit' to end the session.",
            title="🔧 Interactive SRE Assistant",
        )
    )

    conversation_history = []

    while True:
        try:
            task = console.input("\n[bold cyan]You:[/bold cyan] ")

            if task.lower() in ["exit", "quit", "q"]:
                console.print("\n[green]Goodbye! 👋[/green]")
                break

            if not task.strip():
                continue

            conversation_history.append({"role": "user", "content": task})

            with console.status(
                "[bold green]Agents are working on your task...", spinner="dots"
            ):
                result = run_sre_workflow(task)

            final_response = result.get("final_response", "No response generated")

            console.print("\n[bold green]SRE Agents:[/bold green]")
            console.print(Markdown(final_response))

            conversation_history.append({"role": "assistant", "content": final_response})

        except KeyboardInterrupt:
            console.print("\n\n[yellow]Interrupted. Type 'exit' to quit.[/yellow]")
            continue
        except Exception as e:
            console.print(f"\n[red]Error:[/red] {str(e)}")
            logger.error(f"Interactive mode error: {e}", exc_info=True)


@app.command()
def validate() -> None:
    """Validate configuration and credentials."""
    settings = get_settings()

    console.print(Panel("[bold]Configuration Validation[/bold]", title="🔍 Validation"))

    # Check LLM provider
    console.print(f"\n[cyan]LLM Provider:[/cyan] {settings.default_llm_provider}")

    if settings.validate_provider_credentials():
        console.print("[green]✓[/green] LLM credentials configured")
    else:
        console.print("[red]✗[/red] LLM credentials missing")

    # Check Kubernetes config
    if Path(settings.kubeconfig_path).expanduser().exists():
        console.print(f"[green]✓[/green] Kubeconfig found at {settings.kubeconfig_path}")
    else:
        console.print(f"[yellow]⚠[/yellow] Kubeconfig not found at {settings.kubeconfig_path}")

    # Check cloud credentials (filter out placeholder values)
    def is_real_value(value: str) -> bool:
        """Check if a value is a real credential, not a placeholder."""
        if not value:
            return False
        placeholders = ["your_", "/path/to/", "your-", "placeholder"]
        return not any(p in value.lower() for p in placeholders)
    
    if settings.aws_access_key_id and is_real_value(settings.aws_access_key_id):
        console.print("[green]✓[/green] AWS credentials configured")
    else:
        console.print("[yellow]⚠[/yellow] AWS credentials not configured")

    if settings.google_application_credentials and is_real_value(settings.google_application_credentials):
        gcp_path = Path(settings.google_application_credentials).expanduser()
        if gcp_path.exists():
            console.print("[green]✓[/green] GCP credentials configured")
        else:
            console.print("[yellow]⚠[/yellow] GCP credentials configured but file not found")
    else:
        console.print("[yellow]⚠[/yellow] GCP credentials not configured")

    if settings.azure_subscription_id and is_real_value(settings.azure_subscription_id):
        console.print("[green]✓[/green] Azure credentials configured")
    else:
        console.print("[yellow]⚠[/yellow] Azure credentials not configured")

    console.print("\n[bold]Validation complete[/bold]")


@app.command()
def info() -> None:
    """Display system information."""
    settings = get_settings()

    info_text = f"""
# SRE Multi-Agent System Information

**Version:** 0.1.0

**Configuration:**
- LLM Provider: {settings.default_llm_provider}
- Model: {settings.get_llm_config()['model']}
- Max Iterations: {settings.agent_max_iterations}
- Temperature: {settings.agent_temperature}

**Available Agents:**
- 🔷 Kubernetes Agent: Pod, deployment, and service troubleshooting
- 🐧 Linux Agent: System performance and process debugging
- ☁️  Cloud Agent: AWS, GCP, Azure infrastructure analysis
- 🏗️  IaC Agent: Terraform and CloudFormation validation

**Capabilities:**
- Multi-agent coordination
- Intelligent task routing
- Contextual problem solving
- Comprehensive diagnostics
    """

    console.print(Markdown(info_text))


# Register CLI subcommands
app.add_typer(k8s_cli.app, name="k8s", help="Kubernetes quick diagnostics")
app.add_typer(iac_cli.app, name="iac", help="IaC quick diagnostics")
app.add_typer(cloud_cli.app, name="cloud", help="Cloud provider quick diagnostics")
app.add_typer(linux_cli.app, name="linux", help="Linux system quick diagnostics")
app.add_typer(code_review_cli.app, name="review", help="Code review and quality analysis")


def main() -> None:
    """Main entry point."""
    try:
        app()
    except Exception as e:
        console.print(f"[bold red]Fatal error:[/bold red] {str(e)}")
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()

