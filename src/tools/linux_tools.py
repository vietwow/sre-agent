"""Linux system diagnostic tools."""

import platform
import re
import subprocess
from typing import Any

from langchain.tools import tool

from ..utils.logger import setup_logger

logger = setup_logger("linux_tools")


def _get_os_type() -> str:
    """
    Get the current operating system type.
    
    Returns:
        OS type: 'Linux', 'Darwin' (macOS), 'Windows', etc.
    """
    return platform.system()


def _is_linux() -> bool:
    """Check if running on Linux."""
    return _get_os_type() == "Linux"


def _check_os_compatibility(tool_name: str) -> str | None:
    """
    Check if the tool is compatible with the current OS.
    
    Args:
        tool_name: Name of the tool being used
        
    Returns:
        Error message if incompatible, None if compatible
    """
    os_type = _get_os_type()
    if not _is_linux():
        return (
            f"⚠️  This tool is designed for Linux systems.\n"
            f"Current OS: {os_type}\n"
            f"Some commands may not work as expected or may require different syntax.\n"
            f"For production use, run this on a Linux system or use the multi-agent workflow "
            f"which can adapt to different environments."
        )


def _sanitize_input(value: str) -> str:
    """
    Sanitize input to prevent command injection.
    
    Args:
        value: Input string to sanitize
        
    Returns:
        Sanitized string
    """
    # Remove potentially dangerous characters
    # Allow alphanumeric, dash, underscore, dot, forward slash, colon
    sanitized = re.sub(r'[^a-zA-Z0-9\-_./:]', '', value)
    return sanitized


def _run_command(cmd: list[str]) -> str:
    """
    Run a shell command and return its output.

    Args:
        cmd: Command and arguments as a list

    Returns:
        Command output as a string
    """
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=30, check=False
        )
        if result.returncode != 0:
            return f"Error (exit code {result.returncode}): {result.stderr}"
        return result.stdout
    except subprocess.TimeoutExpired:
        return "Command timed out after 30 seconds"
    except Exception as e:
        return f"Error executing command: {str(e)}"


@tool
def check_cpu_usage() -> str:
    """
    Check CPU usage on the system.
    
    Works on Linux, macOS, and other Unix-like systems with different command syntax.

    Returns:
        CPU usage information
    """
    os_type = _get_os_type()
    
    try:
        if os_type == "Linux":
            # Linux: use top with batch mode
            output = _run_command(["top", "-bn1", "-p", "1"])
            lines = output.split("\n")
            cpu_info = [line for line in lines if "Cpu" in line or "CPU" in line]
            if cpu_info:
                return cpu_info[0]
        elif os_type == "Darwin":
            # macOS: use top with different syntax
            output = _run_command(["top", "-l", "1", "-n", "0"])
            lines = output.split("\n")
            # Get CPU usage line from macOS top
            cpu_info = [line for line in lines if "CPU usage" in line]
            if cpu_info:
                return cpu_info[0]
        else:
            return f"⚠️  CPU check not implemented for {os_type}. Use the multi-agent workflow for assistance."
        
        return output[:500]  # Return first 500 chars if format is different
    except Exception as e:
        logger.error(f"Failed to check CPU: {e}", exc_info=True)
        return f"Error checking CPU usage on {os_type}: {str(e)}"


@tool
def check_memory_usage() -> str:
    """
    Check memory usage on the system.
    
    Works on Linux and macOS with appropriate commands.

    Returns:
        Memory usage information
    """
    os_type = _get_os_type()
    
    try:
        if os_type == "Linux":
            # Linux: use free command
            output = _run_command(["free", "-h"])
        elif os_type == "Darwin":
            # macOS: use vm_stat
            output = _run_command(["vm_stat"])
        else:
            return f"⚠️  Memory check not implemented for {os_type}. Use the multi-agent workflow for assistance."
        
        return output
    except Exception as e:
        logger.error(f"Failed to check memory: {e}", exc_info=True)
        return f"Error checking memory usage on {os_type}: {str(e)}"


