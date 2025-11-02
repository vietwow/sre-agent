"""Code review and static analysis tools."""

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from langchain.tools import tool

from ..utils.logger import setup_logger

logger = setup_logger("code_review_tools")


def _get_venv_bin(command: str) -> str:
    """
    Get the path to a command in the virtual environment.
    
    Args:
        command: Command name
        
    Returns:
        Full path to command in venv, or original command if not in venv
    """
    # Check if we're in a virtual environment
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        venv_bin = Path(sys.prefix) / "bin" / command
        if venv_bin.exists():
            return str(venv_bin)
    return command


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
            cwd=cwd,
            timeout=300,  # 5 min timeout for large codebases
            check=False,
        )
        output = result.stdout if result.stdout else result.stderr
        return output, result.returncode
    except subprocess.TimeoutExpired:
        return "Command timed out after 5 minutes", 1
    except Exception as e:
        logger.error(f"Command execution failed: {e}", exc_info=True)
        return f"Error: {str(e)}", 1


@tool
def run_ruff_check(path: str, fix: bool = False) -> str:
    """
    Run Ruff linter to check Python code quality.
    
    Args:
        path: Path to Python file or directory
        fix: Whether to automatically fix issues
        
    Returns:
        Linting results
    """
    if not os.path.exists(path):
        return f"Error: Path '{path}' does not exist"
    
    cmd = [_get_venv_bin("ruff"), "check", path]
    if fix:
        cmd.append("--fix")
    
    output, exit_code = _run_command(cmd)
    
    if exit_code == 0:
        return f"✅ Ruff check passed for {path}\n{output or 'No issues found.'}"
    else:
        return f"⚠️  Ruff found issues in {path}:\n{output}"


@tool
def run_mypy_check(path: str) -> str:
    """
    Run MyPy type checker for Python code.
    
    Args:
        path: Path to Python file or directory
        
    Returns:
        Type checking results
    """
    if not os.path.exists(path):
        return f"Error: Path '{path}' does not exist"
    
    cmd = [_get_venv_bin("mypy"), path, "--no-error-summary"]
    output, exit_code = _run_command(cmd)
    
    if exit_code == 0:
        return f"✅ MyPy type check passed for {path}\n{output or 'No type errors found.'}"
    else:
        return f"⚠️  MyPy found type issues in {path}:\n{output}"


@tool
def run_security_scan(path: str) -> str:
    """
    Run security vulnerability scan using bandit.
    
    Args:
        path: Path to Python file or directory
        
    Returns:
        Security scan results
    """
    if not os.path.exists(path):
        return f"Error: Path '{path}' does not exist"
    
    bandit_cmd = _get_venv_bin("bandit")
    
    # Check if bandit exists
    if not os.path.exists(bandit_cmd) and bandit_cmd == "bandit":
        return "⚠️  Bandit not installed. Install with: pip install bandit"
    
    cmd = [bandit_cmd, "-r", path, "-f", "json"]
    output, exit_code = _run_command(cmd)
    
    try:
        if output.strip():
            results = json.loads(output)
            metrics = results.get("metrics", {})
            issues = results.get("results", [])
            
            summary = f"Security scan of {path}:\n"
            summary += f"- Files scanned: {metrics.get('_totals', {}).get('loc', 0)} lines\n"
            summary += f"- Issues found: {len(issues)}\n\n"
            
            if issues:
                summary += "Issues:\n"
                for issue in issues[:10]:  # Limit to 10 issues
                    severity = issue.get("issue_severity", "UNKNOWN")
                    confidence = issue.get("issue_confidence", "UNKNOWN")
                    text = issue.get("issue_text", "")
                    line = issue.get("line_number", "?")
                    summary += f"  [{severity}] Line {line}: {text}\n"
                
                if len(issues) > 10:
                    summary += f"\n... and {len(issues) - 10} more issues\n"
            else:
                summary += "✅ No security issues found!"
            
            return summary
        else:
            return "✅ Security scan completed. No issues found."
    except json.JSONDecodeError:
        return f"Security scan output:\n{output}"


@tool
def check_code_complexity(path: str) -> str:
    """
    Analyze code complexity using radon.
    
    Args:
        path: Path to Python file or directory
        
    Returns:
        Complexity analysis results
    """
    if not os.path.exists(path):
        return f"Error: Path '{path}' does not exist"
    
    radon_cmd = _get_venv_bin("radon")
    
    # Check if radon exists
    if not os.path.exists(radon_cmd) and radon_cmd == "radon":
        return "⚠️  Radon not installed. Install with: pip install radon"
    
    # Get cyclomatic complexity
    cmd = [radon_cmd, "cc", path, "-a", "-s"]
    output, _ = _run_command(cmd)
    
    return f"Code complexity analysis for {path}:\n{output or 'No complexity issues.'}"


