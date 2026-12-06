# SignalScout - Quick Start Guide

## 🚀 Running Locally (Development)

### Windows
1. **First time setup:**
   ```batch
   setup.bat
   ```

2. **Run the application:**
   ```batch
   run.bat
   ```

3. **Access:**
   - Dashboard: http://localhost:5202
   - API Docs: http://localhost:8202/docs

### Linux/MacOS
```bash
# Setup (first time only)
python3.11 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt
cd frontend && npm install && npm run build && cd ..

# Run
source venv/bin/activate
python scripts/launcher.py
```

---

## 🐳 Docker Deployment

### Prerequisites
- Docker Engine 20.10+
- Docker Compose 2.0+
- 2GB RAM minimum, 4GB recommended

### Quick Deploy (Windows)
```batch
deploy.bat
```

### Quick Deploy (Linux/MacOS)
```bash
chmod +x deploy.sh
./deploy.sh
```

### Manual Docker Commands

#### Development (SQLite, single container)
```bash
# Build and start
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

#### Production (PostgreSQL + Nginx)
```bash
# Build and start
docker-compose -f docker-compose.prod.yml up -d

# View logs
docker-compose -f docker-compose.prod.yml logs -f

# Stop
docker-compose -f docker-compose.prod.yml down
```

---

## 📋 Configuration

### Required Environment Variables

Before deploying, edit `.env` and set:

```env
# REQUIRED - Generate secure secret
JWT_SECRET=your-secure-random-string-here

# Your domain/IP
PUBLIC_API_URL=https://your-domain.com
DASHBOARD_URL=https://your-domain.com

# Disable demo data in production
SEED_DEMO_USERS=false
SEED_SAMPLE_DATA=false
```

### Generate JWT Secret
```bash
# Python
python -c "import secrets; print(secrets.token_urlsafe(48))"

# OpenSSL
openssl rand -base64 48
```

---

## 🌐 Cloud Deployment

### AWS EC2
```bash
# 1. Launch EC2 instance (t3.medium or larger)
# 2. Connect via SSH
ssh -i your-key.pem ec2-user@your-instance-ip

# 3. Install Docker
sudo yum update -y
sudo yum install docker git -y
sudo service docker start
sudo usermod -a -G docker ec2-user

# 4. Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 5. Deploy
git clone <your-repo>
cd 8.ProjectCode
cp .env.production .env
nano .env  # Edit configuration
docker-compose -f docker-compose.prod.yml up -d
```

### DigitalOcean
```bash
# 1. Create Droplet (4GB RAM, Docker image)
# 2. SSH into droplet
# 3. Clone and deploy
git clone <your-repo>
cd 8.ProjectCode
cp .env.production .env
nano .env  # Edit configuration
docker-compose -f docker-compose.prod.yml up -d
```

### Google Cloud Run
```bash
# Build and push
docker build -t gcr.io/YOUR-PROJECT-ID/signalscout:latest .
docker push gcr.io/YOUR-PROJECT-ID/signalscout:latest

# Deploy
gcloud run deploy signalscout \
  --image gcr.io/YOUR-PROJECT-ID/signalscout:latest \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

---

## 🔒 HTTPS Setup (Nginx)

### Using Let's Encrypt (Free SSL)
```bash
# Install Certbot
sudo apt-get update
sudo apt-get install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal (already set up by certbot)
sudo certbot renew --dry-run
```

### Manual SSL Certificate
1. Place certificates in `./ssl/` directory:
   - `cert.pem` - SSL certificate
   - `key.pem` - Private key

2. Update `nginx.conf`:
```nginx
server {
    listen 443 ssl http2;
    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;
    # ... rest of config
}
```

3. Update `docker-compose.prod.yml` to mount certificates:
```yaml
nginx:
  volumes:
    - ./nginx.conf:/etc/nginx/nginx.conf:ro
    - ./ssl/cert.pem:/etc/nginx/ssl/cert.pem:ro
    - ./ssl/key.pem:/etc/nginx/ssl/key.pem:ro
```

---

## 📊 Monitoring

### Health Check
```bash
# Check if service is running
curl http://localhost:8202/api/health
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f signalscout

# Last 100 lines
docker-compose logs --tail=100 signalscout
```

### Resource Usage
```bash
# Docker stats
docker stats signalscout-app

# Disk usage
docker system df
```

---

## 🔄 Updates and Maintenance

### Update Application
```bash
# Pull latest code
git pull

# Rebuild and restart
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Backup Database
```bash
# SQLite backup
docker-compose exec signalscout cp /app/data/app.db /app/data/backup.db
cp ./data/app.db ./backups/app.db.$(date +%Y%m%d-%H%M%S)

# PostgreSQL backup
docker-compose exec postgres pg_dump -U signalscout signalscout > backup.sql
```

### Restore Database
```bash
# SQLite restore
cp ./backups/app.db.YYYYMMDD-HHMMSS ./data/app.db
docker-compose restart signalscout

# PostgreSQL restore
docker-compose exec -T postgres psql -U signalscout signalscout < backup.sql
```

---

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Windows
netstat -ano | findstr :8202
taskkill /PID <process-id> /F

# Linux/MacOS
lsof -i :8202
kill -9 <process-id>
```

### Container Won't Start
```bash
# Check logs
docker-compose logs signalscout

# Remove and recreate
docker-compose down -v
docker-compose up -d
```

### Database Locked
```bash
# Stop all containers
docker-compose down

# Remove lock files
rm -f ./data/app.db-shm ./data/app.db-wal

# Restart
docker-compose up -d
```

### High Memory Usage
- Reduce `ESP32_SIMULATOR_NODES` in `.env`
- Use PostgreSQL instead of SQLite
- Increase server resources
- Check logs for memory leaks

---

## 📚 Documentation

- **Full Deployment Guide:** See `DEPLOYMENT.md`
- **API Documentation:** http://localhost:8202/docs
- **Configuration Reference:** See `.env.example`

---

## 🆘 Support

For issues:
1. Check logs: `docker-compose logs -f`
2. Verify `.env` configuration
3. Check port availability
4. Review documentation

---

## 📝 Demo Accounts

Default credentials (change in production):
- **User:** `user@signalscout.demo` / `Scout@2026`
- **Engineer:** `engineer@signalscout.demo` / `Scout@2026`
- **Admin:** `admin@signalscout.demo` / `Scout@2026`

**⚠️ Disable demo accounts in production:**
```env
SEED_DEMO_USERS=false
```
