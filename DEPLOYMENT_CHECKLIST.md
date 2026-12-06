# SignalScout Deployment Checklist

Use this checklist to ensure a smooth production deployment.

## 📋 Pre-Deployment Checklist

### 1. Environment Setup
- [ ] Copy `.env.production` to `.env`
- [ ] Generate secure JWT_SECRET: `python -c "import secrets; print(secrets.token_urlsafe(48))"`
- [ ] Set `PUBLIC_API_URL` to your domain (e.g., `https://api.signalscout.com`)
- [ ] Set `DASHBOARD_URL` to your domain (e.g., `https://signalscout.com`)
- [ ] Set `CORS_ORIGINS` if needed (comma-separated domains)
- [ ] Configure `POSTGRES_PASSWORD` for production database
- [ ] Disable demo data: `SEED_DEMO_USERS=false`, `SEED_SAMPLE_DATA=false`
- [ ] Disable simulator: `ESP32_SIMULATOR=false` (unless needed)

### 2. External Services (Optional)
- [ ] Get Telegram Bot Token from @BotFather (if using Telegram notifications)
- [ ] Get Telegram Chat ID using `python scripts/check_env.py --telegram-chat-id`
- [ ] Set up Gmail App Password (if using email notifications)
- [ ] Get OpenCellID API key (if using cell tower data)
- [ ] Get Gemini API key (if using AI summaries)
- [ ] Configure Kaggle credentials (if needed)

### 3. Infrastructure
- [ ] Server/VPS with minimum 2GB RAM (4GB recommended)
- [ ] 10GB disk space available
- [ ] Docker Engine 20.10+ installed
- [ ] Docker Compose 2.0+ installed
- [ ] Ports 80 and 443 available (or custom ports configured)
- [ ] Domain name pointed to server IP (if using domain)
- [ ] Firewall configured to allow HTTP/HTTPS traffic

