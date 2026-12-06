#!/bin/bash
# SignalScout Production Deployment Script
# Run this on your EC2 instance after cloning the repository

set -e

echo "=========================================="
echo "SignalScout Production Deployment"
echo "=========================================="

# Configuration
EC2_IP="13.210.230.133"
NETLIFY_URL="https://virikumar.netlify.app"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${YELLOW}Installing Docker...${NC}"
    sudo yum update -y
    sudo yum install -y docker git
    sudo systemctl start docker
    sudo systemctl enable docker
    sudo usermod -aG docker ec2-user
    echo -e "${GREEN}Docker installed successfully${NC}"
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo -e "${YELLOW}Installing Docker Compose...${NC}"
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
    echo -e "${GREEN}Docker Compose installed successfully${NC}"
fi

# Verify installations
echo -e "${GREEN}Docker version:${NC}"
docker --version
echo -e "${GREEN}Docker Compose version:${NC}"
docker-compose --version

# Clone repository if not exists
if [ ! -d "final-year-project" ]; then
    echo -e "${YELLOW}Cloning repository...${NC}"
    git clone https://github.com/Rishi0754eegzvbhxhnh/final-year-project.git
fi

cd final-year-project

# Create production environment file
echo -e "${YELLOW}Creating production environment...${NC}"
cat > .env.production << EOF
# Server
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8202
PUBLIC_API_URL=http://${EC2_IP}:8202
DASHBOARD_URL=${NETLIFY_URL}
CORS_ORIGINS=${NETLIFY_URL},http://${EC2_IP}:5202,http://${EC2_IP}:8202

# Security
JWT_SECRET=txez4V4BxYuzbE7FqnKvULLDzFffUMGvpoYr6XHAvzYKrjCiyhaWgSNvV_ce3v6z
JWT_EXPIRE_HOURS=12

# Database
DATABASE_URL=sqlite:///data/app.db

# Google OAuth
GOOGLE_CLIENT_ID=488987973412-0ucivv2rnc40as3cbu1a6du7sj3kf6o6.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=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
GOOGLE_REDIRECT_URI=${NETLIFY_URL}/login

# Notifications
TELEGRAM_BOT_TOKEN=8995680605:AAExkTlMqrtlHhwEVQyiK17-Kx5GrTcR9a0
TELEGRAM_CHAT_ID=
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=xanartheraphy@gmail.com
SMTP_PASSWORD=nasqkmkfpbvwpllp
SMTP_FROM=SignalScout <xanartheraphy@gmail.com>
DESK_EMAIL=xanartheraphy@gmail.com

# ML
GEMINI_API_KEY=${GEMINI_API_KEY:-your-gemini-api-key}
GEMINI_MODEL=gemini-flash-latest
GEMINI_EMBED_MODEL=gemini-embedding-001

# Zone detection
H3_RESOLUTION=9
DETECT_MIN_READINGS=8
DETECT_WINDOW_MIN=30
DETECT_BAD_SHARE=0.7
DETECT_PERSIST_MIN=15
VERIFY_MIN_READINGS=5
VERIFY_STRONG_SHARE=0.7
VERIFY_REOPEN_SHARE=0.5
VERIFY_TIMEOUT_DAYS=7

# ESP32 Simulator
ESP32_SIMULATOR=true
ESP32_SIMULATOR_NODES=3
ESP32_SIMULATOR_INTERVAL_S=15

# Phone probe
TUNNEL_ENABLED=true
PROBE_INTERVAL_S=10
PROBE_SPEEDTEST_INTERVAL_S=60
PROBE_SPEEDTEST_MAX_BYTES=1000000
PROBE_WEAK_RTT_MS=400
PROBE_WEAK_DL_MBPS=2

# Initial data
SEED_DEMO_USERS=true
SEED_SAMPLE_DATA=true
EOF

# Copy to .env
cp .env.production .env

# Build frontend if needed
if [ ! -d "frontend/dist" ]; then
    echo -e "${YELLOW}Building frontend...${NC}"
    cd frontend
    npm install
    npm run build
    cd ..
fi

# Pull latest changes
echo -e "${YELLOW}Pulling latest changes...${NC}"
git pull origin main

# Build and start containers
echo -e "${YELLOW}Building and starting containers...${NC}"
docker-compose down -v 2>/dev/null || true
docker-compose build --no-cache
docker-compose up -d

# Wait for services to start
echo -e "${YELLOW}Waiting for services to start...${NC}"
sleep 10

# Check service health
echo -e "${GREEN}Checking service health...${NC}"
docker-compose ps

# Test API health
echo -e "${GREEN}Testing API health...${NC}"
curl -f http://localhost:8202/api/health || echo -e "${YELLOW}API not ready yet, waiting...${NC}"

echo ""
echo "=========================================="
echo -e "${GREEN}Deployment Complete!${NC}"
echo "=========================================="
echo ""
echo "Frontend URL: ${NETLIFY_URL}"
echo "Backend URL:  http://${EC2_IP}:8202"
echo "API Docs:     http://${EC2_IP}:8202/docs"
echo ""
echo "Demo credentials:"
echo "  user@signalscout.demo / Scout@2026"
echo "  engineer@signalscout.demo / Scout@2026"
echo "  admin@signalscout.demo / Scout@2026"
echo ""
echo "To view logs: docker-compose logs -f"
echo "To stop:      docker-compose down"
echo ""
