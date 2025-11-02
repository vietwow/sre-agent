# Production Deployment Guide

This guide covers deploying the SRE Multi-Agent System in production environments.

## Deployment Options

### 1. Docker Container

#### Build and Push

```bash
# Build image
docker build -t your-registry/sre-agent:latest .

# Tag with version
docker tag your-registry/sre-agent:latest your-registry/sre-agent:v0.1.0

# Push to registry
docker push your-registry/sre-agent:latest
docker push your-registry/sre-agent:v0.1.0
```

#### Run Container

```bash
docker run -d \
  --name sre-agent \
  --restart unless-stopped \
  -e OPENAI_API_KEY=${OPENAI_API_KEY} \
  -v ~/.kube:/root/.kube:ro \
  -v ~/.aws:/root/.aws:ro \
  your-registry/sre-agent:latest
```

### 2. Kubernetes Deployment

#### Create ConfigMap

```yaml
# configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: sre-agent-config
  namespace: sre-tools
data:
  AGENT_TEMPERATURE: "0.0"
  AGENT_MAX_ITERATIONS: "10"
  LOG_LEVEL: "INFO"
  DEFAULT_LLM_PROVIDER: "openai"
```

#### Create Secret

```bash
# Create secret with API keys
kubectl create secret generic sre-agent-secrets \
  --from-literal=OPENAI_API_KEY=${OPENAI_API_KEY} \
  --from-literal=LANGCHAIN_API_KEY=${LANGCHAIN_API_KEY} \
  -n sre-tools
```

#### Deployment Manifest

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: sre-agent
  namespace: sre-tools
spec:
  replicas: 1
  selector:
    matchLabels:
      app: sre-agent
  template:
    metadata:
      labels:
        app: sre-agent
    spec:
      serviceAccountName: sre-agent
      containers:
      - name: sre-agent
        image: your-registry/sre-agent:latest
        imagePullPolicy: Always
        envFrom:
        - configMapRef:
            name: sre-agent-config
        - secretRef:
            name: sre-agent-secrets
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "2000m"
        volumeMounts:
        - name: workspace
          mountPath: /app/workspace
      volumes:
      - name: workspace
        persistentVolumeClaim:
          claimName: sre-agent-workspace
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: sre-agent
  namespace: sre-tools
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: sre-agent-reader
rules:
- apiGroups: [""]
  resources: ["pods", "services", "events", "namespaces"]
  verbs: ["get", "list", "watch"]
