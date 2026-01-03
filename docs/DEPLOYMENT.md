# Production Deployment Guide

## Overview

This guide covers deploying the Hotspot Authentication Platform to production on Ubuntu Server.

---

## Pre-Deployment Checklist

- [ ] Ubuntu Server 20.04+ installed
- [ ] Root or sudo access available
- [ ] Domain name configured (optional but recommended)
- [ ] SSL certificate obtained (Let's Encrypt recommended)
- [ ] Firewall rules planned
- [ ] Backup strategy defined
- [ ] Monitoring solution prepared

---

## Step 1: Server Preparation

### Update System

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y curl wget git ufw
```

### Configure Firewall

```bash
# Enable UFW
sudo ufw enable

# Allow SSH
sudo ufw allow 22/tcp

# Allow HTTP/HTTPS (for admin panel)
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Allow RADIUS
sudo ufw allow 1812/udp comment 'RADIUS Auth'
sudo ufw allow 1813/udp comment 'RADIUS Accounting'

# Allow Portainer (optional - can be restricted to specific IPs)
sudo ufw allow 9000/tcp comment 'Portainer'

# Check status
sudo ufw status
```

---

## Step 2: Install Docker

### Install Docker Engine

```bash
# Download Docker installation script
curl -fsSL https://get.docker.com -o get-docker.sh

# Run installation
sudo sh get-docker.sh

# Add current user to docker group
sudo usermod -aG docker $USER

# Apply group changes
newgrp docker

# Verify installation
docker --version
docker run hello-world
```

### Install Docker Compose

```bash
# Download latest Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose

# Make executable
sudo chmod +x /usr/local/bin/docker-compose

# Verify installation
docker-compose --version
```

---

## Step 3: Deploy Application

### Clone Repository

```bash
# Create application directory
sudo mkdir -p /opt/hotspot-platform
sudo chown $USER:$USER /opt/hotspot-platform
cd /opt/hotspot-platform

# Clone or download application files
# Option 1: Git clone
git clone <your-repo-url> .

# Option 2: Upload files via SCP
# From local machine:
# scp -r /local/path/* user@server:/opt/hotspot-platform/
```

### Configure Environment Variables

```bash
# Edit backend .env
nano /opt/hotspot-platform/backend/.env

# IMPORTANT: Change these values for production:
# - JWT_SECRET: Generate strong random secret
# - MySQL passwords (also update in docker-compose.yml)
# - CORS_ORIGINS: Set to your domain
```

### Update docker-compose.yml for Production

```bash
nano /opt/hotspot-platform/docker-compose.yml
```

**Important Changes:**

1. **MySQL Password** - Change `MYSQL_ROOT_PASSWORD` and `MYSQL_PASSWORD`
2. **RADIUS Secret** - Change `RADIUS_SECRET` environment variable
3. **JWT Secret** - Update in backend environment
4. **Expose Ports** - Remove port mappings you don't need exposed

### Start Services

```bash
cd /opt/hotspot-platform

# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### Verify Deployment

```bash
# Check if all containers are running
docker-compose ps

# Test backend API
curl http://localhost:8000/api/

# Check MySQL
docker exec hotspot-mysql mysql -u hotspot_user -photspot_pass -e "SHOW DATABASES;"

# Check FreeRADIUS
docker-compose logs freeradius | head -20
```

---

## Step 4: SSL Configuration (Nginx Reverse Proxy)

### Install Nginx

```bash
sudo apt install -y nginx
```

### Configure Nginx

```bash
sudo nano /etc/nginx/sites-available/hotspot
```

**Configuration:**

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    # SSL Certificates (update paths)
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    # SSL Configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Backend API
    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Frontend (React)
    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Enable Site

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/hotspot /etc/nginx/sites-enabled/

# Test configuration
sudo nginx -t

# Reload Nginx
sudo systemctl reload nginx
```

### Install Let's Encrypt SSL

```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d your-domain.com

# Test auto-renewal
sudo certbot renew --dry-run
```

---

## Step 5: Database Backup Setup

### Create Backup Script

```bash
sudo nano /usr/local/bin/hotspot-backup.sh
```

**Script Content:**

```bash
#!/bin/bash

# Configuration
BACKUP_DIR="/var/backups/hotspot"
RETENTION_DAYS=30
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/hotspot_backup_$TIMESTAMP.sql.gz"

# Create backup directory
mkdir -p $BACKUP_DIR

# Perform backup
docker exec hotspot-mysql mysqldump -u hotspot_user -photspot_pass hotspot_db | gzip > $BACKUP_FILE

# Remove old backups
find $BACKUP_DIR -name "hotspot_backup_*.sql.gz" -mtime +$RETENTION_DAYS -delete

echo "Backup completed: $BACKUP_FILE"
```

### Make Executable

```bash
sudo chmod +x /usr/local/bin/hotspot-backup.sh
```

### Schedule Daily Backups

```bash
# Edit crontab
sudo crontab -e

# Add daily backup at 2 AM
0 2 * * * /usr/local/bin/hotspot-backup.sh >> /var/log/hotspot-backup.log 2>&1
```

---

## Step 6: Monitoring Setup

### Install Node Exporter (for Prometheus)

```bash
# Download and install
wget https://github.com/prometheus/node_exporter/releases/latest/download/node_exporter-*.linux-amd64.tar.gz
tar xvfz node_exporter-*.linux-amd64.tar.gz
sudo mv node_exporter-*/node_exporter /usr/local/bin/
rm -rf node_exporter-*

# Create systemd service
sudo nano /etc/systemd/system/node_exporter.service
```

**Service Content:**

```ini
[Unit]
Description=Node Exporter
After=network.target

[Service]
User=nobody
ExecStart=/usr/local/bin/node_exporter

[Install]
WantedBy=multi-user.target
```

```bash
# Start service
sudo systemctl daemon-reload
sudo systemctl enable node_exporter
sudo systemctl start node_exporter
```

### Container Health Checks

```bash
# Create health check script
sudo nano /usr/local/bin/hotspot-health-check.sh
```

**Script Content:**

```bash
#!/bin/bash

# Check if all containers are running
CONTAINERS="hotspot-mysql hotspot-redis hotspot-freeradius hotspot-backend hotspot-portainer"

for container in $CONTAINERS; do
    if ! docker ps | grep -q $container; then
        echo "ALERT: Container $container is not running!" | mail -s "Hotspot Platform Alert" admin@example.com
        # Attempt to restart
        docker-compose -f /opt/hotspot-platform/docker-compose.yml restart $container
    fi
done

# Check FreeRADIUS
if ! echo "test" | radtest test test localhost 0 testing123 > /dev/null 2>&1; then
    echo "ALERT: FreeRADIUS is not responding!" | mail -s "Hotspot Platform Alert" admin@example.com
fi
```

---

## Step 7: Log Management

### Configure Log Rotation

```bash
sudo nano /etc/logrotate.d/hotspot
```

**Configuration:**

```
/var/log/hotspot/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 root adm
    sharedscripts
    postrotate
        docker-compose -f /opt/hotspot-platform/docker-compose.yml restart backend > /dev/null 2>&1 || true
    endscript
}
```

---

## Step 8: Security Hardening

### Disable Root SSH Login

```bash
sudo nano /etc/ssh/sshd_config

