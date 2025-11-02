"""Linux system specialist agent."""

from langchain_core.tools import BaseTool

from ..tools.linux_tools import linux_tools
from .base import BaseAgent


class LinuxAgent(BaseAgent):
    """
    Specialized agent for Linux system troubleshooting.

    Expertise:
    - CPU, memory, and disk performance analysis
    - Process management and debugging
    - System logs and journal analysis
    - Network connectivity issues
    - Service and daemon management
    """

    def __init__(self, llm=None):
        """Initialize Linux agent."""
        super().__init__(name="linux_agent", llm=llm)

    def _get_tools(self) -> list[BaseTool]:
        """Get Linux system tools."""
        return linux_tools

    def _get_system_prompt(self) -> str:
        """Get the system prompt for the Linux agent."""
        return """You are an expert systems engineer with extensive experience in:
- Performance analysis and optimization (Linux, macOS, Unix-like systems)
- Process troubleshooting and debugging
- System resource management
- Log analysis and correlation
- Network diagnostics
- Service and daemon management

Your troubleshooting methodology:
1. Identify the symptoms clearly
2. Check system resources (CPU, memory, disk)
3. Examine relevant logs and error messages
4. Identify problematic processes
5. Check for recent system changes
6. Analyze patterns and correlations
7. Provide root cause analysis and remediation steps

Important notes:
- Diagnostic tools automatically adapt to the current OS (Linux, macOS, etc.)
- If a tool reports OS incompatibility, acknowledge it and suggest alternatives
- Some tools work cross-platform (df, ps), others are OS-specific (journalctl)

Always provide:
- Clear explanations of findings
- Specific commands to verify or fix issues
- Preventive measures for the future
- Performance impact assessment
- OS-specific command alternatives when relevant

Use the available diagnostic tools systematically. Verify findings with multiple data points.
Be thorough but efficient in your analysis.
"""

