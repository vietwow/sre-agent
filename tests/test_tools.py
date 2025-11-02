"""Tests for tool implementations."""

import pytest
from unittest.mock import Mock, patch, MagicMock

from src.tools.k8s_tools import k8s_tools
from src.tools.linux_tools import linux_tools
from src.tools.cloud_tools import cloud_tools
from src.tools.iac_tools import iac_tools


class TestTools:
    """Test suite for agent tools."""

    def test_k8s_tools_exist(self):
        """Test that Kubernetes tools are defined."""
        assert len(k8s_tools) > 0
        tool_names = [tool.name for tool in k8s_tools]
        assert "get_pod_status" in tool_names
        assert "get_pod_logs" in tool_names

    def test_linux_tools_exist(self):
        """Test that Linux tools are defined."""
        assert len(linux_tools) > 0
        tool_names = [tool.name for tool in linux_tools]
        assert "check_cpu_usage" in tool_names
        assert "check_memory_usage" in tool_names

    def test_cloud_tools_exist(self):
        """Test that cloud tools are defined."""
        assert len(cloud_tools) > 0
        tool_names = [tool.name for tool in cloud_tools]
        assert "list_aws_ec2_instances" in tool_names

    def test_iac_tools_exist(self):
        """Test that IaC tools are defined."""
        assert len(iac_tools) > 0
        tool_names = [tool.name for tool in iac_tools]
        assert "terraform_validate" in tool_names
        assert "terraform_plan" in tool_names

    @patch("subprocess.run")
    def test_linux_command_execution(self, mock_run):
        """Test Linux tools can execute commands."""
        from src.tools.linux_tools import check_memory_usage

        # Mock subprocess result
        mock_run.return_value = Mock(
            returncode=0,
            stdout="              total        used        free\nMem:           16Gi       8Gi       8Gi",
            stderr="",
        )

        result = check_memory_usage.invoke({})
        assert "total" in result
        mock_run.assert_called_once()

