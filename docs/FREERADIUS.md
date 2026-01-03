# FreeRADIUS Configuration Guide

## Overview

This hotspot platform uses FreeRADIUS 3.2 with MySQL backend for authentication and accounting.

## Authentication Flow

```
[Client Device]
      ↓
[Firewall/NAS]
      ↓ RADIUS Request
[FreeRADIUS]
      ↓ SQL Query
[MySQL Database]
      ↓ Response
[FreeRADIUS]
      ↓ Access-Accept/Reject
[Firewall/NAS]
      ↓
[Client Device]
```

## Authorization Logic

### 1. MAC Address Authorization (Priority 1)

```sql
SELECT * FROM devices 
WHERE mac_address = 'AA:BB:CC:DD:EE:FF' 
  AND status = 'authorized'
  AND (valid_from IS NULL OR valid_from <= NOW())
  AND (valid_until IS NULL OR valid_until >= NOW())
```

**Result**: If found → Access-Accept (immediate authorization)

### 2. Username/Password Authentication (Priority 2)

```sql
SELECT * FROM hotspot_users 
WHERE username = 'john_doe' 
  AND status = 'active'
  AND (valid_from IS NULL OR valid_from <= NOW())
  AND (valid_until IS NULL OR valid_until >= NOW())
  AND (linked_mac_address IS NULL OR linked_mac_address = 'AA:BB:CC:DD:EE:FF')
```

**Validation Steps**:
1. Verify username exists
2. Check password hash (bcrypt)
3. Verify status is 'active'
4. Check validity dates
5. Verify MAC binding (if configured)
6. Check session limits

**Result**: If all checks pass → Access-Accept

### 3. Reject (Default)

If neither MAC nor username/password validates → Access-Reject

## Vendor-Specific Attributes

### MikroTik
```
Mikrotik-Group := "hotspot-users"
Mikrotik-Rate-Limit := "2M/2M"
```

### FortiGate
```
Fortinet-Group-Name := "hotspot-group"
```

### Cisco
```
cisco-avpair := "url-redirect=https://portal.example.com/success"
```

### Aruba
```
Aruba-User-Role := "hotspot-role"
```

## Configuration Files

### SQL Module (`/etc/freeradius/3.0/mods-enabled/sql`)

- **Driver**: rlm_sql_mysql
- **Connection Pool**: 5-32 connections
- **Query Timeout**: 5 seconds
- **Read Clients**: Enabled (dynamic NAS registration)

### Sites Config (`/etc/freeradius/3.0/sites-enabled/default`)

#### Authorize Section
1. Normalize MAC address format
2. Filter username (security)
3. Query SQL for MAC authorization
4. If not MAC, check username/password
5. Validate credentials
6. Return Access-Accept or Reject

#### Authenticate Section
1. PAP authentication
2. CHAP authentication
3. MS-CHAP authentication
4. MAC-based (pre-authorized)

#### Post-Auth Section
1. Apply vendor-specific attributes
2. Log to database
3. REST API callback (optional)

#### Accounting Section
1. Log session start
2. Update session data
3. Log session stop
4. Store in radius_sessions table

## Testing RADIUS

### Test MAC Authorization
```bash
radtest -t pap "" "" localhost 0 testing123 \
    Calling-Station-Id=AA:BB:CC:DD:EE:FF
```

### Test Username/Password
```bash
radtest john_doe SecurePass123 localhost 0 testing123
```

### Test with MAC Binding
```bash
radtest john_doe SecurePass123 localhost 0 testing123 \
    Calling-Station-Id=AA:BB:CC:DD:EE:FF
```

### Debug Mode
```bash
docker exec -it hotspot-freeradius freeradius -X
```

## Troubleshooting

### Common Issues

#### 1. Access-Reject for Valid User
- Check user status in database
- Verify validity dates
- Check MAC binding
- Review FreeRADIUS debug logs

#### 2. SQL Connection Failed
- Verify MySQL is running
- Check credentials in SQL module
- Test MySQL connection manually

#### 3. Invalid Client (NAS)
- Verify NAS is registered in firewalls table
- Check RADIUS shared secret matches
- Confirm NAS IP address is correct

## Performance Tuning

### Connection Pool
```
pool {
    start = 10      # Start with 10 connections
    min = 8         # Keep minimum 8 alive
    max = 64        # Max 64 connections
    spare = 20      # Maintain 20 spare
    uses = 0        # Unlimited uses per connection
    retry_delay = 30
    lifetime = 0    # No lifetime limit
    idle_timeout = 60
}
```

### Query Optimization
- Ensure indexes on mac_address, username
- Use connection pooling
- Enable query cache in MySQL

## Security Best Practices

1. **Change RADIUS Shared Secret**
   - Use strong, unique secrets per NAS
   - Minimum 24 characters
   - Store securely

2. **MAC Normalization**
   - All MACs stored in AA:BB:CC:DD:EE:FF format
   - Automatic normalization on input

3. **Password Security**
   - Never store plaintext passwords
   - Use bcrypt with high cost factor
   - Enforce strong password policies

4. **Session Management**
   - Implement session timeouts
   - Limit simultaneous sessions
   - Track session history

5. **Audit Logging**
   - Log all authentication attempts
   - Track successful and failed logins
   - Monitor suspicious activity

## Advanced Configuration

### Custom Attributes

Edit `/app/freeradius/sites-enabled/default` post-auth section:

```
if (&NAS-Identifier =~ /special-nas/i) {
    update reply {
        Session-Timeout := 7200
        Idle-Timeout := 600
    }
}
```

### REST API Integration

Enable REST module for advanced validation:

```
rest {
    authorize {
        uri = "http://backend:8000/api/radius/authorize"
        method = 'post'
        body = 'json'
    }
}
```

## Monitoring

### Active Sessions
```bash
docker exec hotspot-mysql mysql -u hotspot_user -photspot_pass hotspot_db \
    -e "SELECT COUNT(*) FROM radius_sessions WHERE status='active'"
```

### Failed Authentications
```bash
docker-compose logs freeradius | grep "Access-Reject"
```

### Top Users by Data Usage
```bash
docker exec hotspot-mysql mysql -u hotspot_user -photspot_pass hotspot_db \
    -e "SELECT username, SUM(input_octets + output_octets) as total_bytes FROM radius_sessions GROUP BY username ORDER BY total_bytes DESC LIMIT 10"
```