# Set:
PermitRootLogin no
PasswordAuthentication no

sudo systemctl restart sshd
```

### Install Fail2ban

```bash
sudo apt install -y fail2ban

# Configure
sudo nano /etc/fail2ban/jail.local
```

**Configuration:**

```ini
[DEFAULT]
bantime = 3600
findtime = 600
maxretry = 5

[sshd]
enabled = true
```

```bash
sudo systemctl enable fail2ban
sudo systemctl start fail2ban
```

### Secure MySQL

```bash
# Access MySQL container
docker exec -it hotspot-mysql mysql -u root -p

# Run security commands
DELETE FROM mysql.user WHERE User='';
DROP DATABASE IF EXISTS test;
FLUSH PRIVILEGES;
```

---

## Step 9: Update Procedures

### Backup Before Update

```bash
# Backup database
/usr/local/bin/hotspot-backup.sh

# Backup application files
tar -czf /var/backups/hotspot/app_backup_$(date +%Y%m%d).tar.gz /opt/hotspot-platform
```

### Update Application

```bash
cd /opt/hotspot-platform

# Pull latest changes
git pull origin main

# Rebuild and restart containers
docker-compose down
docker-compose build --no-cache
docker-compose up -d

# Check logs
docker-compose logs -f
```

### Rollback Procedure

```bash
# Stop services
docker-compose down

# Restore files
cd /opt/hotspot-platform
tar -xzf /var/backups/hotspot/app_backup_YYYYMMDD.tar.gz

# Restore database
gunzip < /var/backups/hotspot/hotspot_backup_YYYYMMDD_HHMMSS.sql.gz | \
    docker exec -i hotspot-mysql mysql -u hotspot_user -photspot_pass hotspot_db

# Restart services
docker-compose up -d
```

---

## Step 10: Performance Tuning

### MySQL Optimization

Edit docker-compose.yml:

```yaml
mysql:
  command: >
    --default-authentication-plugin=mysql_native_password
    --character-set-server=utf8mb4
    --collation-server=utf8mb4_unicode_ci
    --max_connections=500
    --innodb_buffer_pool_size=1G
    --innodb_log_file_size=256M
    --query_cache_type=1
    --query_cache_size=128M
```

### FreeRADIUS Optimization

Edit `/app/freeradius/mods-enabled/sql`:

```
pool {
    start = 20
    min = 10
    max = 100
    spare = 30
}
```

---

## Troubleshooting Production Issues

### Container Not Starting

```bash
# Check logs
docker-compose logs <container-name>

# Check resources
docker stats

# Restart specific container
docker-compose restart <container-name>
```

### High CPU/Memory Usage

```bash
# Check resource usage
docker stats

# Check MySQL slow queries
docker exec hotspot-mysql mysql -u hotspot_user -photspot_pass hotspot_db -e "SHOW FULL PROCESSLIST;"

# Restart services
docker-compose restart
```

### Database Connection Issues

```bash
# Test MySQL connection
docker exec hotspot-mysql mysql -u hotspot_user -photspot_pass hotspot_db -e "SELECT 1;"

# Check MySQL logs
docker-compose logs mysql

# Restart MySQL
docker-compose restart mysql
```

---

## Monitoring Checklist

Daily:
- [ ] Check container status
- [ ] Review error logs
- [ ] Verify active sessions
- [ ] Check disk space

Weekly:
- [ ] Review backup success
- [ ] Analyze authentication patterns
- [ ] Check for security alerts
- [ ] Update statistics

Monthly:
- [ ] Review capacity planning
- [ ] Test disaster recovery
- [ ] Update documentation
- [ ] Security audit

---

## Support Contacts

- **System Administrator**: admin@example.com
- **Emergency Hotline**: +1234567890
- **Documentation**: https://docs.example.com

---

**Deployment Completed!**

Your hotspot authentication platform is now running in production mode with:
✅ SSL encryption
✅ Automated backups
✅ Log rotation
✅ Health monitoring
✅ Security hardening
