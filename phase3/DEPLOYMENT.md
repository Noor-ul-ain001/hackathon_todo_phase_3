# Todo Chatbot - Local Kubernetes Deployment Guide

This guide provides step-by-step instructions for deploying the Todo Chatbot application on a local Kubernetes cluster using Minikube and Helm.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Quick Start](#quick-start)
3. [Detailed Deployment Steps](#detailed-deployment-steps)
4. [Accessing the Application](#accessing-the-application)
5. [Using AI Tools](#using-ai-tools)
6. [Troubleshooting](#troubleshooting)
7. [Cleanup](#cleanup)

## Prerequisites

Before deploying the Todo Chatbot, ensure you have the following tools installed:

### Required Tools

1. **Docker Desktop**
   - Download from: https://www.docker.com/products/docker-desktop
   - Version: Latest stable release
   - Ensure Docker is running before deployment

2. **Minikube**
   - Download from: https://minikube.sigs.k8s.io/docs/start/
   - Version: v1.30.0 or later
   - Installation (Windows PowerShell):
     ```powershell
     choco install minikube
     # OR
     winget install Kubernetes.minikube
     ```

3. **kubectl**
   - Usually installed with Minikube
   - Verify installation:
     ```powershell
     kubectl version --client
     ```

4. **Helm**
   - Download from: https://helm.sh/docs/intro/install/
   - Version: 3.x or later
   - Installation (Windows PowerShell):
     ```powershell
     choco install kubernetes-helm
     # OR
     winget install Helm.Helm
     ```

### Optional AI Tools

5. **kubectl-ai** (Optional)
   - AI-powered kubectl assistant
   - Installation:
     ```bash
     kubectl krew install ai
     ```

6. **kagent** (Optional)
   - Kubernetes AI agent for cluster management
   - Follow installation instructions from the kagent repository

7. **Gordon (Docker AI Agent)** (Optional)
   - AI-powered Docker operations
   - Available in Docker Desktop with AI features enabled
   - Note: May be region/tier restricted

### System Requirements

- **OS**: Windows 10/11, macOS, or Linux
- **RAM**: Minimum 8GB (16GB recommended)
- **CPU**: 2+ cores
- **Disk**: At least 20GB free space
- **Internet**: Required for downloading images

## Quick Start

For experienced users, use the automated deployment scripts:

### Windows (PowerShell)

```powershell
.\deploy.ps1
```

### Linux/macOS (Bash)

```bash
chmod +x deploy.sh
./deploy.sh
```

The scripts will:
1. Start Minikube if not running
2. Build Docker images using Minikube's Docker daemon
3. Deploy the application using Helm
4. Display access instructions

## Detailed Deployment Steps

### Step 1: Start Minikube

Start your local Kubernetes cluster:

```powershell
# Start Minikube with recommended settings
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

### Step 2: Configure Docker Environment

Set your shell to use Minikube's Docker daemon (this ensures images are built directly in Minikube):

**PowerShell:**
```powershell
minikube docker-env | Invoke-Expression
```

**Bash:**
```bash
eval $(minikube docker-env)
```

### Step 3: Build Docker Images

Build all required Docker images:

```powershell
# Build backend image
docker build -t todo-backend:latest ./backend

# Build frontend image
docker build -t todo-frontend:latest ./frontend

# Build MCP server image
docker build -t todo-mcp-server:latest ./mcp-server
```

**Using Gordon (Docker AI)** - Optional:
```bash
docker ai "Build the backend image from ./backend directory and tag it as todo-backend:latest"
docker ai "Build the frontend image from ./frontend directory and tag it as todo-frontend:latest"
docker ai "Build the MCP server image from ./mcp-server directory and tag it as todo-mcp-server:latest"
```

Verify images are built:
```powershell
docker images | Select-String "todo-"
```

### Step 4: Configure Environment Variables

Before deploying, you need to set your API keys. Create a copy of the values file:

```powershell
# Navigate to the Helm chart directory
cd helm/todo-chatbot

# Edit values.yaml and set your API keys
# Set the following values:
# - backend.env.GROQ_API_KEY: Your Groq API key
# - backend.env.JWT_SECRET_KEY: A secure random string (32+ characters)
```

Or override during deployment (see Step 5).

### Step 5: Deploy with Helm

Deploy the application using Helm:

```powershell
# From the project root directory
cd helm/todo-chatbot

# Install the Helm chart
helm install todo-chatbot . --wait --timeout=10m

# Optional: Override values during deployment
helm install todo-chatbot . \
  --set backend.env.GROQ_API_KEY="your-groq-api-key" \
  --set backend.env.JWT_SECRET_KEY="your-secret-key-32-chars" \
  --wait --timeout=10m
```

**Using kubectl-ai** - Optional:
```bash
kubectl-ai "deploy the todo-chatbot application using helm chart in current directory"
```

### Step 6: Verify Deployment

Check that all pods are running:

```powershell
kubectl get pods

# Expected output (all pods should be Running):
# NAME                                      READY   STATUS    RESTARTS   AGE
# todo-chatbot-backend-xxx                  1/1     Running   0          2m
# todo-chatbot-frontend-xxx                 1/1     Running   0          2m
# todo-chatbot-database-xxx                 1/1     Running   0          2m
# todo-chatbot-mcp-server-xxx               1/1     Running   0          2m
```

Check services:

```powershell
kubectl get svc

# Expected output:
# NAME                        TYPE        CLUSTER-IP      EXTERNAL-IP   PORT(S)
# todo-chatbot-backend        NodePort    10.x.x.x        <none>        8000:30800/TCP
# todo-chatbot-frontend       NodePort    10.x.x.x        <none>        3000:30300/TCP
# todo-chatbot-database       ClusterIP   10.x.x.x        <none>        5432/TCP
# todo-chatbot-mcp-server     ClusterIP   10.x.x.x        <none>        8001/TCP
```

## Accessing the Application

### Method 1: Using Minikube IP and NodePort (Recommended)

Get your Minikube IP:

```powershell
minikube ip
```

Access the application:
- **Frontend**: `http://<minikube-ip>:30300`
- **Backend API**: `http://<minikube-ip>:30800`
- **API Docs**: `http://<minikube-ip>:30800/docs`

Example:
```
Frontend: http://192.168.49.2:30300
Backend: http://192.168.49.2:30800
```

### Method 2: Using Port Forwarding

Forward ports to localhost:

```powershell
# Frontend
kubectl port-forward svc/todo-chatbot-frontend 3000:3000

# In a new terminal - Backend
kubectl port-forward svc/todo-chatbot-backend 8000:8000
```

Access:
- **Frontend**: http://localhost:3000
- **Backend**: http://localhost:8000

### Method 3: Using Minikube Service

Open the service in your browser:

```powershell
# This will automatically open your browser
minikube service todo-chatbot-frontend

# For backend
minikube service todo-chatbot-backend
```

## Using AI Tools

### kubectl-ai Examples

Once deployed, you can manage your deployment using kubectl-ai:

```bash
# Scale the frontend
kubectl-ai "scale the frontend deployment to 3 replicas"

# Check pod status
kubectl-ai "show me the status of all todo-chatbot pods"

# Describe failing pods
kubectl-ai "describe pods that are not running"

# View logs
kubectl-ai "show me the logs from the backend pod"

# Update environment variables
kubectl-ai "update the backend deployment with new environment variable API_TIMEOUT=30"
```

### kagent Examples

Use kagent for cluster-wide operations:

```bash
# Analyze cluster health
kagent "analyze the overall cluster health"

# Optimize resource allocation
kagent "suggest optimizations for resource usage"

# Troubleshoot issues
kagent "why is my todo-chatbot-backend pod failing?"

# Performance analysis
kagent "analyze the performance of todo-chatbot services"
```

## Monitoring and Debugging

### View Logs

```powershell
# Backend logs
kubectl logs -l app=backend --tail=100 -f

# Frontend logs
kubectl logs -l app=frontend --tail=100 -f

# Database logs
kubectl logs -l app=database --tail=100 -f

# MCP Server logs
kubectl logs -l app=mcp-server --tail=100 -f
```

### Check Resource Usage

```powershell
# Pod resource usage
kubectl top pods

# Node resource usage
kubectl top nodes
```

### Describe Resources

```powershell
# Describe a pod
kubectl describe pod <pod-name>

# Describe a service
kubectl describe svc todo-chatbot-backend

# Describe a deployment
kubectl describe deployment todo-chatbot-backend
```

## Troubleshooting

### Pods Not Starting

1. Check pod status:
   ```powershell
   kubectl get pods
   kubectl describe pod <pod-name>
   ```

2. Common issues:
   - **ImagePullBackOff**: Images not built in Minikube's Docker daemon
     - Solution: Ensure you ran `minikube docker-env | Invoke-Expression` before building images

   - **CrashLoopBackOff**: Application crashing on startup
     - Solution: Check logs with `kubectl logs <pod-name>`
     - Verify environment variables are set correctly

   - **Pending**: Resource constraints
     - Solution: Increase Minikube resources: `minikube start --cpus=4 --memory=8192`

### Database Connection Issues

1. Verify database is running:
   ```powershell
   kubectl get pods -l app=database
   kubectl logs -l app=database
   ```

2. Check database service:
   ```powershell
   kubectl get svc todo-chatbot-database
   ```

3. Test connection from backend pod:
   ```powershell
   kubectl exec -it <backend-pod-name> -- bash
   # Inside the pod:
   curl -v telnet://todo-chatbot-database:5432
   ```

### Frontend Can't Connect to Backend

1. Update the frontend environment variable:
   ```powershell
   # Get Minikube IP
   $MINIKUBE_IP = minikube ip

   # Update the frontend deployment
   helm upgrade todo-chatbot . --set frontend.env.NEXT_PUBLIC_API_URL="http://${MINIKUBE_IP}:30800"
   ```

2. Verify backend is accessible:
   ```powershell
   curl http://$(minikube ip):30800/health
   ```

### Helm Installation Fails

1. Check Helm chart syntax:
   ```powershell
   helm lint .
   ```

2. Dry run to see what will be created:
   ```powershell
   helm install todo-chatbot . --dry-run --debug
   ```

3. Check existing releases:
   ```powershell
   helm list
   ```

4. If release exists, upgrade instead:
   ```powershell
   helm upgrade todo-chatbot .
   ```

### Image Pull Errors

If you see `ImagePullBackOff` or `ErrImagePull`:

1. Verify images exist in Minikube:
   ```powershell
   minikube ssh docker images | Select-String "todo-"
   ```

2. Rebuild images:
   ```powershell
   minikube docker-env | Invoke-Expression
   docker build -t todo-backend:latest ./backend
   docker build -t todo-frontend:latest ./frontend
   docker build -t todo-mcp-server:latest ./mcp-server
   ```

3. Update image pull policy:
   ```powershell
   helm upgrade todo-chatbot . --set imagePullPolicy=IfNotPresent
   ```

## Updating the Deployment

### Update Application Code

After making code changes:

```powershell
# Rebuild images
minikube docker-env | Invoke-Expression
docker build -t todo-backend:latest ./backend
docker build -t todo-frontend:latest ./frontend

# Restart deployments to use new images
kubectl rollout restart deployment/todo-chatbot-backend
kubectl rollout restart deployment/todo-chatbot-frontend

# Watch rollout status
kubectl rollout status deployment/todo-chatbot-backend
```

### Update Helm Chart

After modifying Helm charts:

```powershell
cd helm/todo-chatbot
helm upgrade todo-chatbot . --wait
```

## Cleanup

### Uninstall Application

```powershell
# Uninstall Helm release
helm uninstall todo-chatbot

# Verify pods are terminated
kubectl get pods
```

### Stop Minikube

```powershell
# Stop Minikube
minikube stop

# Delete Minikube cluster (WARNING: This deletes all data)
minikube delete
```

## Advanced Configuration

### Scaling

Scale individual components:

```powershell
# Scale backend to 3 replicas
kubectl scale deployment/todo-chatbot-backend --replicas=3

# Scale frontend to 2 replicas
kubectl scale deployment/todo-chatbot-frontend --replicas=2
```

### Resource Limits

Modify resource limits in `values.yaml`:

```yaml
backend:
  resources:
    limits:
      cpu: 1000m
      memory: 1Gi
    requests:
      cpu: 500m
      memory: 512Mi
```

Then upgrade:
```powershell
helm upgrade todo-chatbot .
```

### Enable Auto-scaling

Enable horizontal pod autoscaling in `values.yaml`:

```yaml
backend:
  autoscaling:
    enabled: true
    minReplicas: 1
    maxReplicas: 5
    targetCPUUtilizationPercentage: 80
```

## Additional Resources

- [Minikube Documentation](https://minikube.sigs.k8s.io/docs/)
- [Helm Documentation](https://helm.sh/docs/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [kubectl Cheat Sheet](https://kubernetes.io/docs/reference/kubectl/cheatsheet/)

## Support

If you encounter issues not covered in this guide:

1. Check logs: `kubectl logs <pod-name>`
2. Describe resources: `kubectl describe <resource-type> <resource-name>`
3. Check Minikube status: `minikube status`
4. Review Helm chart: `helm get manifest todo-chatbot`

---

**Note**: This deployment is intended for local development and testing. For production deployments, additional considerations for security, persistence, scaling, and high availability are required.
