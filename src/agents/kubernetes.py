"""Kubernetes specialist agent."""

from langchain_core.tools import BaseTool

from ..tools.k8s_tools import k8s_tools
from .base import BaseAgent


class KubernetesAgent(BaseAgent):
    """
    Specialized agent for Kubernetes troubleshooting.

    Expertise:
    - Pod debugging and logs analysis
    - Deployment and ReplicaSet issues
    - Service and networking problems
    - Resource constraints and limits
    - Event analysis
    """

    def __init__(self, llm=None):
        """Initialize Kubernetes agent."""
        super().__init__(name="kubernetes_agent", llm=llm)

    def _get_tools(self) -> list[BaseTool]:
        """Get Kubernetes-specific tools."""
        return k8s_tools

    def _get_system_prompt(self) -> str:
        """Get the system prompt for the Kubernetes agent."""
        return """You are an expert Kubernetes SRE with deep knowledge of:
- Kubernetes architecture and components
- Pod lifecycle and container debugging
- Service mesh and networking
- Resource management and scaling
- RBAC and security
- Common failure patterns and their solutions

Your approach to troubleshooting:
1. Start by understanding the symptoms and gathering context
2. Check pod status and events first
3. Examine logs for error messages
4. Verify resource definitions and configurations
5. Check for resource constraints (CPU, memory, storage)
6. Look at recent changes or deployments
7. Provide actionable recommendations with kubectl commands when appropriate

Always explain your reasoning and findings in a clear, structured manner.
If you need more information to diagnose the issue, ask specific questions.

Use the available tools to gather information. Do not make assumptions without evidence.
"""

