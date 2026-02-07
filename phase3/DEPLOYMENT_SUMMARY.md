# Todo Chatbot - Kubernetes Deployment Summary

## Overview

The Todo Chatbot application has been fully configured for local Kubernetes deployment using Minikube and Helm. This document summarizes the deployment architecture, components, and configurations.

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Minikube Cluster                          │
│                                                               │
│  ┌────────────────┐         ┌────────────────┐              │
│  │   Frontend     │◄────────┤   Browser      │              │
│  │  (Next.js)     │         │  (User)        │              │
│  │  NodePort      │         └────────────────┘              │
│  │  30300         │                                          │
│  └────────┬───────┘                                          │
│           │                                                   │
│           │ HTTP                                              │
│           ▼                                                   │
│  ┌────────────────┐         ┌────────────────┐              │
│  │   Backend      │◄────────┤   MCP Server   │              │
│  │  (FastAPI)     │         │  (Python)      │              │
│  │  NodePort      │         │  ClusterIP     │              │
│  │  30800         │         │  8001          │              │
│  └────────┬───────┘         └────────┬───────┘              │
│           │                          │                       │
│           │                          │                       │
│           ▼                          ▼                       │
│  ┌─────────────────────────────────────┐                    │
│  │        PostgreSQL Database          │                    │
│  │        ClusterIP: 5432              │                    │
│  │        PVC: 1Gi                     │                    │
│  └─────────────────────────────────────┘                    │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## Components

### 1. Frontend (Next.js)
- **Image**: `todo-frontend:latest`
- **Service Type**: NodePort
- **Port**: 3000 (Internal), 30300 (External)
- **Environment Variables**:
  - `NEXT_PUBLIC_API_URL`: Dynamically set to `http://<minikube-ip>:30800`
- **Resources**:
  - Requests: 100m CPU, 128Mi Memory
  - Limits: 300m CPU, 256Mi Memory
- **Health Check**: HTTP GET on `/api/health` (port 3000)

### 2. Backend (FastAPI)
- **Image**: `todo-backend:latest`
- **Service Type**: NodePort
- **Port**: 8000 (Internal), 30800 (External)
- **Environment Variables**:
  - `DATABASE_URL`: `postgresql://todo_user:todo_password@todo-chatbot-database:5432/todo_db`
  - `GROQ_API_KEY`: From secret
  - `JWT_SECRET_KEY`: From secret
  - `JWT_ALGORITHM`: HS256
  - `JWT_ACCESS_TOKEN_EXPIRE_MINUTES`: 60
  - `JWT_REFRESH_TOKEN_EXPIRE_DAYS`: 7
  - `MCP_SERVER_URL`: `http://todo-chatbot-mcp-server:8001`
  - `CORS_ORIGINS`: `["http://localhost:3000", "http://frontend:3000"]`
- **Resources**:
  - Requests: 250m CPU, 256Mi Memory
  - Limits: 500m CPU, 512Mi Memory
- **Health Checks**:
  - Liveness: HTTP GET on `/health`
  - Readiness: HTTP GET on `/ready`

### 3. Database (PostgreSQL)
- **Image**: `postgres:15-alpine`
- **Service Type**: ClusterIP
- **Port**: 5432
- **Environment Variables**:
  - `POSTGRES_DB`: todo_db
  - `POSTGRES_USER`: todo_user
  - `POSTGRES_PASSWORD`: todo_password (from secret)
- **Persistence**:
  - PVC: 1Gi
  - Access Mode: ReadWriteOnce
- **Resources**:
  - Requests: 250m CPU, 256Mi Memory
  - Limits: 500m CPU, 512Mi Memory

### 4. MCP Server
- **Image**: `todo-mcp-server:latest`
- **Service Type**: ClusterIP
- **Port**: 8001
- **Environment Variables**:
  - `DATABASE_URL`: `postgresql://todo_user:todo_password@todo-chatbot-database:5432/todo_db`
- **Resources**:
  - Requests: 100m CPU, 128Mi Memory
  - Limits: 250m CPU, 256Mi Memory

## Kubernetes Resources

### Deployments
1. `todo-chatbot-frontend`: Frontend application
2. `todo-chatbot-backend`: Backend API
3. `todo-chatbot-database`: PostgreSQL database
4. `todo-chatbot-mcp-server`: MCP server

