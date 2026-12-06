#!/bin/bash

# SignalScout AWS Deployment Script
# Run this on your AWS EC2 instance

set -e

echo "================================"
echo "SignalScout AWS Deployment"
echo "================================"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Installing Docker..."
    sudo apt update
    sudo apt install -y docker.io docker-compose
    sudo usermod -aG docker ubuntu
    echo "⚠️  Please log out and log back in to use Docker without sudo"
    exit 1
fi

echo "✓ Docker is installed"

# Navigate to project
if [ ! -d "/home/ubuntu/signalscout" ]; then
    echo "Cloning repository..."
    cd /home/ubuntu
    git clone https://github.com/YOUR-USERNAME/signalscout.git
fi

cd /home/ubuntu/signalscout

echo "✓ Repository ready"

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.production .env
    echo "⚠️  Please edit .env with your configuration:"
    echo "   - Database password"
    echo "   - Google OAuth credentials"
    echo "   - API URLs"
    exit 1
fi

echo "✓ Environment configured"

# Build Docker images
echo "Building Docker images..."
docker-compose -f docker-compose.prod.yml build --no-cache

echo "✓ Docker images built"

# Start services
echo "Starting services..."
docker-compose -f docker-compose.prod.yml down 2>/dev/null || true
docker-compose -f docker-compose.prod.yml up -d

echo "✓ Services started"

# Wait for database to be ready
echo "Waiting for database..."
sleep 10

# Check status
echo ""
echo "================================"
echo "Deployment Status"
echo "================================"
docker-compose -f docker-compose.prod.yml ps

echo ""
echo "================================"
echo "Access Points"
echo "================================"
echo "Frontend:  http://your-ec2-ip:5202"
echo "Backend:   http://your-ec2-ip:8202"
echo "API Docs:  http://your-ec2-ip:8202/docs"
echo ""
echo "Demo Login:"
echo "  Email: user@signalscout.demo"
echo "  Password: Scout@2026"
echo ""
echo "View logs: docker-compose -f docker-compose.prod.yml logs -f"
echo "================================"
