# 🚀 Deployment Guide

Complete guide for deploying Smoke Test Automation to production.

## 📋 Pre-Deployment Checklist

- [ ] Supabase project created and configured
- [ ] Database schema executed successfully
- [ ] Storage bucket created for screenshots
- [ ] Environment variables documented
- [ ] Slack webhook configured (optional)
- [ ] Test scenarios created and verified locally

---

## 🎯 Render.com Deployment (Recommended - Free Tier)

### Why Render?
- ✅ Free tier available
- ✅ Automatic deployments from Git
- ✅ Supports Docker
- ✅ Easy environment variable management
- ✅ SSL certificates included

### Step 1: Prepare Repository

1. **Fork or push to GitHub:**
   ```bash
   cd smokeapp
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/YOUR-USERNAME/smokeapp.git
   git push -u origin main
   ```

### Step 2: Create Render Account

1. Go to [Render.com](https://render.com)
2. Sign up with GitHub
3. Authorize Render to access your repositories

### Step 3: Deploy API Service

1. Click **"New +"** → **"Blueprint"**
2. Connect your `smokeapp` repository
3. Render will detect `render.yaml` automatically
4. Set environment variables:
   
   **Required:**
   - `SUPABASE_URL`: Your Supabase project URL
   - `SUPABASE_KEY`: Your Supabase anon/public key
   
   **Optional:**
   - `SLACK_WEBHOOK_URL`: For notifications
   - `ENABLE_SCHEDULED_TESTS`: `true` or `false`
   - `SCHEDULE_INTERVAL_MINUTES`: e.g., `15`

5. Click **"Apply"**
6. Wait 5-10 minutes for build

### Step 4: Deploy Dashboard Service

The `render.yaml` includes both services, so dashboard deploys automatically.

### Step 5: Configure Custom Domain (Optional)

1. Go to service → **Settings** → **Custom Domain**
2. Add your domain (e.g., `smoke.yourdomain.com`)
3. Update DNS records as instructed
4. SSL certificate auto-provisioned

### Step 6: Verify Deployment

1. Visit API: `https://your-api.onrender.com/health`
2. Visit Dashboard: `https://your-dashboard.onrender.com`
3. Run a test to verify everything works

---

## 🐳 Docker on VPS (AWS, DigitalOcean, etc.)

### Prerequisites
- VPS with Docker and Docker Compose installed
- Domain name (optional but recommended)
- Firewall configured (ports 80, 443)

### Step 1: Clone Repository on VPS

```bash
ssh user@your-vps.com

# Install Docker if needed
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Clone repo
git clone https://github.com/YOUR-USERNAME/smokeapp.git
cd smokeapp
```

### Step 2: Configure Environment

```bash
# Create .env file
cp .env.example .env
nano .env
```

Add your configuration:
```env
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=your-key
ENVIRONMENT=production
ENABLE_SCHEDULED_TESTS=true
SCHEDULE_INTERVAL_MINUTES=15
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/xxx
```

### Step 3: Deploy with Docker Compose

```bash
# Build and start services
docker-compose up -d --build

# Check logs
docker-compose logs -f

# Verify services are running
docker-compose ps
```

### Step 4: Setup Nginx Reverse Proxy

Create `/etc/nginx/sites-available/smokeapp`:

```nginx
# API
server {
    listen 80;
    server_name api.yourdomain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}

# Dashboard
server {
    listen 80;
    server_name dashboard.yourdomain.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Enable and restart:
```bash
sudo ln -s /etc/nginx/sites-available/smokeapp /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 5: Setup SSL with Let's Encrypt

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d api.yourdomain.com -d dashboard.yourdomain.com
```

### Step 6: Configure Auto-restart

Create systemd service `/etc/systemd/system/smokeapp.service`:

```ini
[Unit]
Description=Smoke Test Automation
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/user/smokeapp
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
```

Enable:
```bash
sudo systemctl enable smokeapp
sudo systemctl start smokeapp
```

---

## ☁️ AWS ECS Deployment

### Architecture
- ECS Fargate for container hosting
- RDS PostgreSQL (or keep Supabase)
- Application Load Balancer
- CloudWatch for logs

### Step 1: Build and Push Docker Images

```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin YOUR-ACCOUNT.dkr.ecr.us-east-1.amazonaws.com

# Build and tag
docker build -t smokeapp-api .
docker tag smokeapp-api:latest YOUR-ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/smokeapp-api:latest

# Push
docker push YOUR-ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/smokeapp-api:latest
```

### Step 2: Create ECS Task Definition

Use AWS Console or CLI to create task definition with:
- Container definitions (API + Dashboard)
- Environment variables from Parameter Store
- 1GB memory, 0.5 vCPU minimum
- CloudWatch logs configuration

### Step 3: Create ECS Service

- Use Fargate launch type
- Configure ALB with target groups
- Enable auto-scaling (optional)
- Set desired task count: 1 (free tier)

### Step 4: Configure ALB

- Create target groups for ports 8000 and 8501
- Setup path-based routing:
  - `/api/*` → API container
  - `/*` → Dashboard container
- Enable health checks

---

## 🔒 Security Best Practices

### Environment Variables
- **Never commit** `.env` to Git
- Use secret management (AWS Secrets Manager, Render's encrypted vars)
- Rotate Supabase keys regularly

### API Security
- Enable rate limiting
- Add API token authentication for production:
  ```python
  # Add to app/main.py
  from fastapi import Security, HTTPException
  from fastapi.security import HTTPBearer
  
  security = HTTPBearer()
  
  async def verify_token(credentials = Security(security)):
      if credentials.credentials != settings.api_token:
          raise HTTPException(401, "Invalid token")
  ```

### Database Security
- Enable Supabase RLS (Row Level Security)
- Use separate keys for development/production
- Limit API access to specific IPs if possible

### Container Security
- Use non-root user in Dockerfile
- Scan images for vulnerabilities
- Keep dependencies updated

---

## 📊 Monitoring & Maintenance

### Health Checks

**API Health Endpoint:**
```bash
curl https://your-api.com/health
```

Should return:
```json
{
  "status": "healthy",
  "database": true,
  "version": "1.0.0"
}
```

### Logging

**View logs:**
```bash
# Docker Compose
docker-compose logs -f api
docker-compose logs -f dashboard

# Render
Check dashboard → Logs section

# AWS
Use CloudWatch Logs
```

### Metrics to Monitor

- Test success rate
- API response times
- Database connection health
- Memory/CPU usage
- Error rates

### Backup Strategy

**Database backups:**
- Supabase: Automatic daily backups (paid plans)
- Self-hosted: Setup pg_dump cron job

**Code backups:**
- GitHub repository (with tags for versions)

### Updates

```bash
# Pull latest code
git pull origin main

# Rebuild containers
docker-compose up -d --build

# Or on Render: Auto-deploy on git push
```

---

## 🐛 Troubleshooting

### Playwright Issues

**Error: Browser not found**
```bash
# In Dockerfile, ensure:
RUN playwright install chromium
RUN playwright install-deps chromium
```

**Out of memory:**
- Increase container memory (min 1GB)
- Tests run sequentially (not parallel)

### Database Connection

**Error: Connection refused**
- Verify Supabase URL and key
- Check firewall rules
- Confirm database tables exist

### Slow Performance

- Enable connection pooling
- Use CDN for static assets
- Optimize database queries
- Scale horizontally (multiple containers)

---

## 💰 Cost Optimization

### Free Tier Limits

**Render.com (Free):**
- 750 hours/month
- Sleeps after 15 min inactivity
- 512MB RAM

**Supabase (Free):**
- 500MB database
- 1GB file storage
- 2GB bandwidth

### Tips to Stay Free

1. **Optimize test frequency:**
   - Run critical tests every 15-30 min
   - Run full suite once per hour

2. **Cleanup old data:**
   ```sql
   DELETE FROM test_runs WHERE executed_at < NOW() - INTERVAL '30 days';
   ```

3. **Compress screenshots:**
   - Use lower quality for non-critical screenshots
   - Delete after 7 days

4. **Use scheduled tests wisely:**
   - Disable during off-peak hours
   - Test only active sites

---

## 📞 Support

Issues? Questions?
- 📖 Check README.md
- 🐛 Open GitHub issue
- 💬 Community discussions

Happy deploying! 🚀