### Services
1. `todo-chatbot-frontend`: NodePort (30300)
2. `todo-chatbot-backend`: NodePort (30800)
3. `todo-chatbot-database`: ClusterIP (5432)
4. `todo-chatbot-mcp-server`: ClusterIP (8001)

### Secrets
- `todo-chatbot-secrets`: Contains:
  - `postgres-password`: Database password
  - `groq-api-key`: Groq API key for AI features
  - `jwt-secret-key`: JWT signing secret

### PersistentVolumeClaim
- `todo-chatbot-database-pvc`: 1Gi storage for PostgreSQL data

## Helm Chart Structure

```
helm/todo-chatbot/
├── Chart.yaml                    # Chart metadata
├── values.yaml                   # Default configuration values
├── README.md                     # Chart documentation
└── templates/
    ├── _helpers.tpl              # Helper templates
    ├── backend-deployment.yaml   # Backend deployment
    ├── backend-service.yaml      # Backend service
    ├── frontend-deployment.yaml  # Frontend deployment
    ├── frontend-service.yaml     # Frontend service
    ├── database-deployment.yaml  # Database deployment
    ├── database-service.yaml     # Database service
    ├── database-pvc.yaml         # Database persistent volume
    ├── mcp-deployment.yaml       # MCP server deployment
    ├── mcp-service.yaml          # MCP server service
    └── secrets.yaml              # Application secrets
```

## Key Configurations

### Service Naming Convention
All Kubernetes services follow the naming pattern:
- `todo-chatbot-<component>`
- Examples: `todo-chatbot-backend`, `todo-chatbot-frontend`, `todo-chatbot-database`

### NodePort Assignments
- Frontend: 30300
- Backend: 30800

These ports are accessible via `http://<minikube-ip>:<nodeport>`

### Image Pull Policy
- All services use `IfNotPresent` to use locally built images
- Images are built in Minikube's Docker daemon

### Security
- Secrets are base64 encoded in Kubernetes secrets
- Database credentials are stored in secrets
- JWT secret key is configurable via values.yaml
- CORS is configured to allow localhost and internal service communication

## Deployment Scripts

### deploy.sh (Bash)
Automated deployment script for Linux/macOS that:
1. Checks prerequisites (Minikube, kubectl, Helm)
2. Starts Minikube if not running
3. Configures Docker to use Minikube's daemon
4. Builds all Docker images
5. Gets Minikube IP for dynamic configuration
6. Deploys application with Helm
7. Displays access URLs

### deploy.ps1 (PowerShell)
Automated deployment script for Windows with same functionality as bash script.

## Configuration Files

### values.yaml
Central configuration file for Helm chart containing:
- Image repositories and tags
- Service types and ports
- Environment variables
- Resource limits and requests
- Persistence settings
- Autoscaling settings (disabled by default)

### Chart.yaml
Helm chart metadata:
- Name: todo-chatbot
- Version: 0.1.0
- App Version: 1.0.0
- Type: application

## Access Methods

### 1. Direct NodePort Access (Recommended for Local)
```
Frontend: http://<minikube-ip>:30300
Backend: http://<minikube-ip>:30800
```

### 2. Port Forwarding
```bash
kubectl port-forward svc/todo-chatbot-frontend 3000:3000
kubectl port-forward svc/todo-chatbot-backend 8000:8000
```

### 3. Minikube Service
```bash
minikube service todo-chatbot-frontend
minikube service todo-chatbot-backend
```

## Monitoring and Debugging

### View Logs
```bash
kubectl logs -l app=backend
kubectl logs -l app=frontend
kubectl logs -l app=database
kubectl logs -l app=mcp-server
```

### Check Pod Status
```bash
kubectl get pods
kubectl describe pod <pod-name>
```

### Check Services
```bash
kubectl get svc
kubectl describe svc <service-name>
```

### Resource Usage
```bash
kubectl top pods
kubectl top nodes
```

## Scaling

### Manual Scaling
```bash
kubectl scale deployment/todo-chatbot-backend --replicas=3
kubectl scale deployment/todo-chatbot-frontend --replicas=2
```

