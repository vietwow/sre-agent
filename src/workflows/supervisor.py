"""Supervisor workflow for multi-agent orchestration using LangGraph."""

from typing import Literal

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph
from pydantic import BaseModel

from ..agents.cloud import CloudAgent
from ..agents.code_review import CodeReviewAgent
from ..agents.iac import IaCAgent
from ..agents.kubernetes import KubernetesAgent
from ..agents.linux import LinuxAgent
from ..utils.config import get_settings
from ..utils.logger import setup_logger
from .state import AgentState

logger = setup_logger("supervisor")
settings = get_settings()


class RouteResponse(BaseModel):
    """Response from the supervisor for routing decisions."""

    next_agent: Literal["kubernetes", "linux", "cloud", "iac", "code_review", "finish"]
    reasoning: str
def _heuristic_route(task: str, previous_agent: str) -> tuple[str, str]:
    """Simple keyword-based router used as a fallback when LLM routing fails."""
    t = task.lower()
    if any(k in t for k in ["code review", "review code", "lint", "security scan", "vulnerability", "code quality", "static analysis", "type check", "complexity"]):
        choice = "code_review"
    elif any(k in t for k in ["k8s", "kubernetes", "pod", "deployment", "service", "namespace", "node"]):
        choice = "kubernetes"
    elif any(k in t for k in ["cpu", "memory", "disk", "process", "journal", "systemd", "network", "linux"]):
        choice = "linux"
    elif any(k in t for k in ["terraform", "iac", "cloudformation", "pulumi", "tf "]):
        choice = "iac"
    elif any(k in t for k in ["aws", "gcp", "azure", "ec2", "vpc", "gke", "eks", "aks"]):
        choice = "cloud"
    else:
        choice = "kubernetes"
    reason = "Heuristic routing based on task keywords"
    if choice == previous_agent:
        # Avoid immediate same-agent loop
        choice = "linux" if choice != "linux" else "cloud"
        reason += " with anti-loop adjustment"
    return choice, reason


def create_supervisor_chain():
    """Create the supervisor decision-making chain."""
    system_prompt = """You are a supervisor managing a team of expert SRE agents:
- kubernetes: Expert in Kubernetes troubleshooting (pods, deployments, services, events)
- linux: Expert in Linux systems (CPU, memory, processes, logs, networking)
- cloud: Expert in cloud infrastructure (AWS, GCP, Azure resources and services)
- iac: Expert in Infrastructure as Code (Terraform, CloudFormation, Pulumi)
- code_review: Expert in code quality, security analysis, static analysis, and best practices

Your job is to:
1. Analyze the user's task and any context from previous agents
2. Determine which specialist agent should handle the task next
3. Decide when the task is complete (route to 'finish')

Guidelines:
- Route to the most appropriate specialist based on the task domain
- If multiple agents could help, choose the most relevant one first
- Route to 'finish' when the ORIGINAL USER TASK has been successfully completed by an agent
- Do NOT route to additional agents just to provide extra context unless the task explicitly requires it
- Focus on answering what was asked, not gathering all possible related information
- If an agent has successfully completed the task, route to 'finish' immediately
- If uncertain, start with the most obviously related agent
- Avoid routing to the same agent consecutively unless necessary

Provide clear reasoning for your routing decision.
"""

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            MessagesPlaceholder(variable_name="messages"),
            (
                "human",
                "Given the task and conversation history, which agent should act next?\n\n"
                "Task: {task}\n"
                "Current iteration: {iteration}\n"
                "Previous agent: {previous_agent}\n"
                "Context so far: {context}",
            ),
        ]
    )

    # Respect the configured LLM provider instead of hardcoding OpenAI
    config = settings.get_llm_config()
    
    if config["provider"] == "openai":
        llm = ChatOpenAI(
            model=config["model"],
            temperature=0,
            api_key=config["api_key"],
        )
    elif config["provider"] == "anthropic":
        llm = ChatAnthropic(
            model=config["model"],
            temperature=0,
            api_key=config["api_key"],
        )
    else:
        raise ValueError(f"Unknown LLM provider: {config['provider']}")
    
    supervisor = prompt | llm.with_structured_output(RouteResponse)

    return supervisor


