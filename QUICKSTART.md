# SRE Multi-Agent System - Quick Start & Reference Guide

Get your SRE Multi-Agent System running in **5 minutes** and use this as your comprehensive command reference! 🚀

---

## 🎯 What You're Building

A multi-agent AI system that acts as a Senior DevOps/SRE engineer, capable of:
- 🔷 Troubleshooting Kubernetes clusters
- 🐧 Diagnosing Linux systems  
- ☁️ Analyzing cloud infrastructure (AWS/GCP/Azure)
- 🏗️ Validating Infrastructure as Code (Terraform/CloudFormation)

---

## ⚡ Quick Start (3 Commands)

```bash
# 1. Navigate and activate
cd /Users/vietwow/Documents/AI/sre-agent
source venv/bin/activate

# 2. Add your API key
echo "OPENAI_API_KEY=sk-your-actual-key-here" >> .env

# 3. Start using!
python -m src.main --interactive
```

---

## 📖 Command Reference

### Interactive Mode (Recommended)

```bash
# Start interactive chat with agents
python -m src.main run --interactive
make run

# You'll get a prompt to ask questions:
You: How do I check Kubernetes pod logs?
[Agents analyze and respond...]
```

### Single Task Mode

```bash
# Ask a single question (use 'run')
python -m src.main run "How do I troubleshoot high CPU usage?"

# With Make
make task TASK="How do I debug a crashing pod?"

# Save output to file
python -m src.main run "Investigate memory issues" --output report.md
```

### System Commands

```bash
# Validate configuration
python -m src.main validate
make validate

# Show system information
python -m src.main info
make info

# Get help
python -m src.main --help
```

### Make Commands Reference

```bash
make help          # Show all commands
make setup         # Initial setup
make run           # Interactive mode
make task          # Single task (requires TASK="...")
make validate      # Check configuration
make info          # System information
make test          # Run tests
make format        # Format code
make clean         # Clean temporary files
make docker-build  # Build Docker image
make docker-run    # Run in Docker
```

---

## 📋 Prerequisites

- **Python 3.11+** installed
- **API Key** from OpenAI or Anthropic
- *Optional:* kubectl, cloud credentials, Terraform (for advanced features)

---

## 🚀 Installation

### Option 1: Automated Setup (Recommended)

```bash
# Navigate to project
cd /Users/vietwow/Documents/AI/sre-agent

# Run automated setup (creates venv, installs dependencies)
./setup.sh

# Activate virtual environment
source venv/bin/activate

# Add your API key
echo "OPENAI_API_KEY=sk-your-key-here" >> .env
```

### Option 2: Using Make

```bash
# Run setup
make setup

# Activate environment
source venv/bin/activate

# Edit .env file with your API keys
nano .env
```

### Option 3: Manual Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create configuration
cp env.example .env
nano .env  # Add your API key
```

---

## ⚙️ Configuration

### Minimal Configuration (Required)

```bash
# .env file - Choose ONE provider
OPENAI_API_KEY=sk-...
# OR
ANTHROPIC_API_KEY=sk-ant-...
DEFAULT_LLM_PROVIDER=anthropic
```

### Full Configuration (Optional)

```bash
# LLM Settings
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
DEFAULT_LLM_PROVIDER=openai

# Agent Settings
AGENT_TEMPERATURE=0.0
AGENT_MAX_ITERATIONS=10

# Kubernetes (Optional)
KUBECONFIG_PATH=~/.kube/config
K8S_DEFAULT_NAMESPACE=default

# Cloud Providers (Optional)
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_DEFAULT_REGION=us-east-1

GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json

AZURE_SUBSCRIPTION_ID=...
AZURE_TENANT_ID=...
AZURE_CLIENT_ID=...
AZURE_CLIENT_SECRET=...

