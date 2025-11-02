"""Infrastructure as Code (Terraform, CloudFormation, Pulumi) tools."""

import json
import os
import subprocess
from pathlib import Path
import shutil

from langchain.tools import tool

from ..utils.logger import setup_logger

logger = setup_logger("iac_tools")


def _run_command(cmd: list[str], cwd: str | None = None) -> tuple[str, int]:
    """
    Run a command and return output and exit code.

    Args:
        cmd: Command and arguments
        cwd: Working directory

    Returns:
        Tuple of (output, exit_code)
    """
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300,  # 5 minutes timeout
            cwd=cwd,
            check=False,
        )
        output = result.stdout + result.stderr
        return output, result.returncode
    except subprocess.TimeoutExpired:
        return "Command timed out after 5 minutes", 1
    except Exception as e:
        return f"Error: {str(e)}", 1


@tool
def terraform_validate(directory: str) -> str:
    """
    Validate Terraform configuration files.

    Args:
        directory: Directory containing Terraform files

    Returns:
        Validation results
    """
    if not Path(directory).exists():
        return f"Directory not found: {directory}"

    # Check terraform binary exists
    if shutil.which("terraform") is None:
        return "terraform not found on PATH. Install Terraform >= 1.11.0"

    # Enforce version 1.11.0+
    version_out, _ = _run_command(["terraform", "version"], cwd=directory)
    if "Terraform v" not in version_out:
        return f"Unable to determine Terraform version. Output:\n{version_out}"
    try:
        ver_line = version_out.splitlines()[0].strip()
        ver_str = ver_line.split(" ")[1].lstrip("v")
        major, minor, patch = [int(x) for x in ver_str.split(".")[:3]]
        if (major, minor, patch) < (1, 11, 0):
            return f"Terraform >= 1.11.0 required. Detected v{ver_str}"
    except Exception:
        # If parsing fails, surface the raw version output
        return f"Unable to parse Terraform version. Output:\n{version_out}"

    # First, initialize (no backend, no prompts)
    init_output, init_code = _run_command(["terraform", "init", "-backend=false", "-input=false"], cwd=directory)

    if init_code != 0:
        return f"Terraform init failed:\n{init_output}"

    # Run validation
    output, code = _run_command(["terraform", "validate", "-json"], cwd=directory)

    if code == 0:
        try:
            result = json.loads(output)
            if result.get("valid"):
                return "✅ Terraform configuration is valid."
            else:
                diagnostics = result.get("diagnostics", [])
                errors = "\n".join(
                    [f"- {d.get('summary', '')}: {d.get('detail', '')}" for d in diagnostics]
                )
                return f"❌ Terraform validation failed:\n{errors}"
        except json.JSONDecodeError:
            return output
    else:
        return f"Terraform validate error:\n{output}"


@tool
def terraform_plan(directory: str, var_file: str | None = None) -> str:
    """
    Run Terraform plan to see proposed changes.

    Args:
        directory: Directory containing Terraform files
        var_file: Optional variables file

    Returns:
        Plan output
    """
    if not Path(directory).exists():
        return f"Directory not found: {directory}"

    # Check terraform binary exists
    if shutil.which("terraform") is None:
        return "terraform not found on PATH. Install Terraform >= 1.11.0"

    # Initialize (non-interactive)
    _run_command(["terraform", "init", "-input=false"], cwd=directory)

    # Run plan
    # Non-interactive, read-only plan with detailed exit codes
    cmd = [
        "terraform",
        "plan",
        "-no-color",
        "-input=false",
        "-lock=false",
        "-detailed-exitcode",
    ]
    if var_file:
        cmd.extend(["-var-file", var_file])

    output, code = _run_command(cmd, cwd=directory)

    # Terraform detailed-exitcode: 0=no changes, 2=changes present, 1=error
    if code == 1:
        # Per user preference, plan errors must fail tests and be visible
        return f"❌ Terraform plan failed:\n{output}"

    # Truncate if too long
    if len(output) > 5000:
        output = output[:5000] + "\n\n... (output truncated)"

    return output


@tool
def terraform_fmt_check(directory: str) -> str:
    """
    Check Terraform file formatting.

    Args:
        directory: Directory containing Terraform files

    Returns:
        Formatting check results
    """
    if not Path(directory).exists():
        return f"Directory not found: {directory}"

    output, code = _run_command(["terraform", "fmt", "-check", "-recursive"], cwd=directory)

    if code == 0:
        return "✅ All Terraform files are properly formatted."
    else:
        return f"❌ Formatting issues found:\n{output}\n\nRun 'terraform fmt -recursive' to fix."


@tool
def terraform_show_state(directory: str, resource: str | None = None) -> str:
    """
    Show Terraform state information.

    Args:
        directory: Directory containing Terraform files
        resource: Optional specific resource to show

    Returns:
        State information
    """
    if not Path(directory).exists():
        return f"Directory not found: {directory}"

    if resource:
        cmd = ["terraform", "state", "show", resource]
    else:
        cmd = ["terraform", "state", "list"]

    output, code = _run_command(cmd, cwd=directory)

    if code != 0:
        return f"Error reading state:\n{output}"

    return output


@tool
def analyze_terraform_dependencies(directory: str) -> str:
    """
    Analyze Terraform resource dependencies using graph.

    Args:
        directory: Directory containing Terraform files

    Returns:
        Dependency information
    """
    if not Path(directory).exists():
        return f"Directory not found: {directory}"

    # Initialize
    _run_command(["terraform", "init", "-backend=false"], cwd=directory)

    # Generate graph
    output, code = _run_command(["terraform", "graph"], cwd=directory)

    if code != 0:
        return f"Error generating graph:\n{output}"

    # Parse and simplify the graph output
    lines = output.split("\n")
    dependencies = [line for line in lines if "->" in line and not line.strip().startswith("//")]

    if not dependencies:
        return "No resource dependencies found."

    return "Resource Dependencies:\n" + "\n".join(dependencies[:50])  # Limit output


@tool
def check_cloudformation_template(template_path: str) -> str:
    """
    Validate an AWS CloudFormation template.

    Args:
        template_path: Path to CloudFormation template file

    Returns:
        Validation results
    """
    if not Path(template_path).exists():
        return f"Template file not found: {template_path}"

    try:
        import boto3

        cfn = boto3.client("cloudformation")

        with open(template_path, "r") as f:
            template_body = f.read()

        response = cfn.validate_template(TemplateBody=template_body)

        return f"✅ CloudFormation template is valid.\n\nParameters: {len(response.get('Parameters', []))}\nResources described: {response.get('Description', 'None')}"

    except ImportError:
        return "boto3 not installed. Install with: pip install boto3"
    except Exception as e:
        return f"❌ Template validation failed: {str(e)}"


@tool
def list_terraform_providers(directory: str) -> str:
    """
    List Terraform providers used in the configuration.

    Args:
        directory: Directory containing Terraform files

    Returns:
        List of providers
    """
    if not Path(directory).exists():
        return f"Directory not found: {directory}"

    output, code = _run_command(["terraform", "providers"], cwd=directory)

    if code != 0:
        return f"Error listing providers:\n{output}"

    return output


# Export all tools
iac_tools = [
    terraform_validate,
    terraform_plan,
    terraform_fmt_check,
    terraform_show_state,
    analyze_terraform_dependencies,
    check_cloudformation_template,
    list_terraform_providers,
]

