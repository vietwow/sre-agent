# Architecture Documentation

## Overview

The SRE Multi-Agent System uses a **supervisor pattern** with specialized agents orchestrated through LangGraph. This architecture enables intelligent routing of tasks to domain-specific experts while maintaining context across the entire troubleshooting workflow.

## Core Components

### 1. Supervisor Agent (Router)

**Location:** `src/workflows/supervisor.py`

The supervisor is the orchestration brain:
- Receives user tasks
- Analyzes task requirements
- Routes to appropriate specialist agent(s)
- Synthesizes results from multiple agents
- Determines when sufficient information has been gathered

**Key Features:**
- Uses structured output (Pydantic) for reliable routing decisions
- Maintains conversation context
- Prevents infinite loops with iteration limits
- Provides reasoning for each routing decision

### 2. Specialized Agents

Each agent is a domain expert with:
- Specific tools for their domain
- Tailored system prompts
- Domain-specific reasoning patterns

#### Kubernetes Agent
**Location:** `src/agents/kubernetes.py`

**Expertise:**
- Pod debugging and lifecycle management
- Deployment and ReplicaSet troubleshooting
- Service and networking issues
- Resource constraints analysis
- Event correlation

**Tools:**
- `get_pod_status`: Pod status inspection
- `get_pod_logs`: Log retrieval
- `get_pod_events`: Event analysis
- `describe_deployment`: Deployment details
- `get_service_info`: Service configuration

#### Linux Agent
**Location:** `src/agents/linux.py`

**Expertise:**
- System performance analysis
- Process debugging
- Log analysis
- Network diagnostics
- Resource management

**Tools:**
- `check_cpu_usage`: CPU monitoring
- `check_memory_usage`: Memory analysis
- `check_disk_usage`: Disk space check
- `get_process_list`: Process enumeration
- `check_system_logs`: Log retrieval
- `check_network_connections`: Network analysis
- `analyze_log_file`: Log file parsing

#### Cloud Agent
**Location:** `src/agents/cloud.py`

**Expertise:**
- Multi-cloud infrastructure (AWS, GCP, Azure)
- Service health monitoring
- Resource management
- Cost optimization
- Cloud-native debugging

**Tools:**
- `list_aws_ec2_instances`: EC2 instance listing
- `get_aws_cloudwatch_metrics`: Metrics retrieval
- `list_gcp_compute_instances`: GCP instance listing
- `list_azure_vms`: Azure VM listing
- `check_aws_service_health`: Service health checks

#### IaC Agent
**Location:** `src/agents/iac.py`

**Expertise:**
- Terraform configuration analysis
- CloudFormation template validation
- State management
- Drift detection
- Best practices enforcement

**Tools:**
- `terraform_validate`: Configuration validation
- `terraform_plan`: Plan generation
- `terraform_fmt_check`: Format checking
- `terraform_show_state`: State inspection
- `analyze_terraform_dependencies`: Dependency analysis
- `check_cloudformation_template`: Template validation
- `list_terraform_providers`: Provider listing

### 3. LangGraph Workflow

**Location:** `src/workflows/supervisor.py`

The workflow implements a state machine:

```
[User Input] → [Supervisor] → [Specialist Agent] → [Supervisor] → ...
                     ↓                                     ↓
                  [Finish] ← ← ← ← ← ← ← ← ← ← ← ← ← ← ← ←
                     ↓
                [Final Response]
```

**State Management:**
- Uses `AgentState` TypedDict for type safety
- Maintains message history
- Tracks intermediate results
- Preserves context across agent transitions
- Monitors iteration count

**Workflow Nodes:**
- `supervisor_node`: Routing decisions
- `kubernetes_node`: K8s agent execution
- `linux_node`: Linux agent execution
- `cloud_node`: Cloud agent execution
- `iac_node`: IaC agent execution
- `finish_node`: Result synthesis

**Conditional Edges:**
- From supervisor to specialist agents (based on routing decision)
- From specialist agents back to supervisor (for re-evaluation)
- From supervisor to finish (when task is complete)

### 4. Tool System

**Location:** `src/tools/`

Tools are implemented using LangChain's `@tool` decorator:

```python
@tool
def get_pod_status(namespace: str, pod_name: str | None = None) -> str:
    """Get the status of a Kubernetes pod."""
    # Implementation
```

**Tool Categories:**
- **K8s Tools:** Direct Kubernetes API calls
- **Linux Tools:** Shell command execution
- **Cloud Tools:** Cloud provider SDK calls (boto3, google-cloud, azure-sdk)
- **IaC Tools:** Terraform CLI invocations
- **MCP Tools:** Model Context Protocol integration (placeholder)

### 5. Configuration Management

**Location:** `src/utils/config.py`

Uses Pydantic Settings for:
- Environment variable loading
- Type validation
- Default values
- Multi-provider support

**Configuration Hierarchy:**
1. Environment variables
2. `.env` file
3. Default values

### 6. Logging & Observability

**Location:** `src/utils/logger.py`

**Features:**
- Structured logging (JSON or Rich console)
- Agent-specific loggers
- Task tracking
- Tool call logging
- Error context

**Integration:**
- LangSmith tracing (optional)
- Rich console output
- Configurable log levels

## Data Flow

### Typical Execution Flow

1. **Task Submission**
   ```
   User → CLI/API → create_sre_workflow()
   ```

