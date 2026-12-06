# SignalScout AWS Deployment Guide

Complete guide for deploying SignalScout to Amazon Web Services (AWS).

## Prerequisites

1. **AWS Account** - Sign up at https://aws.amazon.com
2. **AWS CLI** - Install and configure:
   ```bash
   # Install AWS CLI
   pip install awscli
   
   # Configure credentials
   aws configure
   # Enter: Access Key ID, Secret Access Key, Default region, Output format
   ```
3. **SSH Key Pair** - Create in AWS EC2 console or use existing
4. **Domain Name** (Optional) - For custom domain and SSL

---

## Deployment Options

### Option 1: Automated Deployment Script (Recommended)

The easiest way to deploy SignalScout to AWS.

```bash
# Make script executable
chmod +x aws-deploy.sh

# Run deployment
./aws-deploy.sh
```

The script will:
- ✅ Create security group with proper firewall rules
- ✅ Launch EC2 instance (t3.medium by default)
- ✅ Install Docker and Docker Compose
- ✅ Set up initial configuration
- ✅ Provide SSH access instructions

**Follow the prompts** and save the output for access details.

---

### Option 2: Manual AWS Console Deployment

#### Step 1: Launch EC2 Instance

1. **Go to EC2 Dashboard** - https://console.aws.amazon.com/ec2/
2. **Click "Launch Instance"**
3. **Configure Instance:**
   - **Name:** SignalScout
   - **AMI:** Amazon Linux 2023 (or Ubuntu 22.04)
   - **Instance Type:** t3.medium (minimum) or t3.large (recommended)
   - **Key Pair:** Select existing or create new
   - **Network Settings:**
     - Allow SSH (port 22) from your IP
     - Allow HTTP (port 80) from anywhere
     - Allow HTTPS (port 443) from anywhere
     - Allow Custom TCP (port 8202) from anywhere
   - **Storage:** 30 GB gp3
4. **Click "Launch Instance"**

#### Step 2: Connect to Instance

```bash
# Get public IP from EC2 console
ssh -i ~/.ssh/your-key.pem ec2-user@YOUR_PUBLIC_IP
```

#### Step 3: Install Docker

**For Amazon Linux 2023:**
```bash
# Update system
sudo yum update -y

# Install Docker
sudo yum install -y docker git
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -a -G docker ec2-user

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" \
    -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Log out and back in for group changes to take effect
exit
```

**For Ubuntu 22.04:**
```bash
# Update system
sudo apt-get update
sudo apt-get upgrade -y

# Install Docker
sudo apt-get install -y docker.io docker-compose git
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -a -G docker ubuntu

# Log out and back in
exit
```

#### Step 4: Upload Application

**From your local machine:**
```bash
# Package the application
tar -czf signalscout.tar.gz \
    backend/ frontend/dist/ data/ models/ scripts/ ml/ \
    docker-compose.prod.yml Dockerfile nginx.conf \
    .env.production .dockerignore

# Upload to EC2
scp -i ~/.ssh/your-key.pem signalscout.tar.gz ec2-user@YOUR_PUBLIC_IP:~/

# Connect and extract
ssh -i ~/.ssh/your-key.pem ec2-user@YOUR_PUBLIC_IP
mkdir signalscout && cd signalscout
tar -xzf ../signalscout.tar.gz
```

#### Step 5: Configure Environment

```bash
cd ~/signalscout
cp .env.production .env
nano .env
```

**Update these values:**
```env
# Generate secure secret
JWT_SECRET=<run: python3 -c "import secrets; print(secrets.token_urlsafe(48))">

# Update with your EC2 public IP or domain
PUBLIC_API_URL=http://YOUR_PUBLIC_IP
DASHBOARD_URL=http://YOUR_PUBLIC_IP

# Production settings
SEED_DEMO_USERS=false
SEED_SAMPLE_DATA=false
ESP32_SIMULATOR=false

# Database (use PostgreSQL for production)
DATABASE_URL=sqlite:///data/app.db

# Optional: Add Telegram, Email, Gemini keys
TELEGRAM_BOT_TOKEN=your_token_here
GEMINI_API_KEY=your_key_here
```

#### Step 6: Deploy with Docker

```bash
# Build and start
docker-compose -f docker-compose.prod.yml up -d

# Check logs
docker-compose -f docker-compose.prod.yml logs -f

# Verify services
docker-compose -f docker-compose.prod.yml ps
```

