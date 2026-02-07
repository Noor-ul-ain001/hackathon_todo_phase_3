# Todo Chatbot - Kubernetes Quick Start Guide

This is a quick-start guide for deploying the Todo Chatbot to a local Kubernetes cluster using Minikube.

## Prerequisites

Ensure you have the following installed:
- Docker Desktop
- Minikube
- kubectl
- Helm 3

For detailed installation instructions, see [DEPLOYMENT.md](DEPLOYMENT.md).

## Quick Deploy (5 Minutes)

### 1. Start Minikube

```powershell
minikube start --cpus=4 --memory=8192
```

### 2. Run the Deployment Script

**Windows (PowerShell):**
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
2. Build all Docker images
3. Deploy the application using Helm
4. Display access URLs

### 3. Access the Application

After deployment completes, the script will display access URLs:

```
Frontend: http://<minikube-ip>:30300
Backend API: http://<minikube-ip>:30800
API Docs: http://<minikube-ip>:30800/docs
```

Open the frontend URL in your browser to start using the Todo Chatbot.

## Architecture

The deployment includes:

- **Frontend** (Next.js): User interface on port 30300
- **Backend** (FastAPI): REST API on port 30800
- **Database** (PostgreSQL): Data persistence (internal only)
- **MCP Server**: AI assistant integration (internal only)

## Verify Deployment

Check that all pods are running:

```powershell
kubectl get pods

# Expected output:
# NAME                                    READY   STATUS    RESTARTS   AGE
# todo-chatbot-backend-xxx                1/1     Running   0          2m
# todo-chatbot-frontend-xxx               1/1     Running   0          2m
# todo-chatbot-database-xxx               1/1     Running   0          2m
# todo-chatbot-mcp-server-xxx             1/1     Running   0          2m
```

## View Logs

```powershell
# Backend logs
kubectl logs -l app=backend -f

# Frontend logs
kubectl logs -l app=frontend -f

# Database logs
kubectl logs -l app=database -f
```

## Common Issues

### Pods Not Starting

If pods show `ImagePullBackOff` or `ErrImagePull`:

```powershell
# Ensure Docker is using Minikube's daemon
minikube docker-env | Invoke-Expression

# Rebuild images
cd backend && docker build -t todo-backend:latest .
cd ../frontend && docker build -t todo-frontend:latest .
cd ../mcp-server && docker build -t todo-mcp-server:latest .

# Restart the deployment
kubectl rollout restart deployment/todo-chatbot-backend
kubectl rollout restart deployment/todo-chatbot-frontend
```

### Frontend Can't Connect to Backend

Update the frontend environment variable:

```powershell
$MINIKUBE_IP = minikube ip
helm upgrade todo-chatbot ./helm/todo-chatbot `
  --set frontend.env.NEXT_PUBLIC_API_URL="http://${MINIKUBE_IP}:30800"
```

## Update the Application

After making code changes:

```powershell
# Rebuild images (ensure Docker is using Minikube)
minikube docker-env | Invoke-Expression
docker build -t todo-backend:latest ./backend
docker build -t todo-frontend:latest ./frontend

# Restart deployments
kubectl rollout restart deployment/todo-chatbot-backend
kubectl rollout restart deployment/todo-chatbot-frontend
```

## Scale the Application

```powershell
# Scale backend to 3 replicas
kubectl scale deployment/todo-chatbot-backend --replicas=3

# Scale frontend to 2 replicas
kubectl scale deployment/todo-chatbot-frontend --replicas=2
```

## Using AI Tools (Optional)

### kubectl-ai

```bash
# Scale deployments
kubectl-ai "scale the frontend to 2 replicas"

# Check pod status
kubectl-ai "show me failing pods"

# View logs
kubectl-ai "show backend logs"
```

### kagent

```bash
# Analyze cluster
kagent "analyze cluster health"

# Optimize resources
kagent "suggest resource optimizations"

# Troubleshoot
kagent "why is my backend pod failing?"
```

## Cleanup

### Uninstall Application

```powershell
helm uninstall todo-chatbot
```

### Stop Minikube

```powershell
minikube stop
```

### Delete Minikube Cluster

⚠️ **Warning**: This deletes all data

```powershell
minikube delete
```

## Next Steps

- See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed deployment instructions
- See [README.md](README.md) for application features and usage
- Configure environment variables in `helm/todo-chatbot/values.yaml`
- Set up monitoring and logging
- Configure persistent volumes for production use

## Support

For detailed troubleshooting and advanced configuration, see [DEPLOYMENT.md](DEPLOYMENT.md).

## Technology Stack

| Component | Technology | Port |
|-----------|------------|------|
| Frontend | Next.js 14 | 30300 (NodePort) |
| Backend | FastAPI (Python) | 30800 (NodePort) |
| Database | PostgreSQL 15 | 5432 (Internal) |
| MCP Server | Python | 8001 (Internal) |
| Orchestration | Kubernetes (Minikube) | - |
| Package Manager | Helm 3 | - |
| Container Runtime | Docker | - |

---

**Note**: This is a local development deployment. For production deployments, additional security, persistence, and scaling configurations are required.
