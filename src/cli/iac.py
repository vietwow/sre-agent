"""Infrastructure as Code CLI shortcuts for quick diagnostics without LLM overhead."""

import typer
from rich.console import Console
from rich.panel import Panel

from ..tools.iac_tools import (
    analyze_terraform_dependencies,
    check_cloudformation_template,
    list_terraform_providers,
    terraform_fmt_check,
    terraform_plan,
    terraform_show_state,
    terraform_validate,
)
from ..utils.logger import setup_logger

app = typer.Typer(help="IaC diagnostics (direct tools, no LLM)")
console = Console()
logger = setup_logger("iac_cli")


@app.command("validate")
def validate(
    directory: str = typer.Argument(".", help="Terraform directory path"),
) -> None:
    """Validate Terraform configuration."""
    console.print(Panel(f"[bold]Validating: {directory}[/bold]", title="✅ Terraform Validate"))
    try:
        result = terraform_validate.invoke({"directory": directory})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to validate: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("plan")
def plan(
    directory: str = typer.Argument(".", help="Terraform directory path"),
    var_file: str = typer.Option(None, "-v", "--var-file", help="Variable file path"),
) -> None:
    """Run Terraform plan."""
    console.print(Panel(f"[bold]Planning: {directory}[/bold]", title="📋 Terraform Plan"))
    try:
        result = terraform_plan.invoke({"directory": directory, "var_file": var_file})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to plan: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("fmt")
def fmt(
    directory: str = typer.Argument(".", help="Terraform directory path"),
) -> None:
    """Check Terraform formatting."""
    console.print(Panel(f"[bold]Format check: {directory}[/bold]", title="🎨 Terraform Format"))
    try:
        result = terraform_fmt_check.invoke({"directory": directory})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to check format: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("state")
def state(
    directory: str = typer.Argument(".", help="Terraform directory path"),
    resource: str = typer.Option(None, "-r", "--resource", help="Specific resource to show"),
) -> None:
    """Show Terraform state."""
    console.print(Panel(f"[bold]State: {directory}[/bold]", title="📊 Terraform State"))
    try:
        result = terraform_show_state.invoke({"directory": directory, "resource": resource})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to show state: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("deps")
def deps(
    directory: str = typer.Argument(".", help="Terraform directory path"),
) -> None:
    """Analyze Terraform dependencies."""
    console.print(Panel(f"[bold]Dependencies: {directory}[/bold]", title="🔗 Dependencies"))
    try:
        result = analyze_terraform_dependencies.invoke({"directory": directory})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to analyze dependencies: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("providers")
def providers(
    directory: str = typer.Argument(".", help="Terraform directory path"),
) -> None:
    """List Terraform providers."""
    console.print(Panel(f"[bold]Providers: {directory}[/bold]", title="🔌 Providers"))
    try:
        result = list_terraform_providers.invoke({"directory": directory})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to list providers: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("cfn")
def cfn(
    template: str = typer.Argument(..., help="CloudFormation template path"),
) -> None:
    """Validate CloudFormation template."""
    console.print(Panel(f"[bold]Template: {template}[/bold]", title="☁️ CloudFormation"))
    try:
        result = check_cloudformation_template.invoke({"template_path": template})
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to validate CloudFormation: {e}", exc_info=True)
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()

