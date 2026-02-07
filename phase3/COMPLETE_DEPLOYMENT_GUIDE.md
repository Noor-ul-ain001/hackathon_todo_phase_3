# Complete Todo Chatbot Deployment Guide

This guide provides step-by-step instructions for deploying the Todo Chatbot application with event-driven architecture using Kafka and Dapr on Minikube.

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Prerequisites](#prerequisites)
3. [Installation Steps](#installation-steps)
4. [Deployment](#deployment)
5. [Verification](#verification)
6. [Troubleshooting](#troubleshooting)
7. [Cleanup](#cleanup)

## Architecture Overview

The Todo Chatbot application consists of the following components:

### Core Services
- **Frontend**: Next.js web application
- **Backend**: FastAPI REST API with MCP integration
- **Database**: PostgreSQL for data persistence
- **MCP Server**: Model Context Protocol server for AI operations

### Event-Driven Services
- **Notification Service**: Handles task notifications and reminders
- **Audit Service**: Maintains audit trail for all operations
- **Recurring Task Service**: (Future) Manages recurring tasks

### Infrastructure
- **Kafka**: Event streaming platform (via Strimzi)
- **Dapr**: Distributed application runtime
- **Kubernetes**: Container orchestration (via Minikube)

### Event Flow
```
User Action → Backend → MCP Tools → Database
                ↓
         Kafka Events (via Dapr)
                ↓
    ┌───────────┼───────────┐
    ↓           ↓           ↓
Notification  Audit    WebSocket
 Service    Service    Service
```

## Prerequisites

### Required Software

1. **Docker Desktop**
   - Download: https://www.docker.com/products/docker-desktop
   - Ensure Docker is running

2. **Minikube**
   - Version: v1.30.0 or later
   - Windows: `winget install Kubernetes.minikube`
   - macOS: `brew install minikube`
   - Linux: See https://minikube.sigs.k8s.io/docs/start/

3. **kubectl**
   - Usually installed with Minikube
   - Verify: `kubectl version --client`

4. **Helm**
   - Version: 3.x or later
   - Windows: `winget install Helm.Helm`
   - macOS: `brew install helm`
   - Linux: See https://helm.sh/docs/intro/install/

### System Requirements
- **RAM**: 8GB minimum (16GB recommended)
- **CPU**: 4+ cores
- **Disk**: 20GB free space

## Installation Steps

### Step 1: Start Minikube

Start Minikube with adequate resources:

```powershell
# Windows PowerShell
minikube start --cpus=4 --memory=8192 --disk-size=20g

# Verify Minikube is running
minikube status
```

Expected output:
```
minikube
type: Control Plane
host: Running
kubelet: Running
apiserver: Running
kubeconfig: Configured
```

### Step 2: Install Prerequisites

The application requires Kafka and Dapr to be installed before deployment.

#### Option A: Automated Installation (Recommended)

**Windows:**
```powershell
.\install-prerequisites.ps1
```

**Linux/macOS:**
```bash
chmod +x install-prerequisites.sh
./install-prerequisites.sh
```

The script will:
1. Install Strimzi Kafka Operator
2. Deploy Kafka cluster
3. Create Kafka topics
4. Install Dapr on Kubernetes

#### Option B: Manual Installation

##### 1. Install Strimzi Kafka Operator

```bash
# Create kafka namespace
kubectl create namespace kafka

# Install Strimzi operator
kubectl create -f 'https://strimzi.io/install/latest?namespace=kafka' -n kafka

# Wait for operator to be ready
kubectl wait --for=condition=Ready pod -l name=strimzi-cluster-operator -n kafka --timeout=300s
```

##### 2. Deploy Kafka Cluster

```bash
# Deploy Kafka cluster
kubectl apply -f kafka-cluster.yaml -n kafka

# Wait for Kafka to be ready (may take 5-10 minutes)
kubectl wait kafka/todo-kafka-cluster --for=condition=Ready --timeout=600s -n kafka
```

##### 3. Create Kafka Topics

```bash
# Create topics
kubectl apply -f kafka-topics.yaml -n kafka

# Verify topics
kubectl get kafkatopics -n kafka
```

Expected topics:
- `task-events`: Task CRUD operations
- `reminders`: Scheduled reminders
- `task-updates`: Real-time updates
- `audit-log`: Audit trail

##### 4. Install Dapr

```bash
# Install Dapr CLI (if not already installed)
# Windows PowerShell:
powershell -Command "iwr -useb https://raw.githubusercontent.com/dapr/cli/master/install/install.ps1 | iex"

# Linux/macOS:
wget -q https://raw.githubusercontent.com/dapr/cli/master/install/install.sh -O - | /bin/bash

# Initialize Dapr on Kubernetes
dapr init --kubernetes --wait

# Verify Dapr installation
kubectl get pods -n dapr-system
```

Expected pods:
- `dapr-operator`
- `dapr-placement-server`
- `dapr-sidecar-injector`
- `dapr-sentry`

### Step 3: Verify Infrastructure

```bash
# Check Kafka pods
kubectl get pods -n kafka

# Check Dapr pods
kubectl get pods -n dapr-system

# Check Kafka topics
kubectl get kafkatopics -n kafka
```

All pods should be in `Running` status.

## Deployment

### Step 1: Build and Deploy Application

#### Option A: Automated Deployment (Recommended)

**Windows:**
```powershell
.\deploy.ps1
```

**Linux/macOS:**
```bash
chmod +x deploy.sh
./deploy.sh
```

The script will:
1. Configure Docker to use Minikube's daemon
2. Build all Docker images (backend, frontend, MCP server, notification service, audit service)
3. Deploy application using Helm
4. Display access URLs

#### Option B: Manual Deployment

##### 1. Configure Docker Environment

```powershell
# Windows PowerShell
minikube docker-env | Invoke-Expression

# Linux/macOS
eval $(minikube docker-env)
```

##### 2. Build Docker Images

```bash
# Build backend
docker build -t todo-backend:latest ./backend

# Build frontend
docker build -t todo-frontend:latest ./frontend

# Build MCP server
docker build -t todo-mcp-server:latest ./mcp-server

# Build notification service
docker build -t todo-notification-service:latest ./notification-service

# Build audit service
docker build -t todo-audit-service:latest ./audit-service

# Verify images
docker images | grep todo-
```

##### 3. Deploy with Helm

```bash
# Get Minikube IP
MINIKUBE_IP=$(minikube ip)

# Deploy application
cd helm/todo-chatbot
helm install todo-chatbot . \
  --set frontend.env.NEXT_PUBLIC_API_URL="http://${MINIKUBE_IP}:30800" \
  --wait --timeout=10m
```

### Step 2: Wait for Pods to Start

```bash
# Watch pod status
kubectl get pods -w

# Expected pods:
# - todo-chatbot-backend (with dapr sidecar)
# - todo-chatbot-frontend
# - todo-chatbot-database
# - todo-chatbot-mcp-server
# - todo-chatbot-notification (with dapr sidecar)
# - todo-chatbot-audit (with dapr sidecar)
```

All pods should reach `Running` status. Pods with Dapr sidecars will show `2/2` containers ready.

## Verification

### Check Pod Status

```bash
kubectl get pods
```

Expected output:
```
NAME                                        READY   STATUS    RESTARTS   AGE
todo-chatbot-audit-xxx                      2/2     Running   0          2m
todo-chatbot-backend-xxx                    2/2     Running   0          2m
todo-chatbot-database-xxx                   1/1     Running   0          2m
todo-chatbot-frontend-xxx                   1/1     Running   0          2m
todo-chatbot-mcp-server-xxx                 1/1     Running   0          2m
todo-chatbot-notification-xxx               2/2     Running   0          2m
```

### Check Services

```bash
kubectl get svc
```

Expected services:
- `todo-chatbot-backend` (NodePort 30800)
- `todo-chatbot-frontend` (NodePort 30300)
- `todo-chatbot-database` (ClusterIP)
- `todo-chatbot-mcp-server` (ClusterIP)
- `todo-chatbot-notification` (ClusterIP)
- `todo-chatbot-audit` (ClusterIP)

### Check Dapr Components

```bash
kubectl get components
```

Expected components:
- `kafka-pubsub`: Kafka pub/sub integration
- `statestore`: PostgreSQL state store
- `kubernetes-secrets`: Secret management
- `reminder-scheduler`: Job scheduler

### Access Application

Get your Minikube IP:
```bash
minikube ip
```

Access URLs:
- **Frontend**: `http://<minikube-ip>:30300`
- **Backend API**: `http://<minikube-ip>:30800`
- **API Documentation**: `http://<minikube-ip>:30800/docs`

### Test Event Flow

1. **Create a task** via the frontend
2. **Check audit logs**:
   ```bash
   kubectl logs -l app=audit -c audit
   ```
   You should see audit entries for the task creation.

3. **Check notification service**:
   ```bash
   kubectl logs -l app=notification -c notification
   ```
   You should see notification processing logs.

4. **Check Kafka topics**:
   ```bash
   # Get a Kafka pod
   KAFKA_POD=$(kubectl get pods -n kafka -l strimzi.io/name=todo-kafka-cluster-kafka -o jsonpath='{.items[0].metadata.name}')

   # Check task-events topic
   kubectl exec -n kafka $KAFKA_POD -- bin/kafka-console-consumer.sh \
     --bootstrap-server localhost:9092 \
     --topic task-events \
     --from-beginning \
     --max-messages 5
   ```

## Troubleshooting

### Pods Not Starting

**Issue**: Pods show `ImagePullBackOff` or `ErrImagePull`

**Solution**:
```bash
# Ensure Docker is using Minikube's daemon
minikube docker-env | Invoke-Expression  # Windows
eval $(minikube docker-env)  # Linux/macOS

# Rebuild images
docker build -t todo-backend:latest ./backend
docker build -t todo-frontend:latest ./frontend
# ... rebuild other images

# Restart deployments
kubectl rollout restart deployment/todo-chatbot-backend
kubectl rollout restart deployment/todo-chatbot-frontend
kubectl rollout restart deployment/todo-chatbot-notification
kubectl rollout restart deployment/todo-chatbot-audit
```

### Dapr Sidecars Not Injecting

**Issue**: Pods show `1/1` instead of `2/2` for services that should have Dapr sidecars

**Solution**:
```bash
# Verify Dapr is installed
dapr status -k

# Check Dapr annotations in deployment
kubectl describe pod <pod-name>

# Reinstall Dapr if needed
dapr uninstall --kubernetes
dapr init --kubernetes --wait
```

### Kafka Connection Issues

**Issue**: Services cannot connect to Kafka

**Solution**:
```bash
# Check Kafka is running
kubectl get pods -n kafka

# Check Kafka service
kubectl get svc -n kafka

# Verify Kafka bootstrap address
kubectl get svc todo-kafka-cluster-kafka-bootstrap -n kafka

# Test connection from backend pod
kubectl exec -it <backend-pod-name> -c todo-chatbot-backend -- \
  curl -v telnet://todo-kafka-cluster-kafka-bootstrap.kafka.svc.cluster.local:9092
```

### Database Connection Issues

**Issue**: Backend cannot connect to database

**Solution**:
```bash
# Check database pod
kubectl get pods -l app=database

# Check database logs
kubectl logs -l app=database

# Test connection from backend
kubectl exec -it <backend-pod-name> -c todo-chatbot-backend -- \
  python -c "import psycopg2; psycopg2.connect('postgresql://todo_user:todo_password@todo-chatbot-database:5432/todo_db')"
```

### View Logs

```bash
# Backend logs
kubectl logs -l app=backend -c todo-chatbot-backend --tail=100 -f

# Frontend logs
kubectl logs -l app=frontend --tail=100 -f

# Notification service logs
kubectl logs -l app=notification -c notification --tail=100 -f

# Audit service logs
kubectl logs -l app=audit -c audit --tail=100 -f

# Dapr sidecar logs
kubectl logs -l app=backend -c daprd --tail=100 -f
```

## Cleanup

### Uninstall Application

```bash
# Uninstall Helm release
helm uninstall todo-chatbot

# Verify pods are terminated
kubectl get pods
```

### Remove Infrastructure

```bash
# Remove Kafka topics
kubectl delete -f kafka-topics.yaml -n kafka

# Remove Kafka cluster
kubectl delete -f kafka-cluster.yaml -n kafka

# Remove Strimzi operator
kubectl delete -f 'https://strimzi.io/install/latest?namespace=kafka' -n kafka

# Remove kafka namespace
kubectl delete namespace kafka

# Uninstall Dapr
dapr uninstall --kubernetes
```

### Stop/Delete Minikube

```bash
# Stop Minikube (preserves data)
minikube stop

# Delete Minikube (removes all data)
minikube delete
```

## Advanced Configuration

### Scaling Services

```bash
# Scale backend
kubectl scale deployment/todo-chatbot-backend --replicas=3

# Scale notification service
kubectl scale deployment/todo-chatbot-notification --replicas=2
```

### Enable Auto-scaling

Edit `helm/todo-chatbot/values.yaml`:

```yaml
backend:
  autoscaling:
    enabled: true
    minReplicas: 1
    maxReplicas: 5
    targetCPUUtilizationPercentage: 80
```

Then upgrade:
```bash
helm upgrade todo-chatbot ./helm/todo-chatbot
```

### Monitor Resource Usage

```bash
# Pod resource usage
kubectl top pods

# Node resource usage
kubectl top nodes
```

## Next Steps

### Cloud Deployment

For production deployment on AKS/GKE:
1. Use managed Kafka service (Confluent Cloud or Redpanda Cloud)
2. Configure persistent volumes for database
3. Set up ingress controller for external access
4. Configure TLS/SSL certificates
5. Set up monitoring and alerting
6. Configure CI/CD pipeline

See `specs/advanced_cloud_deployment_spec.md` for details.

### Additional Features

Planned features:
- Recurring tasks service
- WebSocket service for real-time updates
- Email/SMS notifications
- Advanced search and filtering
- Task analytics and insights

## Support

For issues and questions:
- Check troubleshooting section above
- Review application logs: `kubectl logs <pod-name>`
- Check Kubernetes events: `kubectl get events --sort-by=.metadata.creationTimestamp`
- Verify resource status: `kubectl describe <resource-type> <resource-name>`

---

**Note**: This is a development/testing deployment. For production use, additional configuration for security, persistence, scaling, and high availability is required.
