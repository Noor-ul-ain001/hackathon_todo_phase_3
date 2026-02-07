#!/bin/bash

# Installation script for Kubernetes development tools on Linux
# This script installs Docker, kubectl, Minikube, and Helm

set -e  # Exit on any error

echo "🚀 Installing Kubernetes Development Tools"
echo "=========================================="
echo ""

# Check if running on Linux
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo "❌ This script is for Linux systems only"
    exit 1
fi

# Check for sudo privileges
if ! sudo -v; then
    echo "❌ This script requires sudo privileges"
    exit 1
fi

echo "📋 This script will install:"
echo "   - Docker Engine"
echo "   - kubectl"
echo "   - Minikube"
echo "   - Helm"
echo ""
read -p "Continue? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    exit 1
fi

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Install Docker
echo ""
echo "📦 Installing Docker..."
if command_exists docker; then
    echo "✓ Docker is already installed ($(docker --version))"
else
    echo "Installing Docker Engine..."

    # Update package index
    sudo apt-get update

    # Install prerequisites
    sudo apt-get install -y \
        ca-certificates \
        curl \
        gnupg \
        lsb-release

    # Add Docker's official GPG key
    sudo mkdir -p /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

    # Set up the repository
    echo \
      "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
      $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

    # Install Docker Engine
    sudo apt-get update
    sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

    # Add user to docker group
    sudo usermod -aG docker $USER

    echo "✅ Docker installed successfully"
fi

# Install kubectl
echo ""
echo "📦 Installing kubectl..."
if command_exists kubectl; then
    echo "✓ kubectl is already installed ($(kubectl version --client --short 2>/dev/null || echo 'installed'))"
else
    echo "Installing kubectl..."

    # Download the latest release
    curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"

    # Install kubectl
    sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl

    # Clean up
    rm kubectl

    echo "✅ kubectl installed successfully"
fi

# Install Minikube
echo ""
echo "📦 Installing Minikube..."
if command_exists minikube; then
    echo "✓ Minikube is already installed ($(minikube version --short 2>/dev/null || echo 'installed'))"
else
    echo "Installing Minikube..."

    # Download Minikube
    curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64

    # Install Minikube
    sudo install minikube-linux-amd64 /usr/local/bin/minikube

    # Clean up
    rm minikube-linux-amd64

    echo "✅ Minikube installed successfully"
fi

# Install Helm
echo ""
echo "📦 Installing Helm..."
if command_exists helm; then
    echo "✓ Helm is already installed ($(helm version --short 2>/dev/null || echo 'installed'))"
else
    echo "Installing Helm..."

    # Download and install Helm
    curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

    echo "✅ Helm installed successfully"
fi

# Verification
echo ""
echo "🔍 Verifying installations..."
echo "=========================================="

if command_exists docker; then
    echo "✅ Docker:    $(docker --version)"
else
    echo "❌ Docker:    Not found"
fi

if command_exists kubectl; then
    echo "✅ kubectl:   $(kubectl version --client --short 2>/dev/null || echo 'installed')"
else
    echo "❌ kubectl:   Not found"
fi

if command_exists minikube; then
    echo "✅ Minikube:  $(minikube version --short 2>/dev/null || echo 'installed')"
else
    echo "❌ Minikube:  Not found"
fi

if command_exists helm; then
    echo "✅ Helm:      $(helm version --short 2>/dev/null || echo 'installed')"
else
    echo "❌ Helm:      Not found"
fi

echo ""
echo "=========================================="
echo "✅ Installation Complete!"
echo ""
echo "⚠️  IMPORTANT NEXT STEPS:"
echo ""
echo "1. Docker group changes require logout/login to take effect."
echo "   Run this command to apply changes in current session:"
echo "   $ newgrp docker"
echo ""
echo "2. Test Docker (run after newgrp):"
echo "   $ docker run hello-world"
echo ""
echo "3. Check virtualization support:"
echo "   $ egrep -c '(vmx|svm)' /proc/cpuinfo"
echo "   (Should be > 0. If not, enable virtualization in BIOS)"
echo ""
echo "4. Start Minikube:"
echo "   $ minikube start --cpus=4 --memory=8192"
echo ""
echo "5. Deploy the Todo Chatbot:"
echo "   $ chmod +x deploy.sh"
echo "   $ ./deploy.sh"
echo ""
echo "📚 For detailed instructions, see:"
echo "   - INSTALL_PREREQUISITES_LINUX.md"
echo "   - DEPLOYMENT.md"
echo "   - KUBERNETES_QUICKSTART.md"
echo ""