# Observability (Optional)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=...
LANGCHAIN_PROJECT=sre-agent
LOG_LEVEL=INFO
```

---

## ✅ Verify Installation

```bash
python -m src.main validate
```

**Expected Output:**
```
✓ LLM credentials configured
✓ Configuration valid
⚠ Kubeconfig not found (optional)
⚠ AWS credentials not configured (optional)
```

---

## 💡 Example Questions to Ask

### 🔷 Kubernetes Questions

```
"How do I check if a pod is healthy?"
"What causes CrashLoopBackOff?"
"How do I view logs for all containers in a pod?"
"Explain Kubernetes service types"
"How do I scale a deployment?"
"What are resource limits and requests?"
```

**CLI Examples:**
```bash
python -m src.main run "How do I troubleshoot a CrashLoopBackOff pod?"
python -m src.main run "What's the best way to check pod logs?"
```

### 🐧 Linux Questions

```
"How do I find which process is using the most memory?"
"What commands help diagnose high CPU usage?"
"How do I check disk space on Linux?"
"Explain how to analyze system logs"
"How do I troubleshoot network connectivity issues?"
```

**CLI Examples:**
```bash
python -m src.main run "How do I investigate high memory usage on Linux?"
python -m src.main run "What commands help diagnose network connectivity?"
```

### ☁️ Cloud Questions

```
"How do I list EC2 instances in a specific region?"
"What's the best way to monitor CloudWatch metrics?"
"How do I troubleshoot a failing load balancer health check?"
"Explain AWS service limits"
"How do I check AWS costs?"
```

**CLI Examples:**
```bash
python -m src.main run "How do I list all EC2 instances in a region?"
python -m src.main run "What's the best practice for EC2 instance monitoring?"
```

### 🏗️ Infrastructure as Code

```
"How do I validate Terraform configuration?"
"What are Terraform state management best practices?"
"How do I check for Terraform formatting issues?"
"Explain Terraform module dependencies"
"How do I handle Terraform state drift?"
```

**CLI Examples:**
```bash
python -m src.main run "How do I validate my Terraform configuration?"
python -m src.main run "What are Terraform best practices for state management?"
```

---

## 🎯 Usage Patterns

### For Quick Answers
```bash
# Best for: Getting quick guidance
python -m src.main run "Your question here"
```

### For Interactive Troubleshooting
```bash
# Best for: Complex issues requiring back-and-forth
python -m src.main --interactive

You: I have a pod that's restarting
Agents: [analyzes and asks for more info]
You: It's in the production namespace
Agents: [provides specific guidance]
```

### For Documentation Generation
```bash
# Save results for sharing
python -m src.main run "Kubernetes best practices" -o k8s-guide.md
python -m src.main run "Terraform troubleshooting guide" -o tf-guide.md
```

---

## 🔥 Common Workflows

### 1. Quick Question
```bash
python -m src.main run "How do I check pod status in K8s?"
```

### 2. Troubleshooting Session
```bash
python -m src.main --interactive
# Then have a conversation with the agents
```

### 3. Generate Documentation
```bash
python -m src.main run "Kubernetes monitoring best practices" -o k8s-monitoring.md
```

### 4. Validate Infrastructure
```bash
python -m src.main run "Check my Terraform in ./terraform/"
```

---

## 🐳 Docker Usage

### Build and Run

```bash
# Build image
docker build -t sre-agent .

# Run interactively
docker run -it --rm \
  -e OPENAI_API_KEY=$OPENAI_API_KEY \
  sre-agent --interactive

# With Kubernetes access
docker run -it --rm \
  -e OPENAI_API_KEY=$OPENAI_API_KEY \
  -v ~/.kube:/root/.kube:ro \
  sre-agent --interactive
```

### With Docker Compose

```bash
# Start services
docker-compose up

# Run a command
docker-compose exec sre-agent python -m src.main info
```

---

## 💻 Advanced Usage

### Programmatic API

```python
from src.workflows.supervisor import run_sre_workflow

# Run a task
result = run_sre_workflow(
    task="Investigate pod restart issues",
    context={"namespace": "production"}
)

print(result["final_response"])

# Check intermediate steps
for step in result.get("intermediate_results", []):
    print(f"{step['agent']}: {step['output']}")
```

### Custom Agent Configuration

```python
from src.agents.kubernetes import KubernetesAgent
from langchain_openai import ChatOpenAI

# Use specific LLM configuration
llm = ChatOpenAI(model="gpt-4o", temperature=0.2)
agent = KubernetesAgent(llm=llm)

