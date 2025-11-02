"""Kubernetes-specific tools for the K8s agent."""

import os
from typing import Any

from kubernetes import client, config
from kubernetes.client.exceptions import ApiException
from langchain.tools import tool

from ..utils.config import get_settings
from ..utils.logger import setup_logger

logger = setup_logger("k8s_tools")
settings = get_settings()


def _get_k8s_client() -> tuple[client.CoreV1Api, client.AppsV1Api, client.EventsV1Api]:
    """Initialize and return Kubernetes API clients."""
    try:
        # Try to load in-cluster config first
        config.load_incluster_config()
    except config.ConfigException:
        # Fall back to kubeconfig
        kubeconfig_path = os.path.expanduser(settings.kubeconfig_path)
        config.load_kube_config(config_file=kubeconfig_path)

    return (
        client.CoreV1Api(),
        client.AppsV1Api(),
        client.EventsV1Api(),
    )


@tool
def get_pod_status(namespace: str, pod_name: str | None = None) -> str:
    """
    Get the status of a specific pod or all pods in a namespace.

    Args:
        namespace: Kubernetes namespace
        pod_name: Optional specific pod name. If None, lists all pods.

    Returns:
        Pod status information as a formatted string
    """
    try:
        core_v1, _, _ = _get_k8s_client()

        if pod_name:
            pod = core_v1.read_namespaced_pod(name=pod_name, namespace=namespace)
            return _format_pod_info(pod)
        else:
            pods = core_v1.list_namespaced_pod(namespace=namespace)
            return "\n".join([_format_pod_info(pod) for pod in pods.items])

    except ApiException as e:
        logger.error(f"K8s API error: {e}")
        return f"Error getting pod status: {e.reason}"
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        return f"Error: {str(e)}"


@tool
def list_nodes() -> str:
    """
    List Kubernetes nodes with status and version.

    Returns:
        Node details (name, status, roles/labels, kubelet version)
    """
    try:
        core_v1, _, _ = _get_k8s_client()
        nodes = core_v1.list_node()
        if not nodes.items:
            return "No nodes found."

        results: list[str] = []
        for node in nodes.items:
            name = node.metadata.name
            # Determine Ready condition
            conditions = {c.type: c.status for c in (node.status.conditions or [])}
            ready = conditions.get("Ready", "Unknown")
            version = node.status.node_info.kubelet_version if node.status and node.status.node_info else "unknown"
            roles = node.metadata.labels.get("kubernetes.io/role") or \
                    node.metadata.labels.get("node-role.kubernetes.io/control-plane") or \
                    node.metadata.labels.get("node-role.kubernetes.io/master") or \
                    ",".join([k.split("/")[-1] for k,v in (node.metadata.labels or {}).items() if k.startswith("node-role.kubernetes.io/")]) or "<none>"
            results.append(f"{name}\tReady={ready}\tRoles={roles}\tVersion={version}")

        return "\n".join(results)
    except ApiException as e:
        return f"Error listing nodes: {e.reason}"
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        return f"Error: {str(e)}"


