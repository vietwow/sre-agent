"""State definitions for LangGraph workflows."""

from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """
    State for the multi-agent workflow.

    This state is passed between agents and updated as the workflow progresses.
    """

    # The task description from the user
    task: str

    # Message history for the conversation
    messages: Annotated[list, add_messages]

    # The current agent working on the task
    current_agent: str

    # Which agent should act next
    next_agent: str

    # Context and findings gathered during execution
    context: dict[str, Any]

    # Intermediate results from agents
    intermediate_results: list[dict[str, Any]]

    # Final response to return to the user
    final_response: str

    # Iteration counter to prevent infinite loops
    iteration: int

    # Whether the task is complete
    is_complete: bool

    # Error information if any
    error: str | None


class KubernetesContext(TypedDict, total=False):
    """Kubernetes-specific context."""

    cluster_info: dict[str, Any]
    namespace: str
    pod_name: str | None
    deployment_name: str | None
    service_name: str | None
    logs: str | None
    events: list[dict[str, Any]]
    resource_status: dict[str, Any]


class LinuxContext(TypedDict, total=False):
    """Linux system context."""

    hostname: str
    cpu_usage: float
    memory_usage: float
    disk_usage: dict[str, Any]
    process_list: list[dict[str, Any]]
    network_stats: dict[str, Any]
    logs: str | None


class CloudContext(TypedDict, total=False):
    """Cloud infrastructure context."""

    provider: str  # aws, gcp, azure
    region: str
    resources: list[dict[str, Any]]
    service_status: dict[str, Any]
    cost_info: dict[str, Any]


class IaCContext(TypedDict, total=False):
    """Infrastructure as Code context."""

    tool: str  # terraform, cloudformation, pulumi
    working_directory: str
    plan_output: str | None
    validation_errors: list[str]
    resources: list[dict[str, Any]]