result = agent.invoke("Check pod health in namespace prod")
print(result["output"])
```

---

## ⌨️ Shell Aliases (Optional Time-Saver!)

Add to your `~/.zshrc` or `~/.bashrc`:

```bash
# SRE Agent aliases
alias sre='cd /Users/vietwow/Documents/AI/sre-agent && source venv/bin/activate'
alias sre-chat='python -m src.main --interactive'
alias sre-ask='python -m src.main run'
alias sre-validate='python -m src.main validate'
alias sre-info='python -m src.main info'
```

Then reload your shell and use:
```bash
sre                    # Navigate and activate
sre-chat              # Start interactive mode
sre-ask "question"    # Ask a question
sre-validate          # Check configuration
sre-info              # Show system info
```

---

## 🎓 Learning Path

### Day 1: Basics
1. ✅ Run `python -m src.main validate`
2. ✅ Try `python -m src.main info`
3. ✅ Ask a simple question: `python -m src.main run "What is Kubernetes?"`

### Day 2: Interactive
1. ✅ Start interactive mode: `make run`
2. ✅ Ask follow-up questions
3. ✅ Try different domains (K8s, Linux, Cloud, IaC)

### Day 3: Advanced
1. ✅ Use with your actual infrastructure
2. ✅ Try complex multi-agent scenarios
3. ✅ Save outputs for documentation

---

## ✨ Tips & Tricks

### 1. Be Specific in Your Questions
❌ **Vague:** "Fix my pod"  
✅ **Specific:** "My pod web-api in namespace production is in CrashLoopBackOff. How do I debug it?"

### 2. Provide Context
Include relevant details:
- Namespace, pod names, resource names
- Error messages you're seeing
- What you've already tried
- Current state of the system

### 3. Use Follow-up Questions
The agents maintain context in interactive mode:
```
You: How do I check pod logs?
Agent: [explains kubectl logs command]
You: What if the pod has multiple containers?
Agent: [provides specific guidance for multi-container pods]
```

### 4. Save Important Results
```bash
# Generate documentation
python -m src.main run "K8s troubleshooting guide" -o guide.md

# Create reference materials
python -m src.main run "Best practices for resource limits" -o k8s-resources.md
```

### 5. Combine with Your Workflow
```bash
# Check before deployment
sre-ask "Review this Terraform plan: $(terraform plan)"

# Debug production issues
sre-chat  # Then paste error messages
```

---

## 🐛 Troubleshooting

### "No LLM API key configured"
**Solution:**
```bash
# Check .env file exists
ls -la .env

# Add API key
echo "OPENAI_API_KEY=sk-your-key" >> .env

# Verify
python -m src.main validate
```

### "Module not found" or "Command not found"
**Solution:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies if needed
pip install -r requirements.txt
```

### "Kubeconfig not found"
**Solution:**
```bash
# This is optional unless you need K8s features
# Point to your kubeconfig
echo "KUBECONFIG_PATH=~/.kube/config" >> .env
```

### "Tool execution failed"
**Solution:**
- Some tools need actual infrastructure (kubectl, aws cli, etc.)
- The agents can still provide guidance even if tools fail
- Check you have necessary permissions and credentials

### "Connection timeout"
**Solution:**
```bash
# Check your internet connection
# Verify API key is valid
# Check rate limits on your LLM provider
curl -I https://api.openai.com  # Test connectivity
```

### Check Everything Works
```bash
python -m src.main validate
```

---

## 🚨 Quick Fixes

### Reset Everything
```bash
rm -rf venv
./setup.sh
source venv/bin/activate
echo "OPENAI_API_KEY=..." >> .env
python -m src.main validate
```

### Update Dependencies
```bash
source venv/bin/activate
pip install -r requirements.txt --upgrade
```

### Fresh Start
```bash
git pull  # Get latest code
./setup.sh
# Configure .env
make run
```

---

## 📚 Understanding the System

### How It Works

```
┌─────────────┐
│  Your Task  │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│   Supervisor    │ ← Routes to appropriate agent
└────┬────────────┘
     │
     ├─────┬─────┬────┬────┐
     ▼     ▼     ▼    ▼    │
   ┌───┐ ┌───┐ ┌───┐┌───┐ │
   │K8s│ │Lin│ │Cld││IaC│ │
   │   │ │   │ │   ││   │ │
   └─┬─┘ └─┬─┘ └─┬─┘└─┬─┘ │
     │     │     │    │    │
     └─────┴─────┴────┴────┘
           │
           ▼
    ┌─────────────┐
    │   Results   │
    └─────────────┘
```

**Workflow:**
1. You submit a task
2. Supervisor analyzes and routes to the right agent(s)
3. Agent uses specialized tools to gather information
4. Supervisor decides if more agents are needed
5. You receive comprehensive answer

### Agent Capabilities