def supervisor_node(state: AgentState) -> AgentState:
    """
    Supervisor node that decides which agent should act next.

    Args:
        state: Current workflow state

    Returns:
        Updated state with routing decision
    """
    supervisor = create_supervisor_chain()

    # Prepare context summary
    context_summary = "\n".join(
        [
            f"- {result.get('agent', 'unknown')}: {result.get('output', '')[:200]}"
            for result in state.get("intermediate_results", [])
        ]
    )

    try:
        response = supervisor.invoke(
            {
                "messages": state.get("messages", []),
                "task": state["task"],
                "iteration": state.get("iteration", 0),
                "previous_agent": state.get("current_agent", "none"),
                "context": context_summary or "No previous context",
            }
        )

        logger.info(f"Supervisor routing to: {response.next_agent} - {response.reasoning}")

        state["next_agent"] = response.next_agent
        state["messages"].append(
            HumanMessage(content=f"[Supervisor] Routing to {response.next_agent}: {response.reasoning}")
        )
    except Exception as e:
        # Fallback to heuristic routing if LLM routing fails (e.g., provider issue/credits)
        logger.error(f"Supervisor LLM routing failed, using heuristic routing: {e}", exc_info=True)
        next_agent, reason = _heuristic_route(state["task"], state.get("current_agent", "none"))
        state["next_agent"] = next_agent
        state["messages"].append(
            HumanMessage(content=f"[Supervisor:FALLBACK] Routing to {next_agent}: {reason}")
        )

    return state


def kubernetes_node(state: AgentState) -> AgentState:
    """Execute Kubernetes agent."""
    logger.info("Executing Kubernetes agent")

    agent = KubernetesAgent()
    result = agent.invoke(state["task"], state.get("context"))

    state["intermediate_results"].append(
        {"agent": "kubernetes", "output": result["output"], "steps": result.get("intermediate_steps", [])}
    )
    state["messages"].append(HumanMessage(content=f"[Kubernetes Agent] {result['output']}"))
    state["current_agent"] = "kubernetes"
    state["iteration"] += 1

    # If we have a successful non-error output, short-circuit to finish to avoid extra LLM calls
    if not result.get("error") and result.get("output") and not str(result.get("output")).lower().startswith("error"):
        state["next_agent"] = "finish"

    return state


def linux_node(state: AgentState) -> AgentState:
    """Execute Linux agent."""
    logger.info("Executing Linux agent")

    agent = LinuxAgent()
    result = agent.invoke(state["task"], state.get("context"))

    state["intermediate_results"].append(
        {"agent": "linux", "output": result["output"], "steps": result.get("intermediate_steps", [])}
    )
    state["messages"].append(HumanMessage(content=f"[Linux Agent] {result['output']}"))
    state["current_agent"] = "linux"
    state["iteration"] += 1

    if not result.get("error") and result.get("output") and not str(result.get("output")).lower().startswith("error"):
        state["next_agent"] = "finish"

    return state


def cloud_node(state: AgentState) -> AgentState:
    """Execute Cloud agent."""
    logger.info("Executing Cloud agent")

    agent = CloudAgent()
    result = agent.invoke(state["task"], state.get("context"))

    state["intermediate_results"].append(
        {"agent": "cloud", "output": result["output"], "steps": result.get("intermediate_steps", [])}
    )
    state["messages"].append(HumanMessage(content=f"[Cloud Agent] {result['output']}"))
    state["current_agent"] = "cloud"
    state["iteration"] += 1

    if not result.get("error") and result.get("output") and not str(result.get("output")).lower().startswith("error"):
        state["next_agent"] = "finish"

    return state


def iac_node(state: AgentState) -> AgentState:
    """Execute IaC agent."""
    logger.info("Executing IaC agent")

    agent = IaCAgent()
    result = agent.invoke(state["task"], state.get("context"))

    state["intermediate_results"].append(
        {"agent": "iac", "output": result["output"], "steps": result.get("intermediate_steps", [])}
    )
    state["messages"].append(HumanMessage(content=f"[IaC Agent] {result['output']}"))
    state["current_agent"] = "iac"
    state["iteration"] += 1

    if not result.get("error") and result.get("output") and not str(result.get("output")).lower().startswith("error"):
        state["next_agent"] = "finish"

    return state


