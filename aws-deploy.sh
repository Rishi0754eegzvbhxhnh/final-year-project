#!/bin/bash
# SignalScout AWS Deployment Script
# This script deploys SignalScout to AWS EC2

set -e

echo "============================================"
echo "SignalScout AWS Deployment Script"
echo "============================================"
echo ""

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI is not installed."
    echo "Install it with: pip install awscli"
    echo "Or visit: https://aws.amazon.com/cli/"
    exit 1
fi

# Check if AWS credentials are configured
if ! aws sts get-caller-identity &> /dev/null; then
    echo "❌ AWS credentials not configured."
    echo "Run: aws configure"
    exit 1
fi

echo "✓ AWS CLI configured"
echo ""

# Get deployment parameters
read -p "Enter EC2 instance type (default: t3.medium): " INSTANCE_TYPE
INSTANCE_TYPE=${INSTANCE_TYPE:-t3.medium}

read -p "Enter AWS region (default: us-east-1): " AWS_REGION
AWS_REGION=${AWS_REGION:-us-east-1}

read -p "Enter your key pair name (for SSH access): " KEY_NAME
if [ -z "$KEY_NAME" ]; then
    echo "❌ Key pair name is required"
    exit 1
fi

read -p "Enter your domain name (optional, leave empty for IP access): " DOMAIN_NAME

echo ""
echo "Deployment Configuration:"
echo "  Instance Type: $INSTANCE_TYPE"
echo "  Region: $AWS_REGION"
echo "  Key Pair: $KEY_NAME"
echo "  Domain: ${DOMAIN_NAME:-None (will use public IP)}"
echo ""
read -p "Proceed with deployment? (yes/no): " CONFIRM
if [ "$CONFIRM" != "yes" ]; then
    echo "Deployment cancelled"
    exit 0
fi

echo ""
echo "🚀 Starting AWS deployment..."

# Create security group
echo "Creating security group..."
SG_NAME="signalscout-sg-$(date +%s)"
SG_ID=$(aws ec2 create-security-group \
    --group-name "$SG_NAME" \
    --description "Security group for SignalScout" \
    --region "$AWS_REGION" \
    --output text --query 'GroupId')

echo "✓ Security group created: $SG_ID"

# Add security group rules
echo "Configuring firewall rules..."
aws ec2 authorize-security-group-ingress \
    --group-id "$SG_ID" \
    --protocol tcp --port 22 --cidr 0.0.0.0/0 \
    --region "$AWS_REGION" > /dev/null

aws ec2 authorize-security-group-ingress \
    --group-id "$SG_ID" \
    --protocol tcp --port 80 --cidr 0.0.0.0/0 \
    --region "$AWS_REGION" > /dev/null

aws ec2 authorize-security-group-ingress \
    --group-id "$SG_ID" \
    --protocol tcp --port 443 --cidr 0.0.0.0/0 \
    --region "$AWS_REGION" > /dev/null

aws ec2 authorize-security-group-ingress \
    --group-id "$SG_ID" \
    --protocol tcp --port 8202 --cidr 0.0.0.0/0 \
    --region "$AWS_REGION" > /dev/null

echo "✓ Firewall rules configured (SSH, HTTP, HTTPS, API)"

# Get latest Amazon Linux 2023 AMI
echo "Finding latest Amazon Linux 2023 AMI..."
AMI_ID=$(aws ec2 describe-images \
    --owners amazon \
    --filters "Name=name,Values=al2023-ami-*-x86_64" "Name=state,Values=available" \
    --query 'sort_by(Images, &CreationDate)[-1].ImageId' \
    --output text \
    --region "$AWS_REGION")

echo "✓ Using AMI: $AMI_ID"

# Create user data script
cat > /tmp/user-data.sh << 'EOF'
#!/bin/bash
# SignalScout EC2 initialization script

set -e
exec > >(tee /var/log/signalscout-setup.log)
exec 2>&1

echo "Starting SignalScout setup on EC2..."

# Update system
yum update -y

# Install Docker
yum install -y docker git
systemctl start docker
systemctl enable docker
usermod -a -G docker ec2-user

# Install Docker Compose
curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" \
    -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose
ln -sf /usr/local/bin/docker-compose /usr/bin/docker-compose

# Wait for Docker to be fully ready
sleep 5

# Clone repository (placeholder - update with your repo)
# git clone https://github.com/your-username/signalscout.git /home/ec2-user/signalscout

# Create deployment directory
mkdir -p /home/ec2-user/signalscout
cd /home/ec2-user/signalscout

# Create basic .env file (user will need to update)
cat > .env << 'ENVEOF'
# SignalScout Production Configuration
JWT_SECRET=CHANGE_THIS_IMMEDIATELY_ON_FIRST_LOGIN
BACKEND_PORT=8202
BACKEND_HOST=0.0.0.0
PUBLIC_API_URL=http://INSTANCE_PUBLIC_IP:8202
DASHBOARD_URL=http://INSTANCE_PUBLIC_IP:8202
CORS_ORIGINS=
DATABASE_URL=sqlite:///data/app.db
SEED_DEMO_USERS=true
SEED_SAMPLE_DATA=true
ESP32_SIMULATOR=true
ESP32_SIMULATOR_NODES=3
TUNNEL_ENABLED=false
ENVEOF

