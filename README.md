# SRE Multi-Agent System

A sophisticated multi-agent system for SRE/DevOps tasks, powered by LangChain, LangGraph, and MCP.

## Architecture

This system uses a **supervisor pattern** with specialized agents:

- **Supervisor Agent**: Routes tasks to appropriate specialist agents
- **Kubernetes Agent**: Troubleshoots K8s clusters, pods, services, deployments
- **Linux Agent**: Diagnoses Linux systems, processes, performance issues
- **Cloud Agent**: Handles AWS/GCP/Azure infrastructure issues
- **IaC Agent**: Analyzes and fixes Terraform, CloudFormation, Pulumi code

## Features

- 🤖 Multi-agent orchestration with LangGraph
- 🔧 MCP integration for tool access
- 🔄 Stateful workflows for complex troubleshooting
- 📊 Structured output and reasoning traces
- 🧩 Modular, extensible architecture
- 🛡️ Error handling and retry logic

## Tech Stack

- **LangChain**: Agent framework and LLM orchestration
- **LangGraph**: Multi-agent workflows and state management
- **MCP (Model Context Protocol)**: Tool and context integration
- **Python 3.11+**: Core language

## Installation

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Configuration

Create a `.env` file:

```env
OPENAI_API_KEY=your_openai_api_key
# Or use other providers
ANTHROPIC_API_KEY=your_anthropic_api_key
```

## Usage

### Basic Example

```python
from src.workflows.supervisor import create_sre_workflow

# Create the workflow
workflow = create_sre_workflow()

# Run a troubleshooting task
result = workflow.invoke({
    "task": "Our Kubernetes pod 'web-api' in namespace 'production' is crashing. Please investigate.",
    "context": {}
})

print(result["final_response"])
```

### CLI Usage

```bash
# Run the agent (use 'run' subcommand for tasks)
python -m src.main run "Investigate high CPU usage on pod nginx-7d8b49c8-xyz"

# Interactive mode
python -m src.main run --interactive
```

## Project Structure

```
sre-agent/
├── src/
│   ├── agents/          # Specialized agent definitions
│   │   ├── base.py      # Base agent class
│   │   ├── kubernetes.py
│   │   ├── linux.py
│   │   ├── cloud.py
│   │   └── iac.py
│   ├── tools/           # MCP and custom tools
│   │   ├── mcp_tools.py
│   │   ├── k8s_tools.py
│   │   ├── linux_tools.py
│   │   └── cloud_tools.py
│   ├── workflows/       # LangGraph workflows
│   │   ├── supervisor.py
│   │   └── state.py
│   ├── utils/
│   │   ├── config.py
│   │   └── logger.py
│   └── main.py
├── tests/
├── requirements.txt
├── pyproject.toml
└── README.md
```

## Extending the System

### Adding a New Agent

1. Create agent class in `src/agents/`
2. Define tools and prompts
3. Register in supervisor workflow

### Adding MCP Tools

1. Define tool in `src/tools/`
2. Register with MCP server
3. Add to appropriate agent's toolkit

## Development

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run tests
pytest tests/

# Format code
black src/ tests/
ruff check src/ tests/
```

## License

MIT