#### Step 7: Access Application

Open browser: **http://YOUR_PUBLIC_IP**

---

## SSL/HTTPS Setup (Recommended for Production)

### Option A: Let's Encrypt (Free SSL)

1. **Point domain to EC2 IP** in your DNS provider
2. **Wait for DNS propagation** (5-30 minutes)
3. **Install Certbot:**

```bash
# Amazon Linux 2023
sudo yum install -y certbot python3-certbot-nginx

# Ubuntu
sudo apt-get install -y certbot python3-certbot-nginx
```

4. **Get certificate:**

```bash
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

5. **Update .env:**

```env
PUBLIC_API_URL=https://your-domain.com
DASHBOARD_URL=https://your-domain.com
CORS_ORIGINS=https://your-domain.com
```

6. **Restart application:**

```bash
docker-compose -f docker-compose.prod.yml restart
```

### Option B: AWS Certificate Manager + Application Load Balancer

For enterprise deployment with auto-scaling:

1. **Request certificate** in AWS Certificate Manager
2. **Create Application Load Balancer**
3. **Configure target group** pointing to EC2 instance port 8202
4. **Add HTTPS listener** with ACM certificate
5. **Update security groups**

---

## Alternative AWS Deployment Methods

### AWS ECS (Elastic Container Service)

**Benefits:** Auto-scaling, managed containers, high availability

```bash
# 1. Create ECR repository
aws ecr create-repository --repository-name signalscout

# 2. Build and push image
docker build -t signalscout:latest .
aws ecr get-login-password | docker login --username AWS --password-stdin YOUR_ECR_URL
docker tag signalscout:latest YOUR_ECR_URL/signalscout:latest
docker push YOUR_ECR_URL/signalscout:latest

# 3. Create ECS cluster
aws ecs create-cluster --cluster-name signalscout-cluster

# 4. Create task definition (use AWS Console or CLI)
# 5. Create service to run tasks
```

### AWS Elastic Beanstalk

**Benefits:** Fully managed, easy deployment, auto-scaling

```bash
# 1. Install EB CLI
pip install awsebcli

# 2. Initialize application
eb init -p docker signalscout

# 3. Create environment
eb create signalscout-prod

# 4. Deploy
eb deploy

# 5. Open application
eb open
```

### AWS Lightsail (Simplest)

**Benefits:** Fixed pricing, simplified management, good for small deployments

1. Go to https://lightsail.aws.amazon.com/
2. Create instance:
   - **Platform:** Linux/Unix
   - **Blueprint:** OS Only > Amazon Linux 2023
   - **Instance Plan:** $20/month (4 GB RAM, 2 vCPUs)
   - **Name:** signalscout
3. Follow the same manual deployment steps as EC2

---

## Cost Estimation

### EC2 Costs (Monthly)

| Instance Type | vCPU | RAM | Storage | Est. Cost |
|--------------|------|-----|---------|-----------|
| t3.medium    | 2    | 4GB | 30GB    | ~$30      |
| t3.large     | 2    | 8GB | 30GB    | ~$60      |
| t3.xlarge    | 4    | 16GB| 50GB    | ~$120     |

**Additional costs:**
- Data transfer: $0.09/GB (after 100GB free tier)
- Load Balancer: $20/month (optional)
- RDS PostgreSQL: $15-50/month (optional)
- Domain + SSL: Free (Let's Encrypt) or $12-15/year

**Total estimated cost:** $30-80/month for small to medium deployment

---

## Production Checklist

- [ ] Use t3.medium or larger instance
- [ ] Enable CloudWatch monitoring
- [ ] Set up automatic backups (EBS snapshots)
- [ ] Configure SSL/HTTPS
- [ ] Use PostgreSQL instead of SQLite
- [ ] Set strong JWT_SECRET
- [ ] Disable demo accounts (SEED_DEMO_USERS=false)
- [ ] Configure Email/Telegram notifications
- [ ] Set up custom domain
- [ ] Configure CloudWatch alarms
- [ ] Enable automated backups
- [ ] Review security group rules
- [ ] Set up CloudWatch logs
- [ ] Configure auto-restart on failure

---

## Monitoring & Maintenance

### CloudWatch Monitoring

```bash
# Install CloudWatch agent
wget https://s3.amazonaws.com/amazoncloudwatch-agent/amazon_linux/amd64/latest/amazon-cloudwatch-agent.rpm
sudo rpm -U ./amazon-cloudwatch-agent.rpm

