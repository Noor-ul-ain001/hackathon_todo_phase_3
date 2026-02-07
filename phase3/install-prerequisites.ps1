# PowerShell script to install prerequisites for Todo Chatbot deployment on Minikube

Write-Host "🚀 Installing Prerequisites for Todo Chatbot Deployment..." -ForegroundColor Green
Write-Host ""

# Function to check if a command exists
function Test-CommandExists {
    param($command)
    $null = Get-Command $command -ErrorAction SilentlyContinue
    return $?
}

# 1. Install Strimzi Kafka Operator
Write-Host "📦 Step 1: Installing Strimzi Kafka Operator..." -ForegroundColor Yellow

# Create kafka namespace
kubectl create namespace kafka --dry-run=client -o yaml | kubectl apply -f -

# Install Strimzi operator
kubectl create -f 'https://strimzi.io/install/latest?namespace=kafka' -n kafka

Write-Host "✅ Strimzi Kafka Operator installed" -ForegroundColor Green
Write-Host ""

# Wait for operator to be ready
Write-Host "⏳ Waiting for Strimzi operator to be ready..." -ForegroundColor Yellow
kubectl wait --for=condition=Ready pod -l name=strimzi-cluster-operator -n kafka --timeout=300s

Write-Host "✅ Strimzi operator is ready" -ForegroundColor Green
Write-Host ""

# 2. Deploy Kafka Cluster
Write-Host "📦 Step 2: Deploying Kafka Cluster..." -ForegroundColor Yellow
kubectl apply -f kafka-cluster.yaml -n kafka

Write-Host "⏳ Waiting for Kafka cluster to be ready (this may take several minutes)..." -ForegroundColor Yellow
kubectl wait kafka/todo-kafka-cluster --for=condition=Ready --timeout=600s -n kafka

Write-Host "✅ Kafka cluster deployed and ready" -ForegroundColor Green
Write-Host ""

# 3. Create Kafka Topics
Write-Host "📦 Step 3: Creating Kafka Topics..." -ForegroundColor Yellow
kubectl apply -f kafka-topics.yaml -n kafka

Start-Sleep -Seconds 5

Write-Host "✅ Kafka topics created" -ForegroundColor Green
Write-Host ""

# 4. Install Dapr
Write-Host "📦 Step 4: Installing Dapr on Kubernetes..." -ForegroundColor Yellow

# Check if Dapr CLI is installed
if (-not (Test-CommandExists dapr)) {
    Write-Host "⚠️  Dapr CLI not found. Installing Dapr CLI..." -ForegroundColor Yellow

    # Install Dapr CLI using PowerShell
    powershell -Command "iwr -useb https://raw.githubusercontent.com/dapr/cli/master/install/install.ps1 | iex"

    Write-Host "✅ Dapr CLI installed" -ForegroundColor Green
} else {
    Write-Host "✅ Dapr CLI already installed" -ForegroundColor Green
}

# Initialize Dapr on Kubernetes
Write-Host "⏳ Installing Dapr runtime on Kubernetes..." -ForegroundColor Yellow
dapr init --kubernetes --wait

Write-Host "✅ Dapr installed on Kubernetes" -ForegroundColor Green
Write-Host ""

# Verify Dapr installation
Write-Host "🔍 Verifying Dapr installation..." -ForegroundColor Cyan
kubectl get pods -n dapr-system

Write-Host ""
Write-Host "✅ All prerequisites installed successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "📋 Summary:" -ForegroundColor Cyan
Write-Host "  - Strimzi Kafka Operator: Installed in 'kafka' namespace"
Write-Host "  - Kafka Cluster: Running in 'kafka' namespace"
Write-Host "  - Kafka Topics: task-events, reminders, task-updates, audit-log"
Write-Host "  - Dapr: Installed in 'dapr-system' namespace"
Write-Host ""
Write-Host "🎯 Next Steps:" -ForegroundColor Cyan
Write-Host "  1. Run .\deploy.ps1 to deploy the Todo Chatbot application"
Write-Host ""