2. **Initial State Creation**
   ```python
   initial_state = {
       "task": user_task,
       "messages": [HumanMessage(content=user_task)],
       "intermediate_results": [],
       ...
   }
   ```

3. **Supervisor Analysis**
   ```
   Supervisor analyzes task
   → Calls LLM with structured output
   → Returns RouteResponse(next_agent="kubernetes", reasoning="...")
   ```

4. **Agent Execution**
   ```
   kubernetes_node(state)
   → Creates KubernetesAgent
   → Invokes agent with task
   → Agent uses tools to gather information
   → Returns results
   → Updates state.intermediate_results
   ```

5. **Iteration or Completion**
   ```
   Back to Supervisor
   → Evaluates if more information needed
   → Routes to another agent OR finish
   ```

6. **Final Synthesis**
   ```
   finish_node(state)
   → Combines all intermediate results
   → Generates comprehensive response
   → Returns to user
   ```

## Design Patterns

### 1. Supervisor Pattern
Central coordinator delegates to specialists based on task requirements.

**Advantages:**
- Clear separation of concerns
- Easy to add new specialists
- Centralized decision-making
- Context preservation

### 2. Tool-Agent Separation
Tools are separate from agents for modularity.

**Advantages:**
- Tools can be reused across agents
- Easier testing
- Clear boundaries
- Independent evolution

### 3. State Machine (LangGraph)
Workflow as an explicit state machine.

**Advantages:**
- Predictable behavior
- Easy to visualize
- Debuggable
- Fault-tolerant

### 4. Structured Output
Use Pydantic models for LLM outputs.

**Advantages:**
- Type safety
- Validation
- Reliable parsing
- Self-documenting

## Extension Points

### Adding a New Agent

1. Create agent class in `src/agents/new_agent.py`:
   ```python
   from .base import BaseAgent
   from ..tools.new_tools import new_tools
   
   class NewAgent(BaseAgent):
       def _get_tools(self):
           return new_tools
       
       def _get_system_prompt(self):
           return "You are an expert in..."
   ```

2. Add tools in `src/tools/new_tools.py`:
   ```python
   @tool
   def new_tool_function(param: str) -> str:
       """Tool description."""
       # Implementation
   ```

3. Register in supervisor (`src/workflows/supervisor.py`):
   - Add to `RouteResponse` literal
   - Create node function
   - Add node to graph
   - Add conditional edge

### Adding a New Tool

1. Define in appropriate `src/tools/*_tools.py`:
   ```python
   @tool
   def my_new_tool(param1: str, param2: int) -> str:
       """Describe what the tool does."""
       # Implementation
       return result
   ```

2. Add to tool list:
   ```python
   my_tools = [existing_tool, my_new_tool]
   ```

3. Tool automatically available to agent

### MCP Integration

The system has placeholder MCP integration (`src/tools/mcp_tools.py`).

To fully integrate MCP:
1. Implement `MCPClient` with actual protocol
2. Connect to MCP servers
3. Register MCP tools dynamically
4. Use MCP for enhanced context retrieval

## Performance Considerations

### Parallel Tool Execution
Current implementation is sequential. For performance:
- Use `asyncio` for concurrent tool calls
- Implement agent async methods
- Parallel agent execution where possible

### Caching
- Cache LLM responses for identical queries
- Cache tool results (with TTL)
- Use LangChain caching

### Rate Limiting
- Implement rate limiting for API calls
- Respect cloud provider quotas
- Batch requests where possible

## Security Considerations

1. **Credentials Management**
   - Never commit `.env` files
   - Use secret managers in production
   - Rotate credentials regularly

2. **Command Execution**
   - Validate inputs before shell execution
   - Use parameterized commands
   - Limit command scope

3. **Cloud Access**
   - Use least-privilege IAM roles
   - Enable audit logging
   - Monitor API usage

4. **Kubernetes Access**
   - Use RBAC appropriately
   - Limit namespace access
   - Read-only where possible

## Testing Strategy

### Unit Tests
- Test individual tools
- Mock external dependencies
- Validate agent initialization

### Integration Tests
- Test agent workflows
- Test supervisor routing
- Test state transitions

### End-to-End Tests
- Full workflow execution
- Multi-agent scenarios
- Error handling

## Monitoring & Observability

### LangSmith Integration
- Enable with `LANGCHAIN_TRACING_V2=true`
- Trace full execution paths
- Monitor LLM costs
- Debug agent decisions

### Logging Levels
- DEBUG: All tool calls and reasoning
- INFO: Agent transitions
- WARNING: Unexpected conditions
- ERROR: Failures

### Metrics to Track
- Task completion time
- Agent routing accuracy
- Tool success rates
- LLM token usage
- Error rates

## Future Enhancements

1. **Memory/Learning**
   - Store successful troubleshooting patterns
   - Learn from past incidents
   - Build knowledge base

2. **Proactive Monitoring**
   - Continuous health checks
   - Anomaly detection
   - Predictive analysis

3. **Human-in-the-Loop**
   - Approval workflows for destructive operations
   - Feedback collection
   - Knowledge verification

4. **Enhanced MCP Integration**
   - Full MCP protocol support
   - Dynamic tool discovery
   - Context streaming

5. **Multi-Agent Collaboration**
   - Agents working together on subtasks
   - Shared context pools
   - Consensus mechanisms