@tool
def check_disk_usage() -> str:
    """
    Check disk usage on the system.
    
    Works on Linux, macOS, and most Unix-like systems.

    Returns:
        Disk usage information for all mounted filesystems
    """
    # df -h is cross-platform (works on Linux, macOS, BSD, etc.)
    output = _run_command(["df", "-h"])
    return output


@tool
def get_process_list(filter_name: str | None = None) -> str:
    """
    Get a list of running processes.

    Args:
        filter_name: Optional process name to filter by

    Returns:
        Process list information
    """
    if filter_name:
        # Sanitize the filter name to prevent command injection
        safe_filter = _sanitize_input(filter_name)
        output = _run_command(["pgrep", "-a", safe_filter])
    else:
        output = _run_command(["ps", "aux", "--sort=-%mem"])
        # Return top 20 processes by memory
        lines = output.split("\n")
        output = "\n".join(lines[:21])  # Header + top 20

    return output


@tool
def check_system_logs(service: str | None = None, lines: int = 50) -> str:
    """
    Check system logs using journalctl (Linux) or log show (macOS).

    Args:
        service: Optional service name to filter logs
        lines: Number of log lines to retrieve

    Returns:
        System log entries
    """
    os_type = _get_os_type()
    
    try:
        if os_type == "Linux":
            # Linux: use journalctl
            cmd = ["journalctl", "-n", str(min(lines, 1000)), "--no-pager"]
            if service:
                safe_service = _sanitize_input(service)
                cmd.extend(["-u", safe_service])
        elif os_type == "Darwin":
            # macOS: use log show
            cmd = ["log", "show", "--predicate", "eventMessage contains ''", "--last", f"{min(lines, 1000)}"]
            if service:
                safe_service = _sanitize_input(service)
                cmd = ["log", "show", "--predicate", f"process == '{safe_service}'", "--last", f"{min(lines, 1000)}"]
        else:
            return f"⚠️  System log check not implemented for {os_type}. Use the multi-agent workflow for assistance."
        
        output = _run_command(cmd)
        return output
    except Exception as e:
        logger.error(f"Failed to check system logs: {e}", exc_info=True)
        return f"Error checking system logs on {os_type}: {str(e)}"


@tool
def check_network_connections() -> str:
    """
    Check active network connections.

    Returns:
        Network connection information
    """
    output = _run_command(["ss", "-tunap"])
    # Limit output to avoid too much data
    lines = output.split("\n")
    return "\n".join(lines[:100])


@tool
def get_system_info() -> str:
    """
    Get general system information.

    Returns:
        System information including OS, kernel, uptime
    """
    uname = _run_command(["uname", "-a"])
    uptime = _run_command(["uptime"])
    hostname = _run_command(["hostname"])

    return f"Hostname: {hostname}\nUptime: {uptime}\nSystem: {uname}"


@tool
def analyze_log_file(file_path: str, pattern: str | None = None, lines: int = 100) -> str:
    """
    Analyze a log file, optionally filtering by pattern.

    Args:
        file_path: Path to the log file
        pattern: Optional grep pattern to filter
        lines: Number of lines to retrieve

    Returns:
        Log file contents or filtered results
    """
    # Sanitize file path to prevent directory traversal and command injection
    safe_path = _sanitize_input(file_path)
    safe_lines = str(min(lines, 1000))
    
    if pattern:
        # Sanitize pattern to prevent command injection
        safe_pattern = _sanitize_input(pattern)
        output = _run_command(["grep", safe_pattern, safe_path])
        # Limit to last N lines
        lines_list = output.split("\n")
        return "\n".join(lines_list[-int(safe_lines):])
    else:
        output = _run_command(["tail", "-n", safe_lines, safe_path])
        return output


# Export all tools
linux_tools = [
    check_cpu_usage,
    check_memory_usage,
    check_disk_usage,
    get_process_list,
    check_system_logs,
    check_network_connections,
    get_system_info,
    analyze_log_file,
]

