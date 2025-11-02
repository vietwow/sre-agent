"""Logging configuration for the SRE agent system."""

import json
import logging
import sys
from datetime import datetime
from typing import Any

from rich.console import Console
from rich.logging import RichHandler

from .config import get_settings

settings = get_settings()


class JSONFormatter(logging.Formatter):
    """JSON log formatter for structured logging."""

    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        # Add any extra fields
        if hasattr(record, "extra_fields"):
            log_data.update(record.extra_fields)

        return json.dumps(log_data)


def setup_logger(name: str, level: str | None = None) -> logging.Logger:
    """
    Set up a logger with the configured format.

    Args:
        name: Logger name
        level: Optional log level override

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    log_level = level or settings.log_level
    logger.setLevel(getattr(logging, log_level.upper()))

    # Remove existing handlers
    logger.handlers.clear()

    # Add handler based on format configuration
    if settings.log_format == "json":
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JSONFormatter())
    else:
        # Use Rich handler for beautiful console output
        console = Console(stderr=True)
        handler = RichHandler(
            console=console,
            show_time=True,
            show_path=True,
            markup=True,
            rich_tracebacks=True,
            tracebacks_show_locals=True,
        )
        handler.setFormatter(
            logging.Formatter(
                "%(message)s",
                datefmt="[%X]",
            )
        )

    logger.addHandler(handler)
    logger.propagate = False

    return logger


class AgentLogger:
    """
    Specialized logger for agent operations with structured context.
    """

    def __init__(self, agent_name: str):
        """Initialize agent logger."""
        self.logger = setup_logger(f"agent.{agent_name}")
        self.agent_name = agent_name

    def log_task_start(self, task: str, context: dict[str, Any] | None = None) -> None:
        """Log the start of a task."""
        self.logger.info(
            f"[bold cyan]Starting task:[/bold cyan] {task}",
            extra={"extra_fields": {"agent": self.agent_name, "task": task, "context": context}},
        )

    def log_task_complete(
        self, task: str, result: str, duration: float | None = None
    ) -> None:
        """Log task completion."""
        msg = f"[bold green]Task completed:[/bold green] {task}"
        if duration:
            msg += f" ([cyan]{duration:.2f}s[/cyan])"
        self.logger.info(
            msg,
            extra={"extra_fields": {"agent": self.agent_name, "task": task, "result": result}},
        )

    def log_tool_call(self, tool_name: str, args: dict[str, Any]) -> None:
        """Log a tool invocation."""
        self.logger.debug(
            f"[yellow]Tool call:[/yellow] {tool_name}",
            extra={
                "extra_fields": {
                    "agent": self.agent_name,
                    "tool": tool_name,
                    "arguments": args,
                }
            },
        )

    def log_error(self, error: str, exc_info: Exception | None = None) -> None:
        """Log an error with traceback when available."""
        if exc_info is not None:
            # Ensure traceback is captured reliably
            self.logger.exception(
                f"[bold red]Error:[/bold red] {error}",
                extra={"extra_fields": {"agent": self.agent_name, "error": error}},
            )
        else:
            self.logger.error(
                f"[bold red]Error:[/bold red] {error}",
                extra={"extra_fields": {"agent": self.agent_name, "error": error}},
            )

    def log_thinking(self, thought: str) -> None:
        """Log agent reasoning/thinking."""
        self.logger.debug(
            f"[italic]💭 Thinking:[/italic] {thought}",
            extra={"extra_fields": {"agent": self.agent_name, "thought": thought}},
        )


# Global logger instance
logger = setup_logger("sre-agent")

