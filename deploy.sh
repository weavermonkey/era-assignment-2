#!/bin/bash

# Slide Color Assistant Deployment Script

set -e

echo "🚀 Deploying Slide Color Assistant..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Set environment variables
export ENVIRONMENT=${ENVIRONMENT:-production}
export PORT=${PORT:-80}

echo "📦 Environment: $ENVIRONMENT"
echo "🌐 Port: $PORT"

# Stop any existing containers
echo "🛑 Stopping existing containers..."
docker-compose down 2>/dev/null || true

# Build and start the application
echo "🔨 Building and starting application..."
docker-compose up --build -d

# Wait for the application to start
echo "⏳ Waiting for application to start..."
sleep 10

# Check if the application is healthy
if curl -f http://localhost:$PORT/health > /dev/null 2>&1; then
    echo "✅ Application deployed successfully!"
    echo "🌍 Access your application at: http://localhost:$PORT"
    echo "🔍 Health check: http://localhost:$PORT/health"
else
    echo "❌ Application failed to start. Check logs with: docker-compose logs"
    exit 1
fi

echo "🎉 Deployment complete!"
