"""
Comprehensive demo showing the full capabilities of the SRE Multi-Agent System.

This demo showcases:
1. Multi-agent collaboration
2. Intelligent routing
3. Context preservation
4. Comprehensive troubleshooting
"""

import json
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

from src.workflows.supervisor import run_sre_workflow

console = Console()


def demo_header(title: str) -> None:
    """Print a demo section header."""
    console.print(f"\n{'='*80}")
    console.print(f"  {title}")
    console.print(f"{'='*80}\n")


def run_demo_task(task: str, description: str) -> None:
    """
    Run a demo task and display results.
    
    Args:
        task: The task to run
        description: Description of what this demonstrates
    """
    console.print(Panel(
        f"[cyan]Task:[/cyan] {task}\n\n"
        f"[yellow]Demonstrates:[/yellow] {description}",
        title="🔧 Demo Task",
        border_style="cyan"
    ))
    
    console.print("\n[bold green]Executing...[/bold green]\n")
    
    try:
        # Run the workflow
        result = run_sre_workflow(task)
        
        # Display results
        if result.get("error"):
            console.print(f"[bold red]Error:[/bold red] {result['error']}")
        else:
            console.print(Markdown(result["final_response"]))
            
            # Show which agents were involved
            agents_used = set()
            for res in result.get("intermediate_results", []):
                agents_used.add(res.get("agent", "unknown"))
            
            console.print(f"\n[dim]Agents involved: {', '.join(agents_used)}[/dim]")
            console.print(f"[dim]Iterations: {result.get('iteration', 0)}[/dim]")
            
    except Exception as e:
        console.print(f"[bold red]Error executing demo:[/bold red] {str(e)}")
    
    console.print("\n" + "-"*80 + "\n")


def demo_1_kubernetes_simple():
    """Demo 1: Simple Kubernetes troubleshooting."""
    demo_header("Demo 1: Kubernetes Pod Troubleshooting")
    
    task = """
    How do I troubleshoot a Kubernetes pod that is in CrashLoopBackOff state?
    What are the common causes and how do I diagnose them?
    """
    
    run_demo_task(
        task,
        "Simple K8s task - routes to Kubernetes agent only"
    )


def demo_2_linux_diagnostics():
    """Demo 2: Linux system diagnostics."""
    demo_header("Demo 2: Linux Performance Analysis")
    
    task = """
    A Linux server is experiencing high CPU usage and slow response times.
    What steps should I take to diagnose the issue?
    Provide specific commands I should run.
    """
    
    run_demo_task(
        task,
        "Linux diagnostics - uses Linux agent tools"
    )


def demo_3_cloud_infrastructure():
    """Demo 3: Cloud infrastructure issue."""
    demo_header("Demo 3: Cloud Infrastructure Troubleshooting")
    
    task = """
    I need to investigate why my AWS EC2 instances are not responding.
    The load balancer health checks are failing.
    What should I check?
    """
    
    run_demo_task(
        task,
        "Cloud troubleshooting - routes to Cloud agent"
    )


def demo_4_iac_validation():
    """Demo 4: Infrastructure as Code validation."""
    demo_header("Demo 4: Terraform Configuration Validation")
    
    task = """
    I'm working on a Terraform project and want to ensure:
    1. The configuration is valid
    2. The formatting is correct
    3. There are no obvious issues
    
    What's the best way to validate Terraform code before applying?
    """
    
    run_demo_task(
        task,
        "IaC validation - uses IaC agent and Terraform tools"
    )


def demo_5_multi_agent_complex():
    """Demo 5: Complex multi-agent scenario."""
    demo_header("Demo 5: Complex Multi-Agent Troubleshooting")
    
    task = """
    We have a production incident:
    
    Symptoms:
    - Kubernetes pods are restarting frequently
    - High memory usage on cluster nodes (AWS EC2)
    - Application logs show database connection timeouts
    - The infrastructure was recently updated via Terraform
    
    Please help me:
    1. Identify the root cause
    2. Understand the relationship between these symptoms
    3. Recommend a solution
    """
    
    run_demo_task(
        task,
        "Complex scenario requiring multiple agents (K8s, Cloud, IaC)"
    )


def demo_6_best_practices():
    """Demo 6: Best practices consultation."""
    demo_header("Demo 6: SRE Best Practices")
    
    task = """
    What are the best practices for monitoring and alerting in a
    Kubernetes environment running on AWS?
    
    Consider:
    - Pod and node metrics
    - Application performance
    - Cost optimization
    - Incident response
    """
    
    run_demo_task(
        task,
        "Best practices - may consult multiple agents for comprehensive advice"
    )


def save_demo_results(results: dict, filename: str = "demo_results.json"):
    """Save demo results to a file."""
    output_path = Path("workspace") / filename
    output_path.parent.mkdir(exist_ok=True)
    
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)
    
    console.print(f"[green]Results saved to {output_path}[/green]")


def main():
    """Run all demos."""
    console.print(Panel.fit(
        "[bold cyan]SRE Multi-Agent System[/bold cyan]\n"
        "[white]Comprehensive Demonstration[/white]\n\n"
        "This demo showcases the full capabilities of the system,\n"
        "including multi-agent collaboration, intelligent routing,\n"
        "and comprehensive troubleshooting.",
        title="🤖 Demo Suite",
        border_style="cyan"
    ))
    
    # List of demos
    demos = [
        ("1", "Kubernetes Pod Troubleshooting", demo_1_kubernetes_simple),
        ("2", "Linux Performance Analysis", demo_2_linux_diagnostics),
        ("3", "Cloud Infrastructure", demo_3_cloud_infrastructure),
        ("4", "Terraform Validation", demo_4_iac_validation),
        ("5", "Complex Multi-Agent Scenario", demo_5_multi_agent_complex),
        ("6", "SRE Best Practices", demo_6_best_practices),
    ]
    
    console.print("\n[bold]Available Demos:[/bold]\n")
    for num, title, _ in demos:
        console.print(f"  {num}. {title}")
    console.print("  A. Run all demos")
    console.print("  Q. Quit")
    
    choice = console.input("\n[cyan]Select demo to run:[/cyan] ").strip().upper()
    
    if choice == "Q":
        console.print("[yellow]Exiting demo...[/yellow]")
        return
    elif choice == "A":
        # Run all demos
        for _, _, demo_func in demos:
            demo_func()
    else:
        # Run selected demo
        try:
            demo_idx = int(choice) - 1
            if 0 <= demo_idx < len(demos):
                _, _, demo_func = demos[demo_idx]
                demo_func()
            else:
                console.print("[red]Invalid selection[/red]")
        except ValueError:
            console.print("[red]Invalid selection[/red]")
    
    console.print("\n[bold green]Demo complete![/bold green] 🎉\n")
    console.print("To run your own tasks:")
    console.print("  python -m src.main --interactive")
    console.print("\nOr programmatically:")
    console.print("  from src.workflows.supervisor import run_sre_workflow")
    console.print("  result = run_sre_workflow('your task here')")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Demo interrupted by user[/yellow]")
    except Exception as e:
        console.print(f"\n[bold red]Demo error:[/bold red] {str(e)}")
        import traceback
        traceback.print_exc()

