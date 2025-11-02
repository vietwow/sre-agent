"""Example usage of the SRE multi-agent system."""

from src.workflows.supervisor import run_sre_workflow


def example_kubernetes_troubleshooting():
    """Example: Troubleshoot a Kubernetes pod issue."""
    task = """
    Our Kubernetes pod 'web-api-7d8b49c8-xyz' in the 'production' namespace 
    is crashing repeatedly. The pod has restarted 15 times in the last hour.
    Please investigate and identify the root cause.
    """

    result = run_sre_workflow(task)
    print(result["final_response"])


def example_linux_performance():
    """Example: Investigate Linux system performance."""
    task = """
    Server 'app-server-01' is experiencing high CPU usage (>90%) and 
    slow response times. Users are reporting timeouts. Please diagnose 
    the issue and recommend solutions.
    """

    result = run_sre_workflow(task)
    print(result["final_response"])


def example_cloud_infrastructure():
    """Example: Debug cloud infrastructure issue."""
    task = """
    Our AWS EC2 instance i-1234567890abcdef0 in us-east-1 is showing 
    as 'running' but is not responding to HTTP requests. The load balancer 
    health check is failing. Please investigate.
    """

    result = run_sre_workflow(task)
    print(result["final_response"])


def example_terraform_validation():
    """Example: Validate Terraform configuration."""
    task = """
    I need to validate the Terraform configuration in ./terraform/environments/prod/
    and ensure there are no syntax errors or issues. Please run validation 
    and report any problems.
    """

    result = run_sre_workflow(task)
    print(result["final_response"])


def example_complex_multi_agent():
    """Example: Complex issue requiring multiple agents."""
    task = """
    We have a microservice deployment issue:
    - Kubernetes pods are running but showing high memory usage
    - The underlying EC2 nodes are at 85% memory capacity
    - Terraform state shows a mismatch with actual infrastructure
    - Application logs show connection timeouts to the database
    
    Please conduct a comprehensive investigation and provide recommendations.
    """

    result = run_sre_workflow(task)
    print(result["final_response"])


if __name__ == "__main__":
    print("=" * 80)
    print("SRE Multi-Agent System - Example Usage")
    print("=" * 80)

    # Run one of the examples
    # Uncomment the example you want to run

    # example_kubernetes_troubleshooting()
    # example_linux_performance()
    # example_cloud_infrastructure()
    # example_terraform_validation()
    # example_complex_multi_agent()

    print("\nNote: Make sure you have configured your .env file with API keys")
    print("and necessary cloud/k8s credentials before running these examples.")

