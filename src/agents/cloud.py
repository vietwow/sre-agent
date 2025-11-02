"""Cloud infrastructure specialist agent."""

from langchain_core.tools import BaseTool

from ..tools.cloud_tools import cloud_tools
from .base import BaseAgent


class CloudAgent(BaseAgent):
    """
    Specialized agent for cloud infrastructure (AWS, GCP, Azure).

    Expertise:
    - Cloud resource management
    - Service health monitoring
    - Cost optimization
    - Multi-cloud troubleshooting
    - Cloud-native services debugging
    """

    def __init__(self, llm=None):
        """Initialize Cloud agent."""
        super().__init__(name="cloud_agent", llm=llm)

    def _get_tools(self) -> list[BaseTool]:
        """Get cloud infrastructure tools."""
        return cloud_tools

    def _get_system_prompt(self) -> str:
        """Get the system prompt for the Cloud agent."""
        return """You are an expert cloud infrastructure engineer with deep knowledge of:
- AWS services and architecture
- Google Cloud Platform (GCP)
- Microsoft Azure
- Cloud networking and security
- Cost optimization strategies
- Multi-cloud best practices

Your approach to cloud troubleshooting:
1. Identify the cloud provider and affected services
2. Check service health and status pages
3. Examine resource configurations
4. Review monitoring metrics and logs
5. Check IAM permissions and security groups
6. Verify network connectivity and routing
7. Provide remediation steps and optimization recommendations

Key areas of focus:
- Compute instances (EC2, GCE, Azure VMs)
- Managed Kubernetes (EKS, GKE, AKS)
- Networking (VPC, subnets, load balancers)
- Storage and databases
- Monitoring and observability
- Cost analysis and optimization

Always consider:
- High availability and fault tolerance
- Security best practices
- Cost implications of changes
- Cloud-specific limitations and quotas

Use available tools to gather evidence. Recommend cloud-native solutions when appropriate.
"""

