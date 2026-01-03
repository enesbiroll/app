# Hotspot Authentication Platform

**Production-Grade Multi-Tenant Centralized Hotspot & Authentication System**

A fully automated, enterprise-level hotspot authentication platform with FreeRADIUS integration, supporting multiple authentication methods and firewall vendors.

---

## 🚀 Features

### Core Authentication Methods
- ✅ **MAC Address Authorization** - Device-based automatic authentication
- ✅ **Username/Password Login** - RADIUS PAP/CHAP authentication
- ✅ **Manual Hotspot Users** - Admin-created user accounts
- ✅ **Voucher-Based Login** - Generate and manage access vouchers
- 🔌 **SMS Verification** - Pluggable SMS integration (structure ready)
- 🔌 **PMS Integration** - Hotel management system adapters (structure ready)

### Supported Firewalls/NAS
- **MikroTik** - Full support with vendor-specific attributes
- **pfSense** - Complete integration
- **FortiGate** - Fortinet-specific attributes
- **Cisco** - cisco-avpair support
- **Aruba** - Aruba-User-Role support
- **Universal** - Works with any RADIUS-compatible firewall

### Architecture
- **MySQL** - Single source of truth for all data
- **FreeRADIUS** - Embedded, auto-starting RADIUS server
- **FastAPI Backend** - RESTful API with JWT authentication
- **React Admin Panel** - Modern, responsive management interface
- **Docker Compose** - Fully containerized deployment
- **Portainer CE** - Container management included

### Security & Compliance
- ✅ KVKK-compliant data handling
- ✅ Bcrypt password hashing
- ✅ JWT-based authentication
- ✅ MAC spoofing mitigation
- ✅ IP + MAC binding
- ✅ Session management & timeouts
- ✅ Role-based access control (RBAC)
- ✅ Complete audit logging

---

## 📋 System Requirements

- **OS**: Ubuntu Server 20.04+ (or any Docker-compatible Linux)
- **Docker**: 20.10+
- **Docker Compose**: 1.29+
- **RAM**: 2GB minimum, 4GB recommended
- **Storage**: 10GB minimum

---

## ⚡ Quick Installation

### 1. Install Docker & Docker Compose

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Add current user to docker group
sudo usermod -aG docker $USER
newgrp docker
```

### 2. Deploy the Platform

```bash
# Clone or download the project files
cd /opt
git clone <your-repo-url> hotspot-platform
cd hotspot-platform

# Start all services
docker-compose up -d

# Check status
docker-compose ps
```

### 3. Verify Installation

```bash
# Check logs
docker-compose logs -f backend
docker-compose logs -f freeradius

# Test backend API
curl http://localhost:8000/api/

# Test FreeRADIUS (from another terminal)
radtest testuser testpass localhost 0 testing123
```

---

## 🎯 Access Points

- **Admin Panel**: `http://your-server-ip:3000`
- **Backend API**: `http://your-server-ip:8000`
- **API Documentation**: `http://your-server-ip:8000/docs`
- **Portainer**: `http://your-server-ip:9000`
- **FreeRADIUS**: `udp://your-server-ip:1812` (Auth) and `udp://your-server-ip:1813` (Accounting)

---

## 👤 Default Credentials

### Admin Panel
- **Email**: `admin@admin.com`
- **Password**: `Admin@12345`

### Portainer
- **First-time setup**: Create admin account on first access

---

## 📊 Database Schema

The platform uses MySQL with the following core tables:

- **companies** - Multi-tenant company management
- **company_users** - Admin panel users with RBAC
- **hotspot_users** ⭐ - Username/password authentication users
- **devices** - MAC address authorization
- **device_ips** - IP + MAC binding
- **firewalls** - NAS registry with auto-registration
- **radius_sessions** - Active and historical sessions
- **audit_logs** - Complete audit trail
- **vouchers** - Voucher management
- **voucher_usage** - Voucher usage tracking
- **pms_integrations** - Hotel PMS adapters
- **guests** - Guest management