# Configure agent
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-config-wizard
```

### Automated Backups

```bash
# Add to crontab (runs daily at 2 AM)
crontab -e

# Add this line:
0 2 * * * cd /home/ec2-user/signalscout && docker-compose exec -T postgres pg_dump -U signalscout signalscout > /home/ec2-user/backups/db_$(date +\%Y\%m\%d).sql
```

### Application Updates

```bash
# 1. Backup current state
cd ~/signalscout
./backup.sh

# 2. Pull latest code
git pull

# 3. Rebuild and restart
docker-compose -f docker-compose.prod.yml down
docker-compose -f docker-compose.prod.yml build --no-cache
docker-compose -f docker-compose.prod.yml up -d

# 4. Verify
docker-compose -f docker-compose.prod.yml logs -f
```

---

## Troubleshooting

### Cannot connect to instance
```bash
# Check security group allows SSH from your IP
aws ec2 describe-security-groups --group-ids sg-xxxxx

# Check instance is running
aws ec2 describe-instances --instance-ids i-xxxxx
```

### Docker not running
```bash
# Start Docker
sudo systemctl start docker
sudo systemctl status docker

# Check if user is in docker group
groups
```

### Application not accessible
```bash
# Check if containers are running
docker-compose ps

# Check logs
docker-compose logs -f

# Check if port 8202 is listening
sudo netstat -tulpn | grep 8202
```

### High CPU/Memory usage
```bash
# Check resource usage
top
docker stats

# Reduce simulator nodes in .env
ESP32_SIMULATOR_NODES=1
```

---

## Scaling for High Traffic

### Vertical Scaling (Larger Instance)

```bash
# Stop instance
aws ec2 stop-instances --instance-ids i-xxxxx

# Change instance type
aws ec2 modify-instance-attribute \
    --instance-id i-xxxxx \
    --instance-type "{\"Value\": \"t3.xlarge\"}"

# Start instance
aws ec2 start-instances --instance-ids i-xxxxx
```

### Horizontal Scaling (Multiple Instances + Load Balancer)

1. Create AMI from working instance
2. Launch additional instances from AMI
3. Create Application Load Balancer
4. Add instances to target group
5. Use RDS PostgreSQL (shared database)
6. Configure session stickiness

---

## Security Best Practices

1. **Keep system updated:**
   ```bash
   sudo yum update -y
   ```

2. **Restrict SSH access** to your IP only
3. **Use IAM roles** instead of access keys
4. **Enable CloudTrail** for audit logs
5. **Use AWS Secrets Manager** for sensitive data
6. **Regular security audits:**
   ```bash
   # Install security scanner
   sudo yum install -y lynis
   sudo lynis audit system
   ```

7. **Enable AWS GuardDuty** for threat detection
8. **Use VPC** with private subnets for database

---

## Useful Commands

```bash
# View application logs
docker-compose logs -f signalscout

# Restart application
docker-compose restart

# Check disk space
df -h

# Check memory usage
free -h

# Check active connections
sudo netstat -an | grep :8202 | wc -l

# View error logs
docker-compose logs signalscout | grep ERROR

# Database size
du -sh data/app.db

# Backup database
./backup.sh
```

---

## Support

For AWS-specific issues:
- AWS Support: https://console.aws.amazon.com/support/
- AWS Documentation: https://docs.aws.amazon.com/
- AWS Forums: https://forums.aws.amazon.com/

For SignalScout issues:
- Check logs: `docker-compose logs -f`
- Review documentation: `README.md`, `DEPLOYMENT.md`
- Check deployment checklist: `DEPLOYMENT_CHECKLIST.md`

---

## Clean Up (Delete Everything)

To avoid charges, terminate all resources:

```bash
# Terminate EC2 instance
aws ec2 terminate-instances --instance-ids i-xxxxx

# Delete security group (wait for instance to terminate)
aws ec2 delete-security-group --group-id sg-xxxxx

# Delete EBS snapshots
aws ec2 describe-snapshots --owner-ids self
aws ec2 delete-snapshot --snapshot-id snap-xxxxx
```

---

**Deployment complete! Your SignalScout application should now be running on AWS.**
