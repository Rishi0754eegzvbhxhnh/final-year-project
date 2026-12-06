# SignalScout Deployment Guide

This guide covers deploying SignalScout to production using Docker.

## Prerequisites

- Docker Engine 20.10+
- Docker Compose 2.0+
- 2GB RAM minimum, 4GB recommended
- 10GB disk space

## Quick Start (Docker)

1. **Clone and prepare environment:**
   ```bash
   git clone <repository-url>
   cd 8.ProjectCode
   cp .env.production .env
   ```

2. **Configure environment variables:**
   Edit `.env` and set at minimum:
   - `JWT_SECRET` - Generate with: `python -c "import secrets; print(secrets.token_urlsafe(48))"`
   - `PUBLIC_API_URL` - Your public API URL
   - `DASHBOARD_URL` - Your dashboard URL
   - Disable demo data: `SEED_DEMO_USERS=false`, `SEED_SAMPLE_DATA=false`

3. **Build and start:**
   ```bash
   docker-compose up -d
   ```

4. **Check status:**
   ```bash
   docker-compose ps
   docker-compose logs -f
   ```

5. **Access the application:**
   - Dashboard: http://localhost:8202
   - API Docs: http://localhost:8202/docs

## Production Deployment Options

### Option 1: Docker Compose (Recommended for single server)

```bash
# Build the image
docker-compose build

# Start in detached mode
docker-compose up -d

# View logs
docker-compose logs -f signalscout

# Stop
docker-compose down

# Stop and remove volumes (clean restart)
docker-compose down -v
```

### Option 2: Docker without Compose

```bash
# Build
docker build -t signalscout:latest .

# Run
docker run -d \
  --name signalscout \
  -p 8202:8202 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/models:/app/models \
  --env-file .env \
  --restart unless-stopped \
  signalscout:latest

# Check logs
docker logs -f signalscout

# Stop
docker stop signalscout
docker rm signalscout
```

### Option 3: Cloud Deployment

#### AWS (EC2 + Docker)
```bash
# 1. Launch EC2 instance (t3.medium or larger)
# 2. Install Docker
sudo yum update -y
sudo yum install docker -y
sudo service docker start
sudo usermod -a -G docker ec2-user

# 3. Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 4. Clone repo and deploy
git clone <repo-url>
cd 8.ProjectCode
cp .env.production .env
# Edit .env with production values
docker-compose up -d
```

#### DigitalOcean (Droplet + Docker)
```bash
# 1. Create Droplet (4GB RAM recommended)
# 2. SSH into droplet
# 3. Install Docker (usually pre-installed on Docker droplet)
# 4. Deploy as shown above
```

#### Google Cloud Platform (Cloud Run)
```bash
# 1. Build and tag image
docker build -t gcr.io/YOUR-PROJECT-ID/signalscout:latest .

# 2. Push to GCR
docker push gcr.io/YOUR-PROJECT-ID/signalscout:latest

# 3. Deploy to Cloud Run
gcloud run deploy signalscout \
  --image gcr.io/YOUR-PROJECT-ID/signalscout:latest \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="JWT_SECRET=your-secret-here"
```

## Reverse Proxy Setup (Nginx)

For production, run behind Nginx for HTTPS:

```nginx
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://localhost:8202;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

## Database Options

### SQLite (Default)
- Suitable for small to medium deployments
- No additional setup required
- Stored in `./data/app.db`

### PostgreSQL (Recommended for production)
1. Add PostgreSQL to `docker-compose.yml`:
```yaml
services:
  postgres:
    image: postgres:15-alpine
    container_name: signalscout-db
    restart: unless-stopped
    environment:
      - POSTGRES_DB=signalscout
      - POSTGRES_USER=signalscout
      - POSTGRES_PASSWORD=your-secure-password
    volumes:
      - postgres-data:/var/lib/postgresql/data
    networks:
      - signalscout-network

volumes:
  postgres-data:
```

2. Update `.env`:
```env
DATABASE_URL=postgresql://signalscout:your-secure-password@postgres:5432/signalscout
```

## Monitoring & Maintenance

### Health Checks
```bash
# Check if service is healthy
curl http://localhost:8202/api/health

# Docker health status
docker inspect --format='{{.State.Health.Status}}' signalscout
```

### Logs
```bash
# Application logs
docker-compose logs -f signalscout

# Specific time range
docker-compose logs --since 1h signalscout

# Save logs to file
docker-compose logs signalscout > signalscout.log
```

### Backups
```bash
# Backup database
docker-compose exec signalscout cp /app/data/app.db /app/data/app.db.backup

# Or from host
cp ./data/app.db ./data/app.db.backup-$(date +%Y%m%d-%H%M%S)

# Automated backup (add to crontab)
0 2 * * * cd /path/to/8.ProjectCode && cp ./data/app.db ./data/backups/app.db.$(date +\%Y\%m\%d)
```

### Updates
```bash
# Pull latest code
git pull

# Rebuild and restart
docker-compose down
docker-compose build --no-cache
docker-compose up -d

# Check logs
docker-compose logs -f
```

## Scaling

### Horizontal Scaling
For high traffic, use a load balancer with multiple instances:

```yaml
version: '3.8'
services:
  signalscout:
    # ... existing config ...
    deploy:
      replicas: 3
  
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - signalscout
```

### Resource Limits
```yaml
services:
  signalscout:
    # ... existing config ...
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          cpus: '1'
          memory: 2G
```

## Security Checklist

- [ ] Generate strong JWT_SECRET
- [ ] Disable demo users (SEED_DEMO_USERS=false)
- [ ] Enable HTTPS with valid SSL certificate
- [ ] Configure CORS_ORIGINS properly
- [ ] Use PostgreSQL for production
- [ ] Regular database backups
- [ ] Keep Docker images updated
- [ ] Monitor logs for suspicious activity
- [ ] Use firewall rules to restrict access
- [ ] Enable rate limiting in Nginx

## Troubleshooting

### Container won't start
```bash
# Check logs
docker-compose logs signalscout

# Check if port is in use
netstat -tulpn | grep 8202

# Remove old containers
docker-compose down -v
docker-compose up -d
```

### Database locked errors
```bash
# Stop all containers
docker-compose down

# Backup and remove lock
cp ./data/app.db ./data/app.db.backup
rm -f ./data/app.db-shm ./data/app.db-wal

# Restart
docker-compose up -d
```

### High memory usage
- Check ML models are not loading repeatedly
- Reduce ESP32_SIMULATOR_NODES if enabled
- Consider using PostgreSQL instead of SQLite
- Increase server resources

## Support

For issues:
1. Check logs: `docker-compose logs -f`
2. Verify environment variables in `.env`
3. Ensure all required ports are accessible
4. Check disk space: `df -h`
5. Review this documentation

## Performance Tips

1. **Use PostgreSQL** for production (better concurrency)
2. **Enable caching** with Redis (future enhancement)
3. **Optimize ML models** - load only needed models
4. **CDN for static assets** if serving globally
5. **Monitor resource usage** and scale accordingly