- apiGroups: ["apps"]
  resources: ["deployments", "replicasets"]
  verbs: ["get", "list", "watch"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: sre-agent-reader-binding
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: sre-agent-reader
subjects:
- kind: ServiceAccount
  name: sre-agent
  namespace: sre-tools
```

#### Deploy

```bash
kubectl apply -f configmap.yaml
kubectl apply -f deployment.yaml
```

### 3. AWS ECS/Fargate

#### Task Definition

```json
{
  "family": "sre-agent",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "containerDefinitions": [
    {
      "name": "sre-agent",
      "image": "your-registry/sre-agent:latest",
      "essential": true,
      "environment": [
        {"name": "AGENT_TEMPERATURE", "value": "0.0"},
        {"name": "LOG_LEVEL", "value": "INFO"}
      ],
      "secrets": [
        {
          "name": "OPENAI_API_KEY",
          "valueFrom": "arn:aws:secretsmanager:region:account:secret:sre-agent/openai-key"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/sre-agent",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ],
  "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::account:role/sre-agent-task-role"
}
```

### 4. Serverless (Lambda)

For event-driven execution:

```python
# lambda_handler.py
import json
from src.workflows.supervisor import run_sre_workflow

def lambda_handler(event, context):
    """AWS Lambda handler for SRE agent."""
    
    task = event.get('task', '')
    
    if not task:
        return {
            'statusCode': 400,
            'body': json.dumps({'error': 'No task provided'})
        }
    
    try:
        result = run_sre_workflow(task)
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'response': result['final_response'],
                'iterations': result.get('iteration', 0)
            })
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
```

## Configuration Management

### Environment Variables

#### Required
- `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`
- `DEFAULT_LLM_PROVIDER`

#### Optional but Recommended
- `LANGCHAIN_TRACING_V2=true`
- `LANGCHAIN_API_KEY`
- `AWS_ACCESS_KEY_ID` (if using AWS features)
- `GOOGLE_APPLICATION_CREDENTIALS` (if using GCP)
- `KUBECONFIG_PATH` (if running outside K8s)

### Secrets Management

#### AWS Secrets Manager

```bash
aws secretsmanager create-secret \
  --name sre-agent/openai-key \
  --secret-string "${OPENAI_API_KEY}"
```

#### GCP Secret Manager

```bash
echo -n "${OPENAI_API_KEY}" | \
  gcloud secrets create sre-agent-openai-key \
    --data-file=- \
    --replication-policy="automatic"
```

#### Azure Key Vault

```bash
az keyvault secret set \
  --vault-name your-keyvault \
  --name sre-agent-openai-key \
  --value "${OPENAI_API_KEY}"
```

#### Kubernetes Secrets

```bash
kubectl create secret generic sre-agent-secrets \
  --from-literal=OPENAI_API_KEY=${OPENAI_API_KEY} \
  -n sre-tools
```

## Monitoring & Observability

### LangSmith Integration

```bash
# Enable tracing
export LANGCHAIN_TRACING_V2=true
export LANGCHAIN_API_KEY=your_langsmith_key
export LANGCHAIN_PROJECT=sre-agent-prod
```

### Metrics

Expose Prometheus metrics:

```python
# Add to src/utils/metrics.py
from prometheus_client import Counter, Histogram, start_http_server

agent_invocations = Counter('sre_agent_invocations_total', 'Total agent invocations', ['agent_type'])
task_duration = Histogram('sre_task_duration_seconds', 'Task execution duration')
task_success = Counter('sre_task_success_total', 'Successful tasks')
task_errors = Counter('sre_task_errors_total', 'Failed tasks', ['error_type'])

# Start metrics server
start_http_server(9090)
```

### Logging

```yaml
# Log aggregation (e.g., Fluent Bit config)
[OUTPUT]
    Name  cloudwatch
    Match *
    region us-east-1
    log_group_name /sre-agent/logs
    log_stream_prefix agent-
    auto_create_group On
```

## Security Hardening

### 1. Network Policies (Kubernetes)

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: sre-agent-netpol
  namespace: sre-tools
spec:
  podSelector:
    matchLabels:
      app: sre-agent
  policyTypes:
  - Egress
  egress:
  - to:
    - namespaceSelector: {}
    ports:
    - protocol: TCP
      port: 443  # HTTPS
    - protocol: TCP
      port: 6443  # K8s API
```

### 2. RBAC (Kubernetes)

Use least-privilege service accounts:

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: sre-agent-limited
  namespace: production
rules:
- apiGroups: [""]
  resources: ["pods", "pods/log"]
  verbs: ["get", "list"]  # Read-only
```

### 3. IAM Policies (AWS)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ec2:DescribeInstances",
        "cloudwatch:GetMetricStatistics",
        "logs:GetLogEvents"
      ],
      "Resource": "*"
    }
  ]
}
```

### 4. Container Security

```dockerfile
# Use non-root user
USER sre-agent

# Read-only root filesystem
VOLUME ["/tmp", "/app/workspace"]

# Drop capabilities
RUN setcap cap_net_bind_service=+ep /usr/local/bin/python
```

## High Availability

### Multiple Replicas

```yaml
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 1
      maxSurge: 1
```

### Health Checks

```yaml
livenessProbe:
  exec:
    command:
    - python
    - -c
    - "import src; print('OK')"
  initialDelaySeconds: 30
  periodSeconds: 10

readinessProbe:
  exec:
    command:
    - python
    - -m
    - src.main
    - validate
  initialDelaySeconds: 10
  periodSeconds: 5
```

### Auto-scaling

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: sre-agent-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: sre-agent
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

## Cost Optimization

### LLM API Costs

1. **Use caching** for repeated queries
2. **Set temperature=0** for deterministic outputs
3. **Implement rate limiting**
4. **Monitor token usage** via LangSmith
5. **Use cheaper models** for simple tasks

### Infrastructure Costs

1. **Right-size containers** (don't over-provision)
2. **Use spot instances** where appropriate
3. **Implement auto-scaling**
4. **Enable cluster auto-scaler**

## Backup & Disaster Recovery

### State Backup

```bash
# Backup configuration
kubectl get configmap sre-agent-config -o yaml > backup/config.yaml
kubectl get secret sre-agent-secrets -o yaml > backup/secrets.yaml

# Backup PVCs
kubectl get pvc sre-agent-workspace -o yaml > backup/pvc.yaml
```

### Recovery Procedures

```bash
# Restore from backup
kubectl apply -f backup/config.yaml
kubectl apply -f backup/secrets.yaml
kubectl apply -f deployment.yaml
```

## Troubleshooting Production Issues

### View Logs

```bash
# Kubernetes
kubectl logs -f deployment/sre-agent -n sre-tools

# Docker
docker logs -f sre-agent

# AWS CloudWatch
aws logs tail /ecs/sre-agent --follow
```

### Debug Container

```bash
# Get shell in running container
kubectl exec -it deployment/sre-agent -n sre-tools -- /bin/bash

# Run validation
python -m src.main validate
```

### Check Resource Usage

```bash
kubectl top pod -n sre-tools
kubectl describe pod <pod-name> -n sre-tools
```

## Performance Tuning

### Concurrent Requests

```python
# Use async for better throughput
import asyncio

async def handle_multiple_tasks(tasks):
    results = await asyncio.gather(*[
        run_sre_workflow_async(task) for task in tasks
    ])
    return results
```

### Caching

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def cached_llm_call(prompt: str):
    # Cache LLM responses
    pass
```

### Resource Limits

```yaml
resources:
  requests:
    memory: "512Mi"
    cpu: "500m"
  limits:
    memory: "2Gi"  # Prevent OOM
    cpu: "2000m"   # Prevent CPU throttling
```

## Compliance & Audit

### Audit Logging

```python
import logging

audit_logger = logging.getLogger('audit')
audit_logger.info(
    'task_executed',
    extra={
        'user': user_id,
        'task': task,
        'timestamp': datetime.utcnow(),
        'result': 'success'
    }
)
```

### Data Retention

- Log retention: 30 days
- Metrics retention: 90 days
- Audit logs: 1 year

## Support & Maintenance

### Regular Updates

```bash
# Update dependencies
pip list --outdated
pip install -U package-name

# Rebuild container
docker build -t sre-agent:latest .

# Rolling update
kubectl set image deployment/sre-agent sre-agent=sre-agent:latest
```

### Health Monitoring

- Set up alerts for errors
- Monitor API quota usage
- Track response times
- Review agent routing accuracy

---

For questions or issues, consult:
- [README.md](README.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

