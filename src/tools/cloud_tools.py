"""Cloud infrastructure tools for AWS, GCP, and Azure."""

from typing import Any

from langchain.tools import tool

from ..utils.config import get_settings
from ..utils.logger import setup_logger

logger = setup_logger("cloud_tools")
settings = get_settings()


@tool
def list_aws_ec2_instances(region: str | None = None) -> str:
    """
    List EC2 instances in AWS.

    Args:
        region: AWS region (defaults to configured region)

    Returns:
        List of EC2 instances with their status
    """
    try:
        import boto3

        aws_region = region or settings.aws_default_region
        ec2 = boto3.client("ec2", region_name=aws_region)

        response = ec2.describe_instances()

        instances = []
        for reservation in response["Reservations"]:
            for instance in reservation["Instances"]:
                instances.append(
                    f"ID: {instance['InstanceId']}, "
                    f"Type: {instance['InstanceType']}, "
                    f"State: {instance['State']['Name']}, "
                    f"IP: {instance.get('PrivateIpAddress', 'N/A')}"
                )

        if not instances:
            return "No EC2 instances found."

        return "\n".join(instances)

    except ImportError:
        return "boto3 not installed. Install with: pip install boto3"
    except Exception as e:
        logger.error(f"Error listing EC2 instances: {e}", exc_info=True)
        return f"Error: {str(e)}"


@tool
def get_aws_cloudwatch_metrics(
    namespace: str, metric_name: str, resource_id: str, period: int = 300
) -> str:
    """
    Get CloudWatch metrics for an AWS resource.

    Args:
        namespace: CloudWatch namespace (e.g., 'AWS/EC2')
        metric_name: Metric name (e.g., 'CPUUtilization')
        resource_id: Resource identifier
        period: Time period in seconds

    Returns:
        Metric statistics
    """
    try:
        import boto3
        from datetime import datetime, timedelta

        cloudwatch = boto3.client("cloudwatch", region_name=settings.aws_default_region)

        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=1)

        response = cloudwatch.get_metric_statistics(
            Namespace=namespace,
            MetricName=metric_name,
            Dimensions=[{"Name": "InstanceId", "Value": resource_id}],
            StartTime=start_time,
            EndTime=end_time,
            Period=period,
            Statistics=["Average", "Maximum", "Minimum"],
        )

        if not response["Datapoints"]:
            return "No metrics data available."

        # Sort by timestamp
        datapoints = sorted(response["Datapoints"], key=lambda x: x["Timestamp"])

        results = []
        for dp in datapoints[-10:]:  # Last 10 data points
            results.append(
                f"{dp['Timestamp']}: Avg={dp.get('Average', 'N/A'):.2f}, "
                f"Max={dp.get('Maximum', 'N/A'):.2f}, "
                f"Min={dp.get('Minimum', 'N/A'):.2f}"
            )

        return "\n".join(results)

    except ImportError:
        return "boto3 not installed. Install with: pip install boto3"
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def list_gcp_compute_instances(project_id: str, zone: str | None = None) -> str:
    """
    List Google Cloud Compute Engine instances.

    Args:
        project_id: GCP project ID
        zone: Optional zone filter

    Returns:
        List of GCE instances
    """
    try:
        from google.cloud import compute_v1

        instance_client = compute_v1.InstancesClient()
        results: list[str] = []

        if zone:
            request = compute_v1.ListInstancesRequest(project=project_id, zone=zone)
            response = instance_client.list(request=request)
            for instance in response:
                results.append(
                    f"Zone: {zone}, Name: {instance.name}, Status: {instance.status}, Type: {instance.machine_type}"
                )
        else:
            # Aggregated listing across all zones
            agg_request = compute_v1.AggregatedListInstancesRequest(project=project_id)
            agg = instance_client.aggregated_list(request=agg_request)
            for zone_name, scoped_list in agg:
                if not scoped_list.instances:
                    continue
                for instance in scoped_list.instances:
                    results.append(
                        f"Zone: {zone_name.split('/')[-1]}, Name: {instance.name}, Status: {instance.status}, Type: {instance.machine_type}"
                    )

        return "\n".join(results) if results else "No instances found."

    except ImportError:
        return "google-cloud-compute not installed. Install with: pip install google-cloud-compute"
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def list_azure_vms(resource_group: str) -> str:
    """
    List Azure virtual machines in a resource group.

    Args:
        resource_group: Azure resource group name

    Returns:
        List of Azure VMs
    """
    try:
        from azure.identity import DefaultAzureCredential
        from azure.mgmt.compute import ComputeManagementClient

        credential = DefaultAzureCredential()
        compute_client = ComputeManagementClient(
            credential, settings.azure_subscription_id
        )

        vms = compute_client.virtual_machines.list(resource_group)

        results = []
        for vm in vms:
            results.append(
                f"Name: {vm.name}, "
                f"Location: {vm.location}, "
                f"Size: {vm.hardware_profile.vm_size}"
            )

        return "\n".join(results) if results else "No VMs found."

    except ImportError:
        return "azure-mgmt-compute not installed. Install with: pip install azure-mgmt-compute azure-identity"
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def check_aws_service_health(service_name: str | None = None) -> str:
    """
    Check AWS service health status.

    Args:
        service_name: Optional specific service to check

    Returns:
        Service health information
    """
    try:
        import boto3

        health = boto3.client("health", region_name="us-east-1")  # Health is global

        # Get recent events
        response = health.describe_events(
            filter={
                "eventStatusCodes": ["open", "upcoming"],
            },
            maxResults=10,
        )

        events = response.get("events", [])

        if not events:
            return "No current AWS service health issues."

        results = []
        for event in events:
            results.append(
                f"Service: {event.get('service', 'N/A')}, "
                f"Status: {event.get('eventTypeCode', 'N/A')}, "
                f"Region: {event.get('region', 'Global')}"
            )

        return "\n".join(results)

    except ImportError:
        return "boto3 not installed. Install with: pip install boto3"
    except Exception as e:
        return f"Error: {str(e)}"


# Export all tools
cloud_tools = [
    list_aws_ec2_instances,
    get_aws_cloudwatch_metrics,
    list_gcp_compute_instances,
    list_azure_vms,
    check_aws_service_health,
]