chown -R ec2-user:ec2-user /home/ec2-user/signalscout

echo "✓ SignalScout setup complete!"
echo "Connect via SSH to complete setup and upload your application files"
EOF

# Launch EC2 instance
echo "Launching EC2 instance..."
INSTANCE_ID=$(aws ec2 run-instances \
    --image-id "$AMI_ID" \
    --instance-type "$INSTANCE_TYPE" \
    --key-name "$KEY_NAME" \
    --security-group-ids "$SG_ID" \
    --user-data file:///tmp/user-data.sh \
    --region "$AWS_REGION" \
    --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=SignalScout},{Key=Application,Value=SignalScout}]" \
    --block-device-mappings "[{\"DeviceName\":\"/dev/xvda\",\"Ebs\":{\"VolumeSize\":30,\"VolumeType\":\"gp3\"}}]" \
    --query 'Instances[0].InstanceId' \
    --output text)

echo "✓ EC2 instance launched: $INSTANCE_ID"

# Wait for instance to be running
echo "Waiting for instance to start..."
aws ec2 wait instance-running --instance-ids "$INSTANCE_ID" --region "$AWS_REGION"

# Get public IP
PUBLIC_IP=$(aws ec2 describe-instances \
    --instance-ids "$INSTANCE_ID" \
    --region "$AWS_REGION" \
    --query 'Reservations[0].Instances[0].PublicIpAddress' \
    --output text)

echo ""
echo "============================================"
echo "✓ AWS Deployment Complete!"
echo "============================================"
echo ""
echo "Instance Details:"
echo "  Instance ID: $INSTANCE_ID"
echo "  Public IP: $PUBLIC_IP"
echo "  Region: $AWS_REGION"
echo "  Security Group: $SG_ID"
echo ""
echo "Next Steps:"
echo "1. Wait 2-3 minutes for instance initialization"
echo ""
echo "2. Connect via SSH:"
echo "   ssh -i ~/.ssh/$KEY_NAME.pem ec2-user@$PUBLIC_IP"
echo ""
echo "3. Upload your application:"
echo "   scp -i ~/.ssh/$KEY_NAME.pem -r . ec2-user@$PUBLIC_IP:~/signalscout/"
echo ""
echo "4. On the server, complete setup:"
echo "   cd ~/signalscout"
echo "   # Edit .env with your configuration"
echo "   nano .env"
echo "   # Update PUBLIC_API_URL and DASHBOARD_URL with $PUBLIC_IP"
echo "   # Generate secure JWT_SECRET"
echo "   docker-compose -f docker-compose.prod.yml up -d"
echo ""
echo "5. Access your application:"
echo "   http://$PUBLIC_IP"
echo ""
if [ ! -z "$DOMAIN_NAME" ]; then
echo "6. Configure DNS:"
echo "   Point $DOMAIN_NAME to $PUBLIC_IP"
echo ""
echo "7. Set up SSL (after DNS propagates):"
echo "   ssh -i ~/.ssh/$KEY_NAME.pem ec2-user@$PUBLIC_IP"
echo "   sudo yum install -y certbot"
echo "   sudo certbot --nginx -d $DOMAIN_NAME"
echo ""
fi
echo "To view initialization logs:"
echo "   ssh -i ~/.ssh/$KEY_NAME.pem ec2-user@$PUBLIC_IP 'sudo tail -f /var/log/signalscout-setup.log'"
echo ""
echo "To terminate this instance later:"
echo "   aws ec2 terminate-instances --instance-ids $INSTANCE_ID --region $AWS_REGION"
echo ""
echo "Save these details for future reference!"
echo "============================================"

# Save deployment info
cat > aws-deployment-info.txt << INFOEOF
SignalScout AWS Deployment Information
Generated: $(date)

Instance ID: $INSTANCE_ID
Public IP: $PUBLIC_IP
Region: $AWS_REGION
Security Group: $SG_ID
Key Pair: $KEY_NAME
Instance Type: $INSTANCE_TYPE
Domain: ${DOMAIN_NAME:-None}

SSH Command:
ssh -i ~/.ssh/$KEY_NAME.pem ec2-user@$PUBLIC_IP

Upload Command:
scp -i ~/.ssh/$KEY_NAME.pem -r . ec2-user@$PUBLIC_IP:~/signalscout/

Terminate Command:
aws ec2 terminate-instances --instance-ids $INSTANCE_ID --region $AWS_REGION

Application URLs:
http://$PUBLIC_IP (HTTP)
http://$PUBLIC_IP:8202/docs (API Documentation)
INFOEOF

echo "✓ Deployment information saved to: aws-deployment-info.txt"
