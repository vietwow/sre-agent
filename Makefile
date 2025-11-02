# Makefile for SRE Multi-Agent System

.PHONY: help install install-dev setup test lint format clean run docker-build docker-run

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z0-9_-]+:.*?## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install production dependencies
	./venv/bin/pip install -r requirements.txt

install-dev: ## Install development dependencies
	./venv/bin/pip install -r requirements-dev.txt
	./venv/bin/pre-commit install

setup: ## Initial setup (create venv, install deps, copy env file)
	python3 -m venv venv
	. venv/bin/activate && pip install --upgrade pip
	. venv/bin/activate && pip install -r requirements.txt
	cp env.example .env
	@echo "Setup complete! Edit .env with your API keys and run: source venv/bin/activate"

test: ## Run tests
	./venv/bin/pytest tests/ -v --cov=src --cov-report=html --cov-report=term

lint: ## Run linters
	./venv/bin/ruff check src/ tests/
	./venv/bin/mypy src/

format: ## Format code
	./venv/bin/black src/ tests/
	./venv/bin/isort src/ tests/
	./venv/bin/ruff check --fix src/ tests/

clean: ## Clean up generated files
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf htmlcov/ .coverage dist/ build/

run: ## Run the agent in interactive mode
	./venv/bin/python -m src.main run --interactive $(if $(PROVIDER),--provider $(PROVIDER),)

run-openai: ## Run interactive mode with OpenAI provider
	$(MAKE) run PROVIDER=openai

task: ## Run a single task (usage: make task TASK="your task here")
	./venv/bin/python -m src.main run "$(TASK)"

validate: ## Validate configuration
	./venv/bin/python -m src.main validate

info: ## Show system information
	./venv/bin/python -m src.main info

# Kubernetes quick diagnostics (no LLM)
k8s-nodes: ## List all K8s nodes
	./venv/bin/python -m src.main k8s nodes

k8s-pods: ## List pods (usage: make k8s-pods NS=namespace)
	./venv/bin/python -m src.main k8s pods $(if $(NS),-n $(NS),)

k8s-logs: ## Get pod logs (usage: make k8s-logs POD=podname NS=namespace)
	./venv/bin/python -m src.main k8s logs $(POD) $(if $(NS),-n $(NS),)

k8s-events: ## Get K8s events (usage: make k8s-events NS=namespace)
	./venv/bin/python -m src.main k8s events $(if $(NS),-n $(NS),)

# IaC quick diagnostics (no LLM)
iac-validate: ## Validate Terraform (usage: make iac-validate DIR=path)
	./venv/bin/python -m src.main iac validate $(if $(DIR),$(DIR),.)

iac-plan: ## Terraform plan (usage: make iac-plan DIR=path)
	./venv/bin/python -m src.main iac plan $(if $(DIR),$(DIR),.)

iac-fmt: ## Check Terraform formatting (usage: make iac-fmt DIR=path)
	./venv/bin/python -m src.main iac fmt $(if $(DIR),$(DIR),.)

# Cloud quick diagnostics (no LLM)
cloud-aws-ec2: ## List AWS EC2 instances (usage: make cloud-aws-ec2 REGION=us-east-1)
	./venv/bin/python -m src.main cloud aws-ec2 $(if $(REGION),-r $(REGION),)

cloud-aws-health: ## Check AWS service health
	./venv/bin/python -m src.main cloud aws-health

# Linux system diagnostics (no LLM)
linux-cpu: ## Check CPU usage
	./venv/bin/python -m src.main linux cpu

linux-memory: ## Check memory usage
	./venv/bin/python -m src.main linux memory

linux-disk: ## Check disk usage
	./venv/bin/python -m src.main linux disk

linux-ps: ## List processes (usage: make linux-ps FILTER=name)
	./venv/bin/python -m src.main linux ps $(if $(FILTER),-f $(FILTER),)

linux-info: ## Get system information
	./venv/bin/python -m src.main linux info

# Code review and quality analysis (no LLM)
review-lint: ## Run linter (usage: make review-lint PATH=src/)
	./venv/bin/python -m src.main review lint $(if $(PATH),$(PATH),.)

review-types: ## Run type checker (usage: make review-types PATH=src/)
	./venv/bin/python -m src.main review types $(if $(PATH),$(PATH),.)

review-security: ## Run security scan (usage: make review-security PATH=src/)
	./venv/bin/python -m src.main review security $(if $(PATH),$(PATH),.)

review-complexity: ## Check code complexity (usage: make review-complexity PATH=src/)
	./venv/bin/python -m src.main review complexity $(if $(PATH),$(PATH),.)

docker-build: ## Build Docker image
	docker build -t sre-agent:latest .

docker-run: ## Run Docker container in interactive mode
	docker-compose run --rm sre-agent --interactive

docker-up: ## Start services with docker-compose
	docker-compose up -d

docker-down: ## Stop services
	docker-compose down

docker-logs: ## View logs
	docker-compose logs -f sre-agent