@tool
def get_pod_logs(namespace: str, pod_name: str, container: str | None = None, tail_lines: int = 100) -> str:
    """
    Get logs from a Kubernetes pod.

    Args:
        namespace: Kubernetes namespace
        pod_name: Pod name
        container: Optional container name (required for multi-container pods)
        tail_lines: Number of log lines to retrieve

    Returns:
        Pod logs as a string
    """
    try:
        core_v1, _, _ = _get_k8s_client()

        logs = core_v1.read_namespaced_pod_log(
            name=pod_name,
            namespace=namespace,
            container=container,
            tail_lines=tail_lines,
        )
        return logs

    except ApiException as e:
        return f"Error getting pod logs: {e.reason}"
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def get_pod_events(namespace: str, pod_name: str | None = None) -> str:
    """
    Get events for a pod or namespace.

    Args:
        namespace: Kubernetes namespace
        pod_name: Optional pod name to filter events

    Returns:
        Events as a formatted string
    """
    try:
        _, _, events_v1 = _get_k8s_client()

        if pod_name:
            field_selector = f"involvedObject.name={pod_name}"
            events = events_v1.list_namespaced_event(
                namespace=namespace, field_selector=field_selector
            )
        else:
            events = events_v1.list_namespaced_event(namespace=namespace)

        if not events.items:
            return "No events found."

        return "\n".join([_format_event(event) for event in events.items])

    except ApiException as e:
        return f"Error getting events: {e.reason}"
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def describe_deployment(namespace: str, deployment_name: str) -> str:
    """
    Get detailed information about a deployment.

    Args:
        namespace: Kubernetes namespace
        deployment_name: Deployment name

    Returns:
        Deployment details as a formatted string
    """
    try:
        _, apps_v1, _ = _get_k8s_client()

        deployment = apps_v1.read_namespaced_deployment(
            name=deployment_name, namespace=namespace
        )

        info = [
            f"Name: {deployment.metadata.name}",
            f"Namespace: {deployment.metadata.namespace}",
            f"Replicas: {deployment.spec.replicas}",
            f"Available Replicas: {deployment.status.available_replicas}",
            f"Ready Replicas: {deployment.status.ready_replicas}",
            f"Updated Replicas: {deployment.status.updated_replicas}",
            f"Strategy: {deployment.spec.strategy.type}",
        ]

        if deployment.status.conditions:
            info.append("\nConditions:")
            for condition in deployment.status.conditions:
                info.append(f"  - {condition.type}: {condition.status} ({condition.reason})")

        return "\n".join(info)

    except ApiException as e:
        return f"Error describing deployment: {e.reason}"
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def get_service_info(namespace: str, service_name: str) -> str:
    """
    Get information about a Kubernetes service.

    Args:
        namespace: Kubernetes namespace
        service_name: Service name

    Returns:
        Service details as a formatted string
    """
    try:
        core_v1, _, _ = _get_k8s_client()

        service = core_v1.read_namespaced_service(name=service_name, namespace=namespace)

        info = [
            f"Name: {service.metadata.name}",
            f"Namespace: {service.metadata.namespace}",
            f"Type: {service.spec.type}",
            f"Cluster IP: {service.spec.cluster_ip}",
        ]

        if service.spec.ports:
            info.append("\nPorts:")
            for port in service.spec.ports:
                info.append(
                    f"  - {port.name or 'unnamed'}: {port.port}/{port.protocol} -> {port.target_port}"
                )

        if service.spec.selector:
            info.append(f"\nSelector: {service.spec.selector}")

        return "\n".join(info)

    except ApiException as e:
        return f"Error getting service info: {e.reason}"
    except Exception as e:
        return f"Error: {str(e)}"


def _format_pod_info(pod: Any) -> str:
    """Format pod information as a string."""
    status = pod.status.phase
    container_statuses = []

    if pod.status.container_statuses:
        for cs in pod.status.container_statuses:
            state = "Running" if cs.state.running else "Not Running"
            restart_count = cs.restart_count
            container_statuses.append(f"{cs.name}: {state} (restarts: {restart_count})")

    return (
        f"Pod: {pod.metadata.name}\n"
        f"  Namespace: {pod.metadata.namespace}\n"
        f"  Status: {status}\n"
        f"  Node: {pod.spec.node_name}\n"
        f"  Containers: {', '.join(container_statuses)}\n"
    )


def _format_event(event: Any) -> str:
    """Format event information as a string."""
    # EventsV1 uses series/metadata; last_timestamp may be None on v1 events
    ts = getattr(event, "event_time", None) or getattr(event, "last_timestamp", None)
    tstr = str(ts) if ts else "unknown-time"
    etype = getattr(event, "type", "N/A")
    reason = getattr(event, "reason", "N/A")
    message = getattr(event, "note", None) or getattr(event, "message", "")
    return (
        f"[{tstr}] {etype}: {reason}\n"
        f"  Message: {message}\n"
    )


# Export all tools
k8s_tools = [
    get_pod_status,
    get_pod_logs,
    get_pod_events,
    describe_deployment,
    get_service_info,
    list_nodes,
]