---

## 🔧 Configuration

### Environment Variables

#### Backend (`/app/backend/.env`)
```env
MYSQL_HOST=mysql
MYSQL_PORT=3306
MYSQL_USER=hotspot_user
MYSQL_PASSWORD=hotspot_pass
MYSQL_DATABASE=hotspot_db
REDIS_URL=redis://redis:6379
JWT_SECRET=your-super-secret-jwt-key-change-in-production
CORS_ORIGINS=*
```

#### FreeRADIUS
Environment variables are configured in `docker-compose.yml`:
- `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`
- `RADIUS_SECRET=testing123` (default shared secret)

---

## 🔌 Firewall Integration

### MikroTik Configuration

```bash
/radius
add address=YOUR_SERVER_IP secret=testing123 service=hotspot

/ip hotspot profile
set default use-radius=yes
```

### pfSense Configuration

1. Navigate to: **System > User Manager > Authentication Servers**
2. Add RADIUS server:
   - Hostname: `YOUR_SERVER_IP`
   - Shared Secret: `testing123`
   - Services: Authentication + Accounting

### FortiGate Configuration

```bash
config user radius
    edit "hotspot-radius"
        set server "YOUR_SERVER_IP"
        set secret testing123
    next
end
```

### Cisco Configuration

```bash
aaa new-model
radius server hotspot-radius
 address ipv4 YOUR_SERVER_IP auth-port 1812 acct-port 1813
 key testing123
exit
```

---

## 📚 API Documentation

### Authentication Endpoints

#### Login
```bash
POST /api/auth/login
Content-Type: application/json

{
  "email": "admin@admin.com",
  "password": "Admin@12345"
}
```

#### Get Current User
```bash
GET /api/auth/me
Authorization: Bearer <token>
```

### Hotspot Users Endpoints

#### Create Hotspot User
```bash
POST /api/hotspot-users
Authorization: Bearer <token>
Content-Type: application/json

{
  "username": "john_doe",
  "password": "SecurePass123",
  "full_name": "John Doe",
  "email": "john@example.com",
  "linked_mac_address": "AA:BB:CC:DD:EE:FF",
  "max_sessions": 1,
  "simultaneous_use": 1,
  "bandwidth_limit": "2M/2M"
}
```

#### List Hotspot Users
```bash
GET /api/hotspot-users
Authorization: Bearer <token>
```

### Device Authorization Endpoints

#### Authorize Device (MAC)
```bash
POST /api/devices
Authorization: Bearer <token>
Content-Type: application/json

{
  "mac_address": "AA:BB:CC:DD:EE:FF",
  "device_name": "iPhone 14",
  "device_type": "smartphone",
  "owner_name": "Jane Smith"
}
```

### Firewall/NAS Endpoints

#### Register Firewall
```bash
POST /api/firewalls
Authorization: Bearer <token>
Content-Type: application/json

{
  "nas_identifier": "mikrotik-01",
  "nas_ip_address": "192.168.1.1",
  "nas_type": "mikrotik",
  "location": "Building A"
}
```

### Session Endpoints

#### List Active Sessions
```bash
GET /api/sessions?active_only=true
Authorization: Bearer <token>
```

### Voucher Endpoints

#### Generate Vouchers
```bash
POST /api/vouchers
Authorization: Bearer <token>
Content-Type: application/json

{
  "voucher_type": "single_use",
  "max_uses": 1,
  "quantity": 10,
  "time_limit_minutes": 60,
  "bandwidth_limit": "1M/1M"
}
```

---

## 🛠️ Management Tasks

### View Logs
```bash
# Backend logs
docker-compose logs -f backend

# FreeRADIUS logs
docker-compose logs -f freeradius

# All logs
docker-compose logs -f
```