### 4. SSL/HTTPS
- [ ] Obtain SSL certificate (Let's Encrypt, Cloudflare, or commercial)
- [ ] Place certificates in `./ssl/` directory
  - `cert.pem` - SSL certificate
  - `key.pem` - Private key
- [ ] Update `nginx.conf` for HTTPS
- [ ] Update `docker-compose.prod.yml` to mount SSL certificates

## 🚀 Deployment Steps

### Option A: Using Deploy Script (Recommended)

**Windows:**
```batch
deploy.bat
```
Choose option 2 for production deployment.

**Linux/MacOS:**
```bash
chmod +x deploy.sh
./deploy.sh
```
Choose option 2 for production deployment.

### Option B: Manual Deployment

1. **Build containers:**
   ```bash
   docker-compose -f docker-compose.prod.yml build
   ```

2. **Start services:**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

3. **Verify services are running:**
   ```bash
   docker-compose -f docker-compose.prod.yml ps
   ```

4. **Check logs:**
   ```bash
   docker-compose -f docker-compose.prod.yml logs -f
   ```

5. **Test health endpoint:**
   ```bash
   curl http://localhost/api/health
   ```

## ✅ Post-Deployment Verification

### 1. Service Health
- [ ] All containers are running: `docker-compose ps`
- [ ] Health check passing: `curl http://localhost/api/health`
- [ ] No errors in logs: `docker-compose logs --tail=100`
- [ ] Database initialized successfully
- [ ] ML models loaded correctly

### 2. Application Access
- [ ] Dashboard accessible at your domain
- [ ] API documentation accessible at `/docs`
- [ ] Can create new user account
- [ ] Can login successfully
- [ ] API endpoints responding correctly

### 3. Functionality Tests
- [ ] User registration works
- [ ] Login/logout works
- [ ] Map loads correctly
- [ ] Can view sample data (if enabled)
- [ ] Real-time data ingestion working
- [ ] Complaint creation working
- [ ] Analytics dashboard loading

### 4. Security
- [ ] HTTPS working correctly
- [ ] No mixed content warnings
- [ ] CORS configured properly
- [ ] Demo accounts disabled (production)
- [ ] Strong passwords enforced
- [ ] JWT expiration set appropriately
- [ ] Security headers present in responses

### 5. Performance
- [ ] Page load times acceptable (<3s)
- [ ] API response times normal (<500ms)
- [ ] Database queries optimized
- [ ] No memory leaks (monitor for 24h)
- [ ] CPU usage reasonable (<70% average)

### 6. Notifications (If Configured)
- [ ] Test Telegram notification
- [ ] Test email notification
- [ ] Notifications arrive promptly
- [ ] Links in notifications work correctly

## 🔄 Maintenance Tasks

### Daily
- [ ] Check service status: `docker-compose ps`
- [ ] Review error logs: `docker-compose logs --tail=100 signalscout | grep ERROR`
- [ ] Monitor disk space: `df -h`

### Weekly
- [ ] Backup database
- [ ] Review performance metrics
- [ ] Check for security updates
- [ ] Review and archive old logs

### Monthly
- [ ] Update Docker images
- [ ] Review and optimize database
- [ ] Test backup restoration
- [ ] Review access logs for anomalies

## 💾 Backup Procedures

### Database Backup (Automated)
Add to crontab (runs daily at 2 AM):
```bash
0 2 * * * cd /path/to/8.ProjectCode && docker-compose exec -T postgres pg_dump -U signalscout signalscout > backups/db_$(date +\%Y\%m\%d).sql
```

### Manual Backup
```bash
# PostgreSQL
docker-compose exec postgres pg_dump -U signalscout signalscout > backup_$(date +%Y%m%d_%H%M%S).sql

# SQLite
cp ./data/app.db ./backups/app.db.$(date +%Y%m%d_%H%M%S)

# Full system backup
tar -czf signalscout_backup_$(date +%Y%m%d).tar.gz data logs models .env
```

### Restore from Backup
```bash
# PostgreSQL
docker-compose exec -T postgres psql -U signalscout signalscout < backup_YYYYMMDD_HHMMSS.sql

# SQLite
cp ./backups/app.db.YYYYMMDD_HHMMSS ./data/app.db
docker-compose restart signalscout
```

## 🔧 Update Procedures

### Application Update
```bash
# 1. Backup current state
./backup.sh

# 2. Pull latest code
git pull

# 3. Stop services
docker-compose -f docker-compose.prod.yml down

# 4. Rebuild containers
docker-compose -f docker-compose.prod.yml build --no-cache

# 5. Start services
docker-compose -f docker-compose.prod.yml up -d

# 6. Verify deployment
docker-compose -f docker-compose.prod.yml logs -f

# 7. Test critical functionality
curl http://localhost/api/health
```

### Rollback Procedure
```bash
# 1. Stop current services
docker-compose -f docker-compose.prod.yml down

# 2. Restore previous version
git checkout <previous-commit-hash>

# 3. Rebuild and restart
docker-compose -f docker-compose.prod.yml build
docker-compose -f docker-compose.prod.yml up -d

# 4. Restore database if needed
# (see backup procedures above)
```

## 📊 Monitoring Commands

### View Real-time Logs
```bash
docker-compose logs -f signalscout
```

### Check Resource Usage
```bash
docker stats signalscout-app
```

### Database Size
```bash
# PostgreSQL
docker-compose exec postgres psql -U signalscout -c "SELECT pg_size_pretty(pg_database_size('signalscout'));"

# SQLite
du -h ./data/app.db
```

### Active Connections
```bash
# PostgreSQL
docker-compose exec postgres psql -U signalscout -c "SELECT count(*) FROM pg_stat_activity;"
```

## 🚨 Troubleshooting

### Services Won't Start
1. Check logs: `docker-compose logs`
2. Verify `.env` file exists and is valid
3. Check port availability: `netstat -tulpn | grep -E '80|443'`
4. Verify Docker daemon is running: `systemctl status docker`

### Database Connection Errors
1. Check PostgreSQL is running: `docker-compose ps postgres`
2. Verify DATABASE_URL in `.env`
3. Check database credentials
4. Review PostgreSQL logs: `docker-compose logs postgres`

### High Memory Usage
1. Check running containers: `docker stats`
2. Review application logs for memory leaks
3. Reduce ESP32_SIMULATOR_NODES if enabled
4. Consider upgrading server resources

### Slow Performance
1. Check database indexes
2. Review slow query logs
3. Optimize ML model loading
4. Enable caching (future enhancement)
5. Use CDN for static assets

## 📝 Important Notes

- **Never commit `.env` to version control** - it contains secrets
- **Always test in staging before production**
- **Keep backups for at least 30 days**
- **Monitor logs daily for first week**
- **Document any custom changes**
- **Keep this checklist updated**

## 🆘 Emergency Contacts

- Server Admin: _____________________
- Database Admin: ___________________
- Application Developer: _____________
- Support Email: ____________________
- Support Phone: ____________________

## 📚 Additional Resources

- **Full Documentation:** `DEPLOYMENT.md`
- **Quick Start:** `README_DEPLOYMENT.md`
- **API Docs:** http://your-domain/docs
- **Configuration:** `.env.example`
- **Troubleshooting:** `docs/10_TROUBLESHOOTING.md`

---

**Last Updated:** $(date +%Y-%m-%d)
**Deployed By:** _____________________
**Deployment Date:** _____________________
**Production URL:** _____________________
