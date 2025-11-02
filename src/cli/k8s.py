"""Kubernetes CLI shortcuts for quick diagnostics without LLM overhead."""

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from ..tools.k8s_tools import (
    describe_deployment,
    get_pod_events,
    get_pod_logs,
    get_pod_status,
    get_service_info,
    list_nodes,
)
from ..utils.logger import setup_logger

app = typer.Typer(help="Kubernetes diagnostics (direct API, no LLM)")
console = Console()
logger = setup_logger("k8s_cli")


@app.command("nodes")
def nodes() -> None:
    """List all nodes in the cluster."""
    console.print(Panel("[bold]Kubernetes Nodes[/bold]", title="🧩 Nodes"))
    try:
        result = list_nodes.invoke({})
        console.print(result or "No nodes found.")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to list nodes: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("pods")
def pods(
    namespace: str = typer.Option("default", "-n", "--namespace", help="Kubernetes namespace"),
    pod_name: str = typer.Option(None, "-p", "--pod", help="Specific pod name (optional)"),
) -> None:
    """List pods in a namespace."""
    console.print(
        Panel(
            f"[bold]Pods in namespace: {namespace}[/bold]",
            title="🚀 Pods",
        )
    )
    try:
        result = get_pod_status.invoke({"namespace": namespace, "pod_name": pod_name})
        console.print(result or "No pods found.")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to get pod status: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("logs")
def logs(
    namespace: str = typer.Option("default", "-n", "--namespace", help="Kubernetes namespace"),
    pod_name: str = typer.Argument(..., help="Pod name"),
    container: str = typer.Option(None, "-c", "--container", help="Container name (optional)"),
    tail: int = typer.Option(100, "-t", "--tail", help="Number of lines to show"),
) -> None:
    """Get logs from a pod."""
    console.print(
        Panel(
            f"[bold]Logs for {pod_name}[/bold] in namespace {namespace}",
            title="📜 Logs",
        )
    )
    try:
        result = get_pod_logs.invoke({
            "namespace": namespace,
            "pod_name": pod_name,
            "container": container,
            "tail_lines": tail,
        })
        console.print(result or "No logs found.")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to get logs: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("events")
def events(
    namespace: str = typer.Option("default", "-n", "--namespace", help="Kubernetes namespace"),
    pod_name: str = typer.Option(None, "-p", "--pod", help="Filter by pod name (optional)"),
) -> None:
    """Get events for pods in a namespace."""
    console.print(
        Panel(
            f"[bold]Events in namespace: {namespace}[/bold]",
            title="📋 Events",
        )
    )
    try:
        result = get_pod_events.invoke({"namespace": namespace, "pod_name": pod_name})
        console.print(result or "No events found.")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to get events: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("deployment")
def deployment(
    namespace: str = typer.Option("default", "-n", "--namespace", help="Kubernetes namespace"),
    deployment_name: str = typer.Argument(..., help="Deployment name"),
) -> None:
    """Describe a deployment."""
    console.print(
        Panel(
            f"[bold]Deployment: {deployment_name}[/bold] in namespace {namespace}",
            title="🚢 Deployment",
        )
    )
    try:
        result = describe_deployment.invoke({
            "namespace": namespace,
            "deployment_name": deployment_name,
        })
        console.print(result or "Deployment not found.")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to describe deployment: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("service")
def service(
    namespace: str = typer.Option("default", "-n", "--namespace", help="Kubernetes namespace"),
    service_name: str = typer.Argument(..., help="Service name"),
) -> None:
    """Get service information."""
    console.print(
        Panel(
            f"[bold]Service: {service_name}[/bold] in namespace {namespace}",
            title="🌐 Service",
        )
    )
    try:
        result = get_service_info.invoke({
            "namespace": namespace,
            "service_name": service_name,
        })
        console.print(result or "Service not found.")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        logger.error(f"Failed to get service info: {e}", exc_info=True)
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()

