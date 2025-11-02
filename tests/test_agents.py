"""Tests for agent implementations."""

import pytest
from unittest.mock import Mock, patch

from src.agents.kubernetes import KubernetesAgent
from src.agents.linux import LinuxAgent
from src.agents.cloud import CloudAgent
from src.agents.iac import IaCAgent


class TestAgents:
    """Test suite for specialized agents."""

    @pytest.fixture
    def mock_llm(self):
        """Create a mock LLM for testing."""
        llm = Mock()
        llm.invoke = Mock(return_value=Mock(content="Test response"))
        return llm

    def test_kubernetes_agent_initialization(self, mock_llm):
        """Test Kubernetes agent can be initialized."""
        agent = KubernetesAgent(llm=mock_llm)
        assert agent.name == "kubernetes_agent"
        assert len(agent.tools) > 0

    def test_linux_agent_initialization(self, mock_llm):
        """Test Linux agent can be initialized."""
        agent = LinuxAgent(llm=mock_llm)
        assert agent.name == "linux_agent"
        assert len(agent.tools) > 0

    def test_cloud_agent_initialization(self, mock_llm):
        """Test Cloud agent can be initialized."""
        agent = CloudAgent(llm=mock_llm)
        assert agent.name == "cloud_agent"
        assert len(agent.tools) > 0

    def test_iac_agent_initialization(self, mock_llm):
        """Test IaC agent can be initialized."""
        agent = IaCAgent(llm=mock_llm)
        assert agent.name == "iac_agent"
        assert len(agent.tools) > 0

    def test_agent_system_prompts(self, mock_llm):
        """Test that all agents have system prompts."""
        agents = [
            KubernetesAgent(llm=mock_llm),
            LinuxAgent(llm=mock_llm),
            CloudAgent(llm=mock_llm),
            IaCAgent(llm=mock_llm),
        ]

        for agent in agents:
            prompt = agent._get_system_prompt()
            assert isinstance(prompt, str)
            assert len(prompt) > 0

