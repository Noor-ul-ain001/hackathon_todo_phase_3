# Use Python 3.11 slim image as base
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential \
        gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first to leverage Docker cache
COPY mcp-server/requirements.txt /app/requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade -r requirements.txt

# Copy MCP server source code
COPY mcp-server/src /app/src

# Copy backend dependencies (needed for database models)
# Note: MCP server imports from backend.src.models
COPY backend/src /app/backend/src

# Expose port (Note: MCP server uses stdio, but exposing for potential HTTP wrapper)
EXPOSE 8001

# Run the MCP server
# Note: This is a stdio-based server. For Kubernetes, we may need an HTTP wrapper
CMD ["python", "-m", "src.main"]