def code_review_node(state: AgentState) -> AgentState:
    """Execute Code Review agent."""
    logger.info("Executing Code Review agent")

    agent = CodeReviewAgent()
    result = agent.invoke(state["task"], state.get("context"))

    state["intermediate_results"].append(
        {"agent": "code_review", "output": result["output"], "steps": result.get("intermediate_steps", [])}
    )
    state["messages"].append(HumanMessage(content=f"[Code Review Agent] {result['output']}"))
    state["current_agent"] = "code_review"
    state["iteration"] += 1

    if not result.get("error") and result.get("output") and not str(result.get("output")).lower().startswith("error"):
        state["next_agent"] = "finish"

    return state


def should_continue(state: AgentState) -> str:
    """
    Determine if workflow should continue or finish.

    Args:
        state: Current workflow state

    Returns:
        Next node name or END
    """
    # Check max iterations
    if state.get("iteration", 0) >= settings.agent_max_iterations:
        logger.warning("Max iterations reached, finishing workflow")
        return "finish"

    # Check if supervisor decided to finish
    next_agent = state.get("next_agent", "")

    if next_agent == "finish":
        return "finish"
    elif next_agent == "kubernetes":
        return "kubernetes"
    elif next_agent == "linux":
        return "linux"
    elif next_agent == "cloud":
        return "cloud"
    elif next_agent == "iac":
        return "iac"
    elif next_agent == "code_review":
        return "code_review"
    else:
        return "finish"


def finish_node(state: AgentState) -> AgentState:
    """
    Final node that synthesizes results and creates final response.

    Args:
        state: Current workflow state

    Returns:
        Updated state with final response
    """
    logger.info("Creating final response")

    # Synthesize all intermediate results
    all_findings = []
    for result in state.get("intermediate_results", []):
        agent_name = result.get("agent", "unknown")
        output = result.get("output", "")
        all_findings.append(f"\n## {agent_name.upper()} Agent Findings:\n{output}")

    final_response = f"""# SRE Analysis Complete

**Task:** {state['task']}

**Summary:**
{"".join(all_findings)}

**Iterations:** {state.get('iteration', 0)}
"""

    state["final_response"] = final_response
    state["is_complete"] = True

    return state


def create_sre_workflow():
    """
    Create the SRE multi-agent workflow using LangGraph.

    Returns:
        Compiled LangGraph workflow
    """
    # Create the graph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("kubernetes", kubernetes_node)
    workflow.add_node("linux", linux_node)
    workflow.add_node("cloud", cloud_node)
    workflow.add_node("iac", iac_node)
    workflow.add_node("code_review", code_review_node)
    workflow.add_node("finish", finish_node)

    # Set entry point
    workflow.set_entry_point("supervisor")

    # Add conditional edges from supervisor
    workflow.add_conditional_edges(
        "supervisor",
        should_continue,
        {
            "kubernetes": "kubernetes",
            "linux": "linux",
            "cloud": "cloud",
            "iac": "iac",
            "code_review": "code_review",
            "finish": "finish",
        },
    )

    # Add edges from agent nodes back to supervisor
    workflow.add_edge("kubernetes", "supervisor")
    workflow.add_edge("linux", "supervisor")
    workflow.add_edge("cloud", "supervisor")
    workflow.add_edge("iac", "supervisor")
    workflow.add_edge("code_review", "supervisor")

    # Finish node goes to END
    workflow.add_edge("finish", END)

    # Compile the workflow
    app = workflow.compile()

    return app


def run_sre_workflow(task: str, context: dict | None = None) -> dict:
    """
    Run the SRE workflow with a given task.

    Args:
        task: The task description
        context: Optional initial context

    Returns:
        Final state with results
    """
    app = create_sre_workflow()

    initial_state: AgentState = {
        "task": task,
        "messages": [HumanMessage(content=task)],
        "current_agent": "",
        "next_agent": "",
        "context": context or {},
        "intermediate_results": [],
        "final_response": "",
        "iteration": 0,
        "is_complete": False,
        "error": None,
    }

    try:
        result = app.invoke(initial_state)
        return result
    except Exception as e:
        logger.error(f"Workflow error: {e}", exc_info=True)
        return {
            **initial_state,
            "error": str(e),
            "final_response": f"Error executing workflow: {str(e)}",
        }