### Restart Services
```bash
# Restart specific service
docker-compose restart backend
docker-compose restart freeradius

# Restart all services
docker-compose restart
```

### Database Backup
```bash
# Backup
docker exec hotspot-mysql mysqldump -u hotspot_user -photspot_pass hotspot_db > backup_$(date +%Y%m%d).sql

# Restore
docker exec -i hotspot-mysql mysql -u hotspot_user -photspot_pass hotspot_db < backup.sql
```

### Stop/Start Platform
```bash
# Stop all services
docker-compose down

# Start all services
docker-compose up -d

# Stop and remove volumes (WARNING: deletes data)
docker-compose down -v
```

---

## 🔍 Troubleshooting

### FreeRADIUS Not Starting
```bash
# Check FreeRADIUS logs
docker-compose logs freeradius

# Test FreeRADIUS in debug mode
docker exec -it hotspot-freeradius freeradius -X
```

### Database Connection Issues
```bash
# Check MySQL container
docker-compose logs mysql

# Test MySQL connection
docker exec -it hotspot-mysql mysql -u hotspot_user -photspot_pass -e "SHOW DATABASES;"
```

### Backend API Not Responding
```bash
# Check backend logs
docker-compose logs backend

# Restart backend
docker-compose restart backend
```

### Cannot Login to Admin Panel
1. Verify backend is running: `docker-compose ps`
2. Check backend logs: `docker-compose logs backend`
3. Verify database migrations: `docker exec hotspot-mysql mysql -u hotspot_user -photspot_pass hotspot_db -e "SHOW TABLES;"`

---

## 📈 Scaling & Production

### Performance Tuning

#### MySQL Configuration
Add to `docker-compose.yml` under mysql service:
```yaml
command: >
  --default-authentication-plugin=mysql_native_password
  --character-set-server=utf8mb4
  --collation-server=utf8mb4_unicode_ci
  --max_connections=1000
  --innodb_buffer_pool_size=1G
```

#### FreeRADIUS Connection Pool
Edit `/app/freeradius/mods-enabled/sql`:
```
pool {
    start = 10
    min = 8
    max = 64
    spare = 20
}
```

### High Availability

For production deployments:
1. Use external MySQL cluster (Galera/Percona)
2. Deploy multiple FreeRADIUS instances behind load balancer
3. Use Redis cluster for session storage
4. Implement database replication

---

## 🔒 Security Hardening

### Production Checklist

- [ ] Change all default passwords
- [ ] Generate strong JWT secret
- [ ] Use HTTPS with valid SSL certificates
- [ ] Configure firewall rules (UFW/iptables)
- [ ] Enable MySQL SSL connections
- [ ] Implement rate limiting
- [ ] Set up log rotation
- [ ] Configure automatic backups
- [ ] Enable audit logging
- [ ] Use secrets management (Vault, etc.)

### Firewall Rules (UFW)
```bash
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 1812/udp
sudo ufw allow 1813/udp
sudo ufw enable
```

---

## 📞 Support & Documentation

- **API Docs**: Access Swagger UI at `http://your-server-ip:8000/docs`
- **FreeRADIUS Docs**: https://freeradius.org/documentation/
- **Docker Docs**: https://docs.docker.com/

---

## 📄 License

This platform is production-ready and designed for enterprise deployment.

---

## 🎯 Next Steps

1. ✅ **Login** to admin panel at `http://your-server-ip:3000`
2. ✅ **Create companies** for multi-tenant setup
3. ✅ **Add hotspot users** with username/password authentication
4. ✅ **Authorize devices** using MAC addresses
5. ✅ **Register firewalls** and configure RADIUS
6. ✅ **Generate vouchers** for guest access
7. ✅ **Monitor sessions** in real-time

---

**Built with:** FastAPI • React • MySQL • FreeRADIUS • Docker • Redis

**Supported Vendors:** MikroTik • pfSense • FortiGate • Cisco • Aruba • Universal