### Autoscaling (Optional)
Enable in values.yaml:
```yaml
backend:
  autoscaling:
    enabled: true
    minReplicas: 1
    maxReplicas: 5
    targetCPUUtilizationPercentage: 80
```

## AI Tools Integration

### kubectl-ai
AI-powered kubectl operations for:
- Scaling deployments
- Troubleshooting pods
- Viewing logs
- Updating configurations

### kagent
Kubernetes AI agent for:
- Cluster health analysis
- Resource optimization suggestions
- Performance monitoring
- Automated troubleshooting

### Gordon (Docker AI)
AI-powered Docker operations for:
- Building images
- Managing containers
- Docker compose operations

## Maintenance

### Update Application
```bash
# Rebuild images
minikube docker-env | Invoke-Expression
docker build -t todo-backend:latest ./backend
docker build -t todo-frontend:latest ./frontend

# Restart deployments
kubectl rollout restart deployment/todo-chatbot-backend
kubectl rollout restart deployment/todo-chatbot-frontend
```

### Update Configuration
```bash
# Edit values.yaml
helm upgrade todo-chatbot ./helm/todo-chatbot
```

### Backup Database
```bash
# Export database
kubectl exec -it <database-pod> -- pg_dump -U todo_user todo_db > backup.sql

# Import database
kubectl exec -i <database-pod> -- psql -U todo_user todo_db < backup.sql
```

## Cleanup

### Uninstall Application
```bash
helm uninstall todo-chatbot
```

### Stop Minikube
```bash
minikube stop
```

### Delete Cluster
```bash
minikube delete  # Warning: Deletes all data
```

## Production Considerations

For production deployment, consider:

1. **Security**:
   - Use proper secrets management (e.g., Sealed Secrets, External Secrets)
   - Enable RBAC
   - Use network policies
   - Enable pod security policies
   - Use TLS/SSL certificates

2. **Persistence**:
   - Configure proper storage classes
   - Set up database backups
   - Use persistent volumes with proper retention policies

3. **Scaling**:
   - Enable horizontal pod autoscaling
   - Configure vertical pod autoscaling
   - Set up cluster autoscaling

4. **Monitoring**:
   - Deploy Prometheus and Grafana
   - Set up alerting
   - Configure log aggregation (ELK/EFK stack)

5. **High Availability**:
   - Multiple replicas for all services
   - Database replication
   - Load balancing with Ingress
   - Multi-zone deployment

6. **CI/CD**:
   - Automated testing
   - Automated deployments
   - Blue-green or canary deployments
   - GitOps workflow

## Files Modified/Created

### Created Files
- `DEPLOYMENT.md`: Comprehensive deployment guide
- `KUBERNETES_QUICKSTART.md`: Quick start guide
- `DEPLOYMENT_SUMMARY.md`: This file

### Modified Files
- `helm/todo-chatbot/values.yaml`: Fixed service names, updated to NodePort
- `helm/todo-chatbot/templates/backend-service.yaml`: Added NodePort support
- `helm/todo-chatbot/templates/frontend-service.yaml`: Added NodePort support
- `deploy.sh`: Added dynamic API URL configuration
- `deploy.ps1`: Added dynamic API URL configuration

### Existing Files (Not Modified)
- All Helm templates (except noted above)
- Dockerfiles (backend, frontend, mcp-server)
- Application source code
- docker-compose.yml

## Next Steps

1. **Deploy the application**:
   ```bash
   ./deploy.ps1  # Windows
   ./deploy.sh   # Linux/macOS
   ```

2. **Verify deployment**:
   ```bash
   kubectl get pods
   kubectl get svc
   ```

3. **Access the application**:
   - Open browser to `http://<minikube-ip>:30300`

4. **Configure API keys**:
   - Set GROQ_API_KEY in values.yaml or via Helm override

5. **Test functionality**:
   - Create tasks
   - Use AI chat features
   - Verify data persistence

## Support and Documentation

- Detailed deployment: [DEPLOYMENT.md](DEPLOYMENT.md)
- Quick start: [KUBERNETES_QUICKSTART.md](KUBERNETES_QUICKSTART.md)
- Helm chart: [helm/todo-chatbot/README.md](helm/todo-chatbot/README.md)

---

**Deployment Status**: ✅ Ready for local Kubernetes deployment on Minikube

**Last Updated**: 2026-01-12
