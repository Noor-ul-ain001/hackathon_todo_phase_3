# PowerShell Deployment script for Todo Chatbot on Minikube using Helm

Write-Host "🚀 Starting Todo Chatbot deployment on Minikube..." -ForegroundColor Green

# Check if Minikube is running
try {
    $minikubeStatus = minikube status 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "📍 Starting Minikube..." -ForegroundColor Yellow
        minikube start
    } else {
        Write-Host "📍 Minikube is already running." -ForegroundColor Green
    }
} catch {
    Write-Host "❌ Minikube is not installed or not in PATH" -ForegroundColor Red
    exit 1
}

# Check if kubectl is available
if (!(Get-Command kubectl -ErrorAction SilentlyContinue)) {
    Write-Host "❌ kubectl is not installed or not in PATH" -ForegroundColor Red
    exit 1
}

# Check if Helm is available
if (!(Get-Command helm -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Helm is not installed or not in PATH" -ForegroundColor Red
    exit 1
}

# Build Docker images (assuming Docker is available)
Write-Host "📦 Building Docker images..." -ForegroundColor Yellow

# Set Docker environment to use Minikube's Docker daemon
minikube docker-env | Invoke-Expression

# Build backend image
Write-Host "🏗️  Building backend image..." -ForegroundColor Yellow
docker build -t todo-backend:latest ./backend

# Build frontend image
Write-Host "🏗️  Building frontend image..." -ForegroundColor Yellow
docker build -t todo-frontend:latest ./frontend

# Build MCP server image
Write-Host "🏗️  Building MCP server image..." -ForegroundColor Yellow
docker build -t todo-mcp-server:latest ./mcp-server

# Build notification service image
Write-Host "🏗️  Building notification service image..." -ForegroundColor Yellow
docker build -t todo-notification-service:latest ./notification-service

# Build audit service image
Write-Host "🏗️  Building audit service image..." -ForegroundColor Yellow
docker build -t todo-audit-service:latest ./audit-service

Write-Host "✅ Docker images built successfully!" -ForegroundColor Green

# Get Minikube IP for frontend configuration
$MINIKUBE_IP = minikube ip
Write-Host "📍 Minikube IP: $MINIKUBE_IP" -ForegroundColor Cyan

# Change to the Helm chart directory
Set-Location helm/todo-chatbot

# Install the Helm chart with dynamic API URL configuration
Write-Host "🚢 Installing Todo Chatbot using Helm..." -ForegroundColor Yellow
helm install todo-chatbot . `
  --set frontend.env.NEXT_PUBLIC_API_URL="http://${MINIKUBE_IP}:30800" `
  --wait --timeout=10m

Write-Host "🎉 Todo Chatbot deployed successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "📊 To view the services:" -ForegroundColor Cyan
kubectl get svc
Write-Host ""
Write-Host "🌐 To access the application:" -ForegroundColor Cyan
Write-Host "   Frontend: http://${MINIKUBE_IP}:30300"
Write-Host "   Backend API: http://${MINIKUBE_IP}:30800"
Write-Host "   API Docs: http://${MINIKUBE_IP}:30800/docs"
Write-Host ""
Write-Host "🔧 To view the application logs:" -ForegroundColor Cyan
Write-Host "   Backend logs: kubectl logs -l app=backend"
Write-Host "   Frontend logs: kubectl logs -l app=frontend"
Write-Host "   Database logs: kubectl logs -l app=database"
Write-Host ""
Write-Host "🧪 Alternative access methods:" -ForegroundColor Cyan
Write-Host "   Port forwarding: kubectl port-forward svc/todo-chatbot-frontend 3000:3000"
Write-Host "   Minikube service: minikube service todo-chatbot-frontend"