@tool
def check_code_coverage(path: str, test_path: str = "tests/") -> str:
    """
    Check test coverage for Python code.
    
    Args:
        path: Path to source code directory
        test_path: Path to tests directory
        
    Returns:
        Coverage report
    """
    if not os.path.exists(path):
        return f"Error: Source path '{path}' does not exist"
    
    if not os.path.exists(test_path):
        return f"⚠️  Test path '{test_path}' does not exist. Cannot check coverage."
    
    cmd = [_get_venv_bin("pytest"), test_path, f"--cov={path}", "--cov-report=term"]
    output, exit_code = _run_command(cmd)
    
    return f"Test coverage report:\n{output}"


@tool
def analyze_file_structure(path: str) -> str:
    """
    Analyze project file structure and organization.
    
    Args:
        path: Path to project directory
        
    Returns:
        File structure analysis
    """
    if not os.path.exists(path):
        return f"Error: Path '{path}' does not exist"
    
    if not os.path.isdir(path):
        return f"Error: '{path}' is not a directory"
    
    try:
        # Use tree command if available, otherwise use find
        tree_check, _ = _run_command(["which", "tree"])
        
        if "tree" in tree_check:
            output, _ = _run_command(["tree", "-L", "3", "-I", "__pycache__|*.pyc|.git|venv|node_modules", path])
        else:
            # Fallback to find
            output, _ = _run_command(
                ["find", path, "-type", "f", "-not", "-path", "*/.*", "-not", "-path", "*/__pycache__/*"]
            )
            output = f"File listing (install 'tree' for better visualization):\n{output}"
        
        return f"Project structure for {path}:\n{output[:2000]}"  # Limit output
    except Exception as e:
        logger.error(f"Failed to analyze structure: {e}", exc_info=True)
        return f"Error analyzing file structure: {str(e)}"


@tool
def check_dependencies(path: str) -> str:
    """
    Check for dependency issues and security vulnerabilities.
    
    Args:
        path: Path to project directory
        
    Returns:
        Dependency analysis results
    """
    if not os.path.exists(path):
        return f"Error: Path '{path}' does not exist"
    
    results = []
    
    # Check for Python requirements files
    req_files = ["requirements.txt", "requirements-dev.txt", "pyproject.toml"]
    found_files = []
    
    for req_file in req_files:
        req_path = os.path.join(path, req_file)
        if os.path.exists(req_path):
            found_files.append(req_file)
    
    if not found_files:
        return f"⚠️  No dependency files found in {path}"
    
    results.append(f"Found dependency files: {', '.join(found_files)}\n")
    
    # Check for outdated packages using pip-audit if available
    pip_audit_cmd = _get_venv_bin("pip-audit")
    
    if os.path.exists(pip_audit_cmd) or pip_audit_cmd != "pip-audit":
        for req_file in found_files:
            if req_file.endswith(".txt"):
                req_path = os.path.join(path, req_file)
                cmd = [pip_audit_cmd, "-r", req_path]
                output, exit_code = _run_command(cmd)
                results.append(f"\nSecurity audit for {req_file}:")
                if exit_code == 0:
                    results.append("✅ No known vulnerabilities")
                else:
                    results.append(output[:1000])
    else:
        results.append("\n⚠️  pip-audit not installed. Install with: pip install pip-audit")
    
    return "\n".join(results)


@tool
def read_file_content(file_path: str, max_lines: int = 500) -> str:
    """
    Read file content for review (with size limit).
    
    Args:
        file_path: Path to file to read
        max_lines: Maximum number of lines to read
        
    Returns:
        File contents
    """
    if not os.path.exists(file_path):
        return f"Error: File '{file_path}' does not exist"
    
    if not os.path.isfile(file_path):
        return f"Error: '{file_path}' is not a file"
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()[:max_lines]
            content = ''.join(lines)
            
        result = f"File: {file_path}\n"
        result += f"Lines: {len(lines)}{' (truncated)' if len(lines) == max_lines else ''}\n"
        result += f"{'='*60}\n{content}"
        
        if len(lines) == max_lines:
            result += f"\n{'='*60}\n⚠️  File truncated to {max_lines} lines"
        
        return result
    except UnicodeDecodeError:
        return f"Error: '{file_path}' is not a text file or has encoding issues"
    except Exception as e:
        logger.error(f"Failed to read file: {e}", exc_info=True)
        return f"Error reading file: {str(e)}"


# Export all tools as a list
code_review_tools = [
    run_ruff_check,
    run_mypy_check,
    run_security_scan,
    check_code_complexity,
    check_code_coverage,
    analyze_file_structure,
    check_dependencies,
    read_file_content,
]

