"""Configuration management for the SRE agent system."""

import os
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv


# Ensure .env is loaded early as a robustness fallback in addition to pydantic's env_file
load_dotenv(dotenv_path=".env", override=False)


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # LLM Provider Configuration
    openai_api_key: str = Field(default="", description="OpenAI API key")
    openai_model: str = Field(default="gpt-4o", description="OpenAI model name")
    anthropic_api_key: str = Field(default="", description="Anthropic API key")
    anthropic_model: str = Field(
        default="claude-3-5-sonnet-20241022", description="Anthropic model name"
    )

    # LangSmith Configuration
    langchain_tracing_v2: bool = Field(default=False, description="Enable LangSmith tracing")
    langchain_api_key: str = Field(default="", description="LangSmith API key")
    langchain_project: str = Field(default="sre-agent", description="LangSmith project name")

    # Agent Configuration
    default_llm_provider: Literal["openai", "anthropic"] = Field(
        default="openai", description="Default LLM provider"
    )
    agent_temperature: float = Field(default=0.0, description="LLM temperature")
    agent_max_iterations: int = Field(default=10, description="Max agent iterations")

    # Kubernetes Configuration
    kubeconfig_path: str = Field(
        default=str(Path.home() / ".kube" / "config"), description="Kubeconfig file path"
    )
    k8s_default_namespace: str = Field(default="default", description="Default K8s namespace")

    # Cloud Provider Credentials
    aws_access_key_id: str = Field(default="", description="AWS access key")
    aws_secret_access_key: str = Field(default="", description="AWS secret key")
    aws_default_region: str = Field(default="us-east-1", description="AWS region")
    google_application_credentials: str = Field(
        default="", description="GCP service account key file"
    )
    azure_subscription_id: str = Field(default="", description="Azure subscription ID")
    azure_tenant_id: str = Field(default="", description="Azure tenant ID")
    azure_client_id: str = Field(default="", description="Azure client ID")
    azure_client_secret: str = Field(default="", description="Azure client secret")

    # Logging Configuration
    log_level: str = Field(default="INFO", description="Logging level")
    log_format: Literal["json", "text"] = Field(default="text", description="Log format")

    # MCP Configuration
    mcp_server_port: int = Field(default=8080, description="MCP server port")
    mcp_enable_tools: bool = Field(default=True, description="Enable MCP tools")

    def get_llm_config(self) -> dict:
        """Get LLM configuration, with graceful fallback to whichever provider has a key."""
        preferred = self.default_llm_provider
        if preferred == "openai" and self.openai_api_key:
            return {
                "provider": "openai",
                "api_key": self.openai_api_key,
                "model": self.openai_model,
                "temperature": self.agent_temperature,
            }
        if preferred == "anthropic" and self.anthropic_api_key:
            return {
                "provider": "anthropic",
                "api_key": self.anthropic_api_key,
                "model": self.anthropic_model,
                "temperature": self.agent_temperature,
            }

        # Fallbacks: pick whichever key is configured
        if self.openai_api_key:
            return {
                "provider": "openai",
                "api_key": self.openai_api_key,
                "model": self.openai_model,
                "temperature": self.agent_temperature,
            }
        if self.anthropic_api_key:
            return {
                "provider": "anthropic",
                "api_key": self.anthropic_api_key,
                "model": self.anthropic_model,
                "temperature": self.agent_temperature,
            }
        raise ValueError("No LLM API key configured for OpenAI or Anthropic")

    def validate_provider_credentials(self) -> bool:
        """Validate that at least one supported provider has credentials configured."""
        return bool(self.openai_api_key or self.anthropic_api_key)

    def as_env(self) -> dict[str, str]:
        """Expose selected settings as environment variables for integrations."""
        env: dict[str, str] = {}
        if self.langchain_tracing_v2 and self.langchain_api_key:
            env["LANGCHAIN_TRACING_V2"] = "true"
            env["LANGCHAIN_API_KEY"] = self.langchain_api_key
            if self.langchain_project:
                env["LANGCHAIN_PROJECT"] = self.langchain_project
        return env


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get the global settings instance."""
    return settings

