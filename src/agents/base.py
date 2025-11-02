"""Base agent class for all specialized agents."""

from abc import ABC, abstractmethod
from typing import Any

from langchain import agents
from langchain_anthropic import ChatAnthropic
from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import BaseTool
from langchain_openai import ChatOpenAI

from ..utils.config import get_settings
from ..utils.logger import AgentLogger


class BaseAgent(ABC):
    """
    Base class for all specialized SRE agents.

    Each agent has:
    - A specific domain expertise (K8s, Linux, Cloud, IaC)
    - A set of tools it can use
    - A system prompt defining its role
    - An LLM for reasoning
    - An agent executor that enables actual tool usage
    """

    def __init__(self, name: str, llm: BaseChatModel | None = None):
        """
        Initialize the base agent.

        Args:
            name: Agent name/identifier
            llm: Optional LLM instance. If not provided, creates one from config.
        """
        self.name = name
        self.settings = get_settings()
        self.logger = AgentLogger(name)
        self.llm = llm or self._create_llm()
        self.tools = self._get_tools()
        # Lazily create the agent executor to avoid heavy initialization during simple construction/tests
        self._agent_executor: Any | None = None

    def _create_llm(self) -> BaseChatModel:
        """Create LLM instance based on configuration."""
        config = self.settings.get_llm_config()

        if config["provider"] == "openai":
            return ChatOpenAI(
                model=config["model"],
                temperature=config["temperature"],
                api_key=config["api_key"],
            )
        elif config["provider"] == "anthropic":
            return ChatAnthropic(
                model=config["model"],
                temperature=config["temperature"],
                api_key=config["api_key"],
            )
        else:
            raise ValueError(f"Unknown provider: {config['provider']}")

    @abstractmethod
    def _get_tools(self) -> list[BaseTool]:
        """
        Get the tools available to this agent.

        Returns:
            List of LangChain tools
        """
        pass

    @abstractmethod
    def _get_system_prompt(self) -> str:
        """
        Get the system prompt defining the agent's role and capabilities.

        Returns:
            System prompt string
        """
        pass

    def _create_agent_executor(self) -> Any:
        """
        Create an agent with tool-calling capabilities.
        
        This is the CRITICAL piece that enables tools to actually be called.
        """
        system_prompt = self._get_system_prompt()
        enhanced_prompt = system_prompt + """

Important guidelines:
- Always use the available tools to gather real data
- Be thorough in your investigation  
- Provide specific, actionable recommendations
- Include relevant commands, configurations, or fixes when appropriate"""
        
        # Create agent using the LangChain factory (returns a CompiledStateGraph capable of tool invocation)
        return agents.create_agent(
            model=self.llm,
            tools=self.tools,
            system_prompt=enhanced_prompt,
        )

    def _get_or_create_agent(self) -> Any:
        """Get a cached agent executor or create it on first use."""
        if self._agent_executor is None:
            self._agent_executor = self._create_agent_executor()
        return self._agent_executor

    def invoke(self, task: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
        """
        Synchronously invoke the agent with a task.

        Args:
            task: The task description
            context: Optional context from previous agents

        Returns:
            Result dictionary with output and intermediate steps
        """
        self.logger.log_task_start(task, context)

        # Prepare input with context
        input_text = task
        if context:
            context_str = "\n".join([f"{k}: {v}" for k, v in context.items()])
            input_text = f"Task: {task}\n\nContext from previous steps:\n{context_str}"

        try:
            # The agent will now actually call tools (CompiledStateGraph)
            agent = self._get_or_create_agent()
            result = agent.invoke({"messages": [{"role": "user", "content": input_text}]})
            
            # Extract the last message as the output
            messages = result.get("messages", [])
            if messages:
                last_message = messages[-1]
                if hasattr(last_message, "content"):
                    output = last_message.content
                else:
                    output = str(last_message)
            else:
                output = "No response generated"
            
            self.logger.log_task_complete(task, output)
            
            return {
                "output": output,
                "intermediate_steps": messages[:-1] if len(messages) > 1 else [],
            }
        except Exception as e:
            # Attempt provider/model fallbacks for common runtime issues
            error_text = str(e)
            # OpenAI model not found → fallback to a broadly available model
            if (
                ("model_not_found" in error_text) or ("does not exist" in error_text.lower())
            ) and self.settings.openai_api_key:
                try:
                    self.logger.log_error("OpenAI model not found; falling back to gpt-4o-mini and retrying once")
                    self.llm = ChatOpenAI(
                        model="gpt-4o-mini",
                        temperature=self.settings.agent_temperature,
                        api_key=self.settings.openai_api_key,
                    )
                    self._agent_executor = None
                    agent = self._get_or_create_agent()
                    result = agent.invoke({"messages": [{"role": "user", "content": input_text}]})

                    messages = result.get("messages", [])
                    if messages:
                        last_message = messages[-1]
                        output = last_message.content if hasattr(last_message, "content") else str(last_message)
                    else:
                        output = "No response generated"
                    self.logger.log_task_complete(task, output)
                    return {
                        "output": output,
                        "intermediate_steps": messages[:-1] if len(messages) > 1 else [],
                    }
                except Exception as e2:
                    self.logger.log_error(f"Fallback to gpt-4o-mini failed for task: {task}", e2)
                    return {
                        "output": f"Error executing task after fallback: {str(e2)}",
                        "intermediate_steps": [],
                        "error": str(e2),
                    }

            # Anthropic credits exhausted → fallback to OpenAI if available
            if "credit balance is too low" in error_text.lower() and self.settings.openai_api_key:
                try:
                    # Switch to OpenAI and retry once
                    self.logger.log_error("Anthropic credit error; falling back to OpenAI and retrying once")
                    self.llm = ChatOpenAI(
                        model=self.settings.openai_model,
                        temperature=self.settings.agent_temperature,
                        api_key=self.settings.openai_api_key,
                    )
                    # Reset executor to rebuild with new model
                    self._agent_executor = None
                    agent = self._get_or_create_agent()
                    result = agent.invoke({"messages": [{"role": "user", "content": input_text}]})

                    messages = result.get("messages", [])
                    if messages:
                        last_message = messages[-1]
                        output = last_message.content if hasattr(last_message, "content") else str(last_message)
                    else:
                        output = "No response generated"
                    self.logger.log_task_complete(task, output)
                    return {
                        "output": output,
                        "intermediate_steps": messages[:-1] if len(messages) > 1 else [],
                    }
                except Exception as e2:
                    self.logger.log_error(f"Fallback to OpenAI failed for task: {task}", e2)
                    return {
                        "output": f"Error executing task after fallback: {str(e2)}",
                        "intermediate_steps": [],
                        "error": str(e2),
                    }

            # OpenAI quota/429 → attempt a direct tool-only fallback for well-known utilities
            if ("insufficient_quota" in error_text) or ("exceeded your current quota" in error_text.lower()):
                try:
                    # Simple keyword-based direct tool dispatch without LLM
                    lowered = task.lower()
                    # Find tools by name
                    name_to_tool = {getattr(t, "name", ""): t for t in (self.tools or [])}
                    if "node" in lowered and "list_nodes" in name_to_tool:
                        result_text = name_to_tool["list_nodes"].invoke({})
                        self.logger.log_task_complete(task, str(result_text))
                        return {"output": str(result_text), "intermediate_steps": []}
                except Exception as e3:
                    self.logger.log_error("Direct tool fallback failed", e3)

            # No fallback available or different error
            self.logger.log_error(f"Failed to execute task: {task}", e)
            return {
                "output": f"Error executing task: {str(e)}",
                "intermediate_steps": [],
                "error": str(e),
            }

    async def ainvoke(self, task: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
        """
        Asynchronously invoke the agent with a task.

        Args:
            task: The task description
            context: Optional context from previous agents

        Returns:
            Result dictionary with output and intermediate steps
        """
        self.logger.log_task_start(task, context)

        # Prepare input with context
        input_text = task
        if context:
            context_str = "\n".join([f"{k}: {v}" for k, v in context.items()])
            input_text = f"Task: {task}\n\nContext from previous steps:\n{context_str}"

        try:
            agent = self._get_or_create_agent()
            result = await agent.ainvoke({"messages": [{"role": "user", "content": input_text}]})
            
            # Extract the last message as the output
            messages = result.get("messages", [])
            if messages:
                last_message = messages[-1]
                if hasattr(last_message, "content"):
                    output = last_message.content
                else:
                    output = str(last_message)
            else:
                output = "No response generated"
            
            self.logger.log_task_complete(task, output)
            
            return {
                "output": output,
                "intermediate_steps": messages[:-1] if len(messages) > 1 else [],
            }
        except Exception as e:
            self.logger.log_error(f"Failed to execute task: {task}", e)
            return {
                "output": f"Error executing task: {str(e)}",
                "intermediate_steps": [],
                "error": str(e),
            }

