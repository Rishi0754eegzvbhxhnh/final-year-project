#!/bin/bash
# SignalScout Deployment Script for Linux/MacOS

set -e

echo "=================================="
echo "SignalScout Deployment"
echo "=================================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Error: Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "Error: Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Creating .env from .env.production..."
    cp .env.production .env
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and set at minimum:"
    echo "   - JWT_SECRET (generate with: python -c \"import secrets; print(secrets.token_urlsafe(48))\")"
    echo "   - PUBLIC_API_URL"
    echo "   - DASHBOARD_URL"
    echo ""
    read -p "Press Enter to continue after editing .env, or Ctrl+C to exit..."
fi

# Choose deployment mode
echo ""
echo "Choose deployment mode:"
echo "1) Development (SQLite, single container)"
echo "2) Production (PostgreSQL, Nginx, full stack)"
read -p "Enter choice [1-2]: " choice

case $choice in
    1)
        echo "Deploying in development mode..."
        docker-compose down
        docker-compose build
        docker-compose up -d
        echo ""
        echo "✅ Development deployment complete!"
        echo "   Dashboard: http://localhost:8202"
        echo "   API Docs:  http://localhost:8202/docs"
        ;;
    2)
        echo "Deploying in production mode..."
        
        # Check if POSTGRES_PASSWORD is set
        if ! grep -q "POSTGRES_PASSWORD=" .env; then
            echo "POSTGRES_PASSWORD=changeme" >> .env
            echo "⚠️  Added default POSTGRES_PASSWORD. Please change it in .env"
        fi
        
        docker-compose -f docker-compose.prod.yml down
        docker-compose -f docker-compose.prod.yml build
        docker-compose -f docker-compose.prod.yml up -d
        echo ""
        echo "✅ Production deployment complete!"
        echo "   Dashboard: http://localhost (via Nginx)"
        echo "   Direct API: http://localhost:8202 (not exposed)"
        ;;
    *)
        echo "Invalid choice. Exiting."
        exit 1
        ;;
esac

echo ""
echo "Waiting for services to start..."
sleep 5

echo ""
echo "Service status:"
docker-compose ps

echo ""
echo "To view logs, run:"
if [ "$choice" == "2" ]; then
    echo "   docker-compose -f docker-compose.prod.yml logs -f"
else
    echo "   docker-compose logs -f"
fi

echo ""
echo "To stop, run:"
if [ "$choice" == "2" ]; then
    echo "   docker-compose -f docker-compose.prod.yml down"
else
    echo "   docker-compose down"
fi