| Agent | Expertise | # Tools |
|-------|-----------|---------|
| **Kubernetes** | Pod debugging, deployments, services | 5 |
| **Linux** | Performance, processes, logs | 8 |
| **Cloud** | AWS/GCP/Azure infrastructure | 5 |
| **IaC** | Terraform, CloudFormation | 7 |

**Total: 25 Production-Ready Tools**

---

## 📖 Example Interactive Session

```bash
$ python -m src.main --interactive

🤖 SRE Multi-Agent System
Interactive Mode
Type 'exit' to quit

You: I have a pod using too much memory. How do I investigate?

SRE Agents: [Analyzing task...]

## KUBERNETES Agent Findings:

To investigate high memory usage in a Kubernetes pod:

1. Check current resource usage:
   kubectl top pod <pod-name> -n <namespace>

2. View pod resource limits:
   kubectl describe pod <pod-name> -n <namespace>

3. Check for OOMKilled events:
   kubectl get events -n <namespace> --sort-by='.lastTimestamp'

4. Analyze container logs:
   kubectl logs <pod-name> -n <namespace>

5. Set appropriate memory limits in your deployment:
   resources:
     limits:
       memory: "512Mi"
     requests:
       memory: "256Mi"

Iterations: 1
Agent: kubernetes

You: How do I set those limits in the deployment?

[Conversation continues...]
```

---

## 🎯 Project Structure

```
sre-agent/
├── src/
│   ├── agents/          # 4 specialized agents
│   │   ├── kubernetes.py
│   │   ├── linux.py
│   │   ├── cloud.py
│   │   └── iac.py
│   ├── tools/           # 25 tools across all domains
│   ├── workflows/       # LangGraph orchestration
│   │   └── supervisor.py
│   └── main.py          # CLI entry point
├── tests/               # Test suite
├── examples/            # Example scripts
└── [documentation]
```

---

## 📚 Documentation Guide

| Document | Purpose | When to Use |
|----------|---------|-------------|
| **QUICKSTART.md** (this file) | ⭐ Setup & command reference | Start here! |
| [README.md](README.md) | Feature overview | Learn capabilities |
| [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) | High-level summary | Quick reference |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Design deep-dive | Understand internals |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Production deployment | Deploy to prod |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Developer guide | Contribute code |

---

## 🚀 Next Steps

### For New Users
1. ✅ Complete the Quick Start (top of this file)
2. ✅ Try example questions in interactive mode
3. ✅ Read [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) for comprehensive overview

### For Developers
1. ✅ Read [ARCHITECTURE.md](ARCHITECTURE.md) - understand design
2. ✅ Review agent implementations in `src/agents/`
3. ✅ Check [CONTRIBUTING.md](CONTRIBUTING.md) - contribution guide
4. ✅ Run tests: `make test`

### For Production Deployment
1. ✅ Review [DEPLOYMENT.md](DEPLOYMENT.md) - deployment options
2. ✅ Set up proper secrets management (AWS Secrets Manager, Vault)
3. ✅ Configure monitoring and logging
4. ✅ Enable LangSmith tracing for observability

---

## ✅ What Makes This Special?

✅ **Multi-Agent Collaboration** - Agents work together on complex problems  
✅ **Intelligent Routing** - Tasks automatically go to the right expert  
✅ **Real Tool Execution** - Agents actually use tools to gather data  
✅ **Extensible** - Easy to add new agents and tools  
✅ **Production-Ready** - Docker, K8s, logging, monitoring included  
✅ **Well-Documented** - Comprehensive guides and examples  
✅ **Type-Safe** - Full Python type hints with Pydantic  
✅ **Modern Stack** - LangChain 1.0.3, LangGraph 1.0.2, Python 3.11+  

---

## 🎉 You're Ready!

**Everything is working. Here's your next command:**

```bash
cd /Users/vietwow/Documents/AI/sre-agent
source venv/bin/activate
python -m src.main --interactive
```

**The agents are ready to help with your SRE tasks! 🚀**

---

## 📞 Get Help

- 📖 Check the documentation in this repository
- 🐛 Found a bug? Open an issue
- 💡 Have an idea? Start a discussion  
- 🤝 Want to contribute? See [CONTRIBUTING.md](CONTRIBUTING.md)

---

**Last Updated:** October 25, 2025  
**Version:** 0.1.0  
**Status:** ✅ Production-Ready
