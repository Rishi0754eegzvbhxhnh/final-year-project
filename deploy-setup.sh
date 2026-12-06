#!/bin/bash

echo "========================================"
echo "SignalScout AWS Deployment Setup"
echo "========================================"

# Step 1: Start Docker
echo ""
echo "Step 1: Starting Docker..."
sudo systemctl start docker

# Step 2: Enable Docker on boot
echo "Step 2: Enabling Docker on startup..."
sudo systemctl enable docker

# Step 3: Add user to docker group
echo "Step 3: Adding ec2-user to docker group..."
sudo usermod -a -G docker ec2-user

# Step 4: Clone repository
echo "Step 4: Cloning repository..."
cd ~
git clone https://github.com/Rishi0754eegzvbhxhnh/final-year-project.git
cd final-year-project

# Step 5: Create environment file
echo "Step 5: Creating environment file..."
cp .env.production .env

# Step 6: Update environment file with your IP
echo "Step 6: Updating environment variables..."
# You need to edit .env manually with your IP address

# Step 7: Build Docker images
echo "Step 7: Building Docker images (this takes 5-10 minutes)..."
docker-compose -f docker-compose.prod.yml build

# Step 8: Start services
echo "Step 8: Starting services..."
docker-compose -f docker-compose.prod.yml up -d

# Step 9: Check status
echo ""
echo "========================================"
echo "Deployment Status"
echo "========================================"
sleep 5
docker-compose -f docker-compose.prod.yml ps

echo ""
echo "========================================"
echo "Done!"
echo "========================================"
echo ""
echo "Access your app at:"
echo "http://ec2-13-239-148-84.ap-southeast-2.compute.amazonaws.com"
echo ""
echo "Demo login:"
echo "Email: user@signalscout.demo"
echo "Password: Scout@2026"
echo ""
