"""Cloud provider CLI shortcuts for quick diagnostics without LLM overhead."""

import typer
from rich.console import Console
from rich.panel import Panel

from ..tools.cloud_tools import (
    check_aws_service_health,
    get_aws_cloudwatch_metrics,
    list_aws_ec2_instances,
    list_azure_vms,
    list_gcp_compute_instances,
)
from ..utils.logger import setup_logger

app = typer.Typer(help="Cloud provider diagnostics (direct API, no LLM)")
console = Console()
logger = setup_logger("cloud_cli")


@app.command("aws-ec2")
def aws_ec2(
    region: str = typer.Option(None, "-r", "--region", help="AWS region (optional)"),
) -> None:
    """List AWS EC2 instances."""
    title = f"☁️ AWS EC2 Instances{f' ({region})' if region else ''}"
    console.print(Panel("[bold]EC2 Instances[/bold]", title=title))
    try:
        result = list_aws_ec2_instances.invoke({"region": region})
        console.print(result or "No instances found.")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to list EC2 instances: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("aws-metrics")
def aws_metrics(
    namespace: str = typer.Argument(..., help="CloudWatch namespace (e.g., AWS/EC2)"),
    metric_name: str = typer.Argument(..., help="Metric name (e.g., CPUUtilization)"),
    dimensions: str = typer.Option(None, "-d", "--dimensions", help="Dimensions as JSON"),
    hours: int = typer.Option(1, "-h", "--hours", help="Hours of data to retrieve"),
    region: str = typer.Option(None, "-r", "--region", help="AWS region"),
) -> None:
    """Get AWS CloudWatch metrics."""
    console.print(Panel(f"[bold]{metric_name}[/bold]", title="📊 CloudWatch Metrics"))
    try:
        result = get_aws_cloudwatch_metrics.invoke({
            "namespace": namespace,
            "metric_name": metric_name,
            "dimensions": dimensions,
            "hours": hours,
            "region": region,
        })
        console.print(result or "No metrics found.")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to get CloudWatch metrics: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("aws-health")
def aws_health(
    service: str = typer.Option(None, "-s", "--service", help="Specific AWS service"),
) -> None:
    """Check AWS service health."""
    console.print(Panel("[bold]AWS Service Health[/bold]", title="🏥 Service Health"))
    try:
        result = check_aws_service_health.invoke({"service_name": service})
        console.print(result or "No health information available.")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to check AWS health: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("gcp-instances")
def gcp_instances(
    project: str = typer.Argument(..., help="GCP project ID"),
    zone: str = typer.Option(None, "-z", "--zone", help="GCP zone (optional)"),
) -> None:
    """List GCP Compute Engine instances."""
    console.print(Panel(f"[bold]Project: {project}[/bold]", title="☁️ GCP Instances"))
    try:
        result = list_gcp_compute_instances.invoke({"project_id": project, "zone": zone})
        console.print(result or "No instances found.")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to list GCP instances: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("azure-vms")
def azure_vms(
    resource_group: str = typer.Argument(..., help="Azure resource group"),
) -> None:
    """List Azure virtual machines."""
    console.print(Panel(f"[bold]Resource Group: {resource_group}[/bold]", title="☁️ Azure VMs"))
    try:
        result = list_azure_vms.invoke({"resource_group": resource_group})
        console.print(result or "No VMs found.")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to list Azure VMs: {e}", exc_info=True)
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()

