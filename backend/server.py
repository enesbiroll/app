from fastapi import FastAPI, APIRouter, HTTPException, Depends, status, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta, timezone
from pathlib import Path
from dotenv import load_dotenv
import os
import logging
import jwt
import bcrypt
import secrets
from sqlalchemy import create_engine, text
from sqlalchemy.pool import QueuePool
import redis

# Load environment
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Database connection
MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
MYSQL_PORT = os.environ.get('MYSQL_PORT', '3306')
MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
MYSQL_DATABASE = os.environ.get('MYSQL_DATABASE', 'hotspot_db')

DATABASE_URL = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=3600
)

# Redis connection
REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379')
redis_client = redis.from_url(REDIS_URL, decode_responses=True)

# JWT Configuration
JWT_SECRET = os.environ.get('JWT_SECRET', 'your-super-secret-jwt-key-change-in-production')
JWT_ALGORITHM = 'HS256'
JWT_EXPIRATION_HOURS = 24

# Security
security = HTTPBearer()

# FastAPI app
app = FastAPI(title="Hotspot Authentication Platform API", version="1.0.0")
api_router = APIRouter(prefix="/api")

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ====================================================
# MODELS
# ====================================================

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class LoginResponse(BaseModel):
    token: str
    user: Dict[str, Any]

class CompanyCreate(BaseModel):
    name: str
    slug: str
    contact_email: EmailStr
    contact_phone: Optional[str] = None
    address: Optional[str] = None
    max_hotspot_users: int = 100
    max_devices: int = 500

class CompanyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    slug: str
    contact_email: str
    contact_phone: Optional[str]
    address: Optional[str]
    status: str
    max_hotspot_users: int
    max_devices: int
    created_at: datetime

class CompanyUserCreate(BaseModel):
    company_id: Optional[int] = None
    email: EmailStr
    password: str
    full_name: str
    role: str = Field(..., pattern="^(super_admin|company_admin|company_manager)$")

class CompanyUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    company_id: Optional[int]
    email: str
    full_name: str
    role: str
    status: str
    last_login_at: Optional[datetime]
    created_at: datetime

class HotspotUserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=6)
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    linked_mac_address: Optional[str] = Field(None, pattern="^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$")
    max_sessions: int = 1
    simultaneous_use: int = 1
    valid_from: Optional[datetime] = None
    valid_until: Optional[datetime] = None
    bandwidth_limit: Optional[str] = None

class HotspotUserUpdate(BaseModel):
    password: Optional[str] = Field(None, min_length=6)
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    linked_mac_address: Optional[str] = Field(None, pattern="^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$")
    max_sessions: Optional[int] = None
    simultaneous_use: Optional[int] = None
    valid_from: Optional[datetime] = None
    valid_until: Optional[datetime] = None
    bandwidth_limit: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(active|suspended|expired|inactive)$")

class HotspotUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    company_id: int
    username: str
    full_name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    linked_mac_address: Optional[str]
    max_sessions: int
    simultaneous_use: int
    valid_from: Optional[datetime]
    valid_until: Optional[datetime]
    bandwidth_limit: Optional[str]
    status: str
    created_at: datetime

class DeviceCreate(BaseModel):
    mac_address: str = Field(..., pattern="^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$")
    device_name: Optional[str] = None
    device_type: Optional[str] = None
    owner_name: Optional[str] = None
    owner_email: Optional[EmailStr] = None
    authorization_type: str = 'permanent'
    valid_from: Optional[datetime] = None
    valid_until: Optional[datetime] = None
    notes: Optional[str] = None

class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    company_id: int
    mac_address: str
    device_name: Optional[str]
    device_type: Optional[str]
    owner_name: Optional[str]
    owner_email: Optional[str]
    authorization_type: str
    status: str
    valid_from: Optional[datetime]
    valid_until: Optional[datetime]
    notes: Optional[str]
    created_at: datetime

class FirewallCreate(BaseModel):
    nas_identifier: str
    nas_ip_address: str
    nas_type: str
    location: Optional[str] = None
    description: Optional[str] = None

class FirewallResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    company_id: Optional[int]
    nas_identifier: str
    nas_ip_address: str
    nas_type: str
    nas_secret: str
    location: Optional[str]
    description: Optional[str]
    api_key: str
    status: str
    last_seen_at: Optional[datetime]
    created_at: datetime

class RadiusSessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    session_id: str
    company_id: Optional[int]
    username: Optional[str]
    mac_address: str
    ip_address: Optional[str]
    nas_identifier: Optional[str]
    nas_ip_address: Optional[str]
    session_start: datetime
    session_stop: Optional[datetime]
    session_duration: Optional[int]
    input_octets: Optional[int]
    output_octets: Optional[int]
    terminate_cause: Optional[str]
    status: str

class VoucherCreate(BaseModel):
    voucher_type: str = 'single_use'
    max_uses: int = 1
    bandwidth_limit: Optional[str] = None
    time_limit_minutes: Optional[int] = None
    valid_from: Optional[datetime] = None
    valid_until: Optional[datetime] = None
    quantity: int = Field(1, ge=1, le=100)

class VoucherResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    company_id: int
    voucher_code: str
    voucher_type: str
    max_uses: int
    current_uses: int
    bandwidth_limit: Optional[str]
    time_limit_minutes: Optional[int]
    valid_from: Optional[datetime]
    valid_until: Optional[datetime]
    status: str
    created_at: datetime

class RadiusAuthRequest(BaseModel):
    username: Optional[str] = None
    mac: str
    nas: Optional[str] = None

class RadiusAccountingRequest(BaseModel):
    session_id: str
    username: Optional[str] = None
    acct_type: str

# ====================================================
# UTILITIES
# ====================================================

def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    """Verify password against hash"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_token(user_id: int, email: str, role: str, company_id: Optional[int] = None) -> str:
    """Create JWT token"""
    payload = {
        'user_id': user_id,
        'email': email,
        'role': role,
        'company_id': company_id,
        'exp': datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS),
        'iat': datetime.now(timezone.utc)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def verify_token(token: str) -> Dict[str, Any]:
    """Verify JWT token"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict[str, Any]:
    """Get current authenticated user"""
    token = credentials.credentials
    return verify_token(token)

def generate_api_key() -> str:
    """Generate secure API key"""
    return f"sk_{secrets.token_urlsafe(32)}"

def generate_nas_secret() -> str:
    """Generate RADIUS shared secret"""
    return secrets.token_urlsafe(24)

def generate_voucher_code() -> str:
    """Generate voucher code"""
    return f"{secrets.token_hex(4).upper()}-{secrets.token_hex(4).upper()}"

def log_audit(company_id: Optional[int], user_id: Optional[int], action: str, 
              entity_type: str, entity_id: Optional[int], details: Dict, 
              ip_address: Optional[str] = None):
    """Log audit event"""
    try:
        with engine.connect() as conn:
            import json
            conn.execute(text("""
                INSERT INTO audit_logs (company_id, user_id, action, entity_type, entity_id, details, ip_address)
                VALUES (:company_id, :user_id, :action, :entity_type, :entity_id, :details, :ip_address)
            """), {
                'company_id': company_id,
                'user_id': user_id,
                'action': action,
                'entity_type': entity_type,
                'entity_id': entity_id,
                'details': json.dumps(details),
                'ip_address': ip_address
            })
            conn.commit()
    except Exception as e:
        logger.error(f"Audit log error: {e}")

# ====================================================
# AUTHENTICATION ENDPOINTS
# ====================================================

@api_router.post("/auth/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """Admin panel user login"""
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT id, company_id, email, password_hash, full_name, role, status
            FROM company_users
            WHERE email = :email
        """), {'email': request.email}).fetchone()
        
        if not result:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        user_id, company_id, email, password_hash, full_name, role, status = result
        
        if status != 'active':
            raise HTTPException(status_code=403, detail="Account inactive")
        
        if not verify_password(request.password, password_hash):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Update last login
        conn.execute(text("""
            UPDATE company_users SET last_login_at = NOW() WHERE id = :id
        """), {'id': user_id})
        conn.commit()
        
        # Create token
        token = create_token(user_id, email, role, company_id)
        
        # Log audit
        log_audit(company_id, user_id, 'login', 'user', user_id, {'email': email})
        
        return {
            'token': token,
            'user': {
                'id': user_id,
                'email': email,
                'full_name': full_name,
                'role': role,
                'company_id': company_id
            }
        }

@api_router.get("/auth/me")
async def get_me(current_user: Dict = Depends(get_current_user)):
    """Get current user info"""
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT id, company_id, email, full_name, role, status
            FROM company_users
            WHERE id = :id
        """), {'id': current_user['user_id']}).fetchone()
        
        if not result:
            raise HTTPException(status_code=404, detail="User not found")
        
        user_id, company_id, email, full_name, role, status = result
        
        return {
            'id': user_id,
            'email': email,
            'full_name': full_name,
            'role': role,
            'company_id': company_id,
            'status': status
        }

# ====================================================
# COMPANY ENDPOINTS
# ====================================================

@api_router.get("/companies", response_model=List[CompanyResponse])
async def list_companies(current_user: Dict = Depends(get_current_user)):
    """List companies (super_admin only)"""
    if current_user['role'] != 'super_admin':
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    with engine.connect() as conn:
        results = conn.execute(text("""
            SELECT id, name, slug, contact_email, contact_phone, address, status,
                   max_hotspot_users, max_devices, created_at
            FROM companies
            ORDER BY created_at DESC
        """)).fetchall()
        
        companies = []
        for row in results:
            companies.append({
                'id': row[0],
                'name': row[1],
                'slug': row[2],
                'contact_email': row[3],
                'contact_phone': row[4],
                'address': row[5],
                'status': row[6],
                'max_hotspot_users': row[7],
                'max_devices': row[8],
                'created_at': row[9]
            })
        
        return companies

@api_router.post("/companies", response_model=CompanyResponse, status_code=status.HTTP_201_CREATED)
async def create_company(company: CompanyCreate, current_user: Dict = Depends(get_current_user)):
    """Create company (super_admin only)"""
    if current_user['role'] != 'super_admin':
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    with engine.connect() as conn:
        # Check slug uniqueness
        existing = conn.execute(text("SELECT id FROM companies WHERE slug = :slug"), 
                               {'slug': company.slug}).fetchone()
        if existing:
            raise HTTPException(status_code=400, detail="Slug already exists")
        
        result = conn.execute(text("""
            INSERT INTO companies (name, slug, contact_email, contact_phone, address, 
                                  max_hotspot_users, max_devices)
            VALUES (:name, :slug, :contact_email, :contact_phone, :address,
                   :max_hotspot_users, :max_devices)
        """), company.model_dump())
        conn.commit()
        
        company_id = result.lastrowid
        
        # Fetch created company
        created = conn.execute(text("""
            SELECT id, name, slug, contact_email, contact_phone, address, status,
                   max_hotspot_users, max_devices, created_at
            FROM companies WHERE id = :id
        """), {'id': company_id}).fetchone()
        
        log_audit(company_id, current_user['user_id'], 'create', 'company', company_id, 
                 {'name': company.name})
        
        return {
            'id': created[0],
            'name': created[1],
            'slug': created[2],
            'contact_email': created[3],
            'contact_phone': created[4],
            'address': created[5],
            'status': created[6],
            'max_hotspot_users': created[7],
            'max_devices': created[8],
            'created_at': created[9]
        }

# ====================================================
# HOTSPOT USERS ENDPOINTS (CRITICAL)
# ====================================================

@api_router.get("/hotspot-users", response_model=List[HotspotUserResponse])
async def list_hotspot_users(current_user: Dict = Depends(get_current_user)):
    """List hotspot users for current company"""
    company_id = current_user['company_id']
    
    if current_user['role'] == 'super_admin':
        # Super admin can see all
        where_clause = "1=1"
        params = {}
    else:
        # Company users see only their company
        where_clause = "company_id = :company_id"
        params = {'company_id': company_id}
    
    with engine.connect() as conn:
        results = conn.execute(text(f"""
            SELECT id, company_id, username, full_name, email, phone, linked_mac_address,
                   max_sessions, simultaneous_use, valid_from, valid_until, bandwidth_limit,
                   status, created_at
            FROM hotspot_users
            WHERE {where_clause}
            ORDER BY created_at DESC
        """), params).fetchall()
        
        users = []
        for row in results:
            users.append({
                'id': row[0],
                'company_id': row[1],
                'username': row[2],
                'full_name': row[3],
                'email': row[4],
                'phone': row[5],
                'linked_mac_address': row[6],
                'max_sessions': row[7],
                'simultaneous_use': row[8],
                'valid_from': row[9],
                'valid_until': row[10],
                'bandwidth_limit': row[11],
                'status': row[12],
                'created_at': row[13]
            })
        
        return users

@api_router.post("/hotspot-users", response_model=HotspotUserResponse, status_code=status.HTTP_201_CREATED)
async def create_hotspot_user(user: HotspotUserCreate, current_user: Dict = Depends(get_current_user)):
    """Create hotspot user"""
    company_id = current_user['company_id']
    
    if not company_id and current_user['role'] != 'super_admin':
        raise HTTPException(status_code=403, detail="Company required")
    
    with engine.connect() as conn:
        # Check username uniqueness per company
        existing = conn.execute(text("""
            SELECT id FROM hotspot_users 
            WHERE company_id = :company_id AND username = :username
        """), {'company_id': company_id, 'username': user.username}).fetchone()
        
        if existing:
            raise HTTPException(status_code=400, detail="Username already exists in company")
        
        # Hash password
        password_hash = hash_password(user.password)
        
        # Insert user
        result = conn.execute(text("""
            INSERT INTO hotspot_users 
            (company_id, username, password_hash, full_name, email, phone, linked_mac_address,
             max_sessions, simultaneous_use, valid_from, valid_until, bandwidth_limit, created_by)
            VALUES 
            (:company_id, :username, :password_hash, :full_name, :email, :phone, :linked_mac_address,
             :max_sessions, :simultaneous_use, :valid_from, :valid_until, :bandwidth_limit, :created_by)
        """), {
            'company_id': company_id,
            'username': user.username,
            'password_hash': password_hash,
            'full_name': user.full_name,
            'email': user.email,
            'phone': user.phone,
            'linked_mac_address': user.linked_mac_address,
            'max_sessions': user.max_sessions,
            'simultaneous_use': user.simultaneous_use,
            'valid_from': user.valid_from,
            'valid_until': user.valid_until,
            'bandwidth_limit': user.bandwidth_limit,
            'created_by': current_user['user_id']
        })
        conn.commit()
        
        user_id = result.lastrowid
        
        # Fetch created user
        created = conn.execute(text("""
            SELECT id, company_id, username, full_name, email, phone, linked_mac_address,
                   max_sessions, simultaneous_use, valid_from, valid_until, bandwidth_limit,
                   status, created_at
            FROM hotspot_users WHERE id = :id
        """), {'id': user_id}).fetchone()
        
        log_audit(company_id, current_user['user_id'], 'create', 'hotspot_user', user_id,
                 {'username': user.username})
        
        return {
            'id': created[0],
            'company_id': created[1],
            'username': created[2],
            'full_name': created[3],
            'email': created[4],
            'phone': created[5],
            'linked_mac_address': created[6],
            'max_sessions': created[7],
            'simultaneous_use': created[8],
            'valid_from': created[9],
            'valid_until': created[10],
            'bandwidth_limit': created[11],
            'status': created[12],
            'created_at': created[13]
        }

@api_router.patch("/hotspot-users/{user_id}", response_model=HotspotUserResponse)
async def update_hotspot_user(user_id: int, user_update: HotspotUserUpdate, 
                              current_user: Dict = Depends(get_current_user)):
    """Update hotspot user"""
    with engine.connect() as conn:
        # Check if user exists and belongs to company
        existing = conn.execute(text("""
            SELECT company_id FROM hotspot_users WHERE id = :id
        """), {'id': user_id}).fetchone()
        
        if not existing:
            raise HTTPException(status_code=404, detail="User not found")
        
        if current_user['role'] != 'super_admin' and existing[0] != current_user['company_id']:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        
        # Build update query
        updates = []
        params = {'id': user_id}
        
        if user_update.password:
            updates.append("password_hash = :password_hash")
            params['password_hash'] = hash_password(user_update.password)
        
        if user_update.full_name is not None:
            updates.append("full_name = :full_name")
            params['full_name'] = user_update.full_name
        
        if user_update.email is not None:
            updates.append("email = :email")
            params['email'] = user_update.email
        
        if user_update.phone is not None:
            updates.append("phone = :phone")
            params['phone'] = user_update.phone
        
        if user_update.linked_mac_address is not None:
            updates.append("linked_mac_address = :linked_mac_address")
            params['linked_mac_address'] = user_update.linked_mac_address
        
        if user_update.max_sessions is not None:
            updates.append("max_sessions = :max_sessions")
            params['max_sessions'] = user_update.max_sessions
        
        if user_update.simultaneous_use is not None:
            updates.append("simultaneous_use = :simultaneous_use")
            params['simultaneous_use'] = user_update.simultaneous_use
        
        if user_update.valid_from is not None:
            updates.append("valid_from = :valid_from")
            params['valid_from'] = user_update.valid_from
        
        if user_update.valid_until is not None:
            updates.append("valid_until = :valid_until")
            params['valid_until'] = user_update.valid_until
        
        if user_update.bandwidth_limit is not None:
            updates.append("bandwidth_limit = :bandwidth_limit")
            params['bandwidth_limit'] = user_update.bandwidth_limit
        
        if user_update.status is not None:
            updates.append("status = :status")
            params['status'] = user_update.status
        
        if updates:
            conn.execute(text(f"""
                UPDATE hotspot_users SET {', '.join(updates)} WHERE id = :id
            """), params)
            conn.commit()
        
        # Fetch updated user
        updated = conn.execute(text("""
            SELECT id, company_id, username, full_name, email, phone, linked_mac_address,
                   max_sessions, simultaneous_use, valid_from, valid_until, bandwidth_limit,
                   status, created_at
            FROM hotspot_users WHERE id = :id
        """), {'id': user_id}).fetchone()
        
        log_audit(existing[0], current_user['user_id'], 'update', 'hotspot_user', user_id, 
                 {'fields': list(params.keys())})
        
        return {
            'id': updated[0],
            'company_id': updated[1],
            'username': updated[2],
            'full_name': updated[3],
            'email': updated[4],
            'phone': updated[5],
            'linked_mac_address': updated[6],
            'max_sessions': updated[7],
            'simultaneous_use': updated[8],
            'valid_from': updated[9],
            'valid_until': updated[10],
            'bandwidth_limit': updated[11],
            'status': updated[12],
            'created_at': updated[13]
        }

@api_router.delete("/hotspot-users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_hotspot_user(user_id: int, current_user: Dict = Depends(get_current_user)):
    """Delete hotspot user"""
    with engine.connect() as conn:
        # Check if user exists
        existing = conn.execute(text("""
            SELECT company_id, username FROM hotspot_users WHERE id = :id
        """), {'id': user_id}).fetchone()
        
        if not existing:
            raise HTTPException(status_code=404, detail="User not found")
        
        if current_user['role'] != 'super_admin' and existing[0] != current_user['company_id']:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        
        conn.execute(text("DELETE FROM hotspot_users WHERE id = :id"), {'id': user_id})
        conn.commit()
        
        log_audit(existing[0], current_user['user_id'], 'delete', 'hotspot_user', user_id,
                 {'username': existing[1]})

# ====================================================
# DEVICE ENDPOINTS (MAC Authorization)
# ====================================================

@api_router.get("/devices", response_model=List[DeviceResponse])
async def list_devices(current_user: Dict = Depends(get_current_user)):
    """List authorized devices"""
    company_id = current_user['company_id']
    
    if current_user['role'] == 'super_admin':
        where_clause = "1=1"
        params = {}
    else:
        where_clause = "company_id = :company_id"
        params = {'company_id': company_id}
    
    with engine.connect() as conn:
        results = conn.execute(text(f"""
            SELECT id, company_id, mac_address, device_name, device_type, owner_name,
                   owner_email, authorization_type, status, valid_from, valid_until,
                   notes, created_at
            FROM devices
            WHERE {where_clause}
            ORDER BY created_at DESC
        """), params).fetchall()
        
        devices = []
        for row in results:
            devices.append({
                'id': row[0],
                'company_id': row[1],
                'mac_address': row[2],
                'device_name': row[3],
                'device_type': row[4],
                'owner_name': row[5],
                'owner_email': row[6],
                'authorization_type': row[7],
                'status': row[8],
                'valid_from': row[9],
                'valid_until': row[10],
                'notes': row[11],
                'created_at': row[12]
            })
        
        return devices

@api_router.post("/devices", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
async def create_device(device: DeviceCreate, current_user: Dict = Depends(get_current_user)):
    """Authorize device (MAC)"""
    company_id = current_user['company_id']
    
    with engine.connect() as conn:
        # Check MAC uniqueness per company
        existing = conn.execute(text("""
            SELECT id FROM devices 
            WHERE company_id = :company_id AND mac_address = :mac_address
        """), {'company_id': company_id, 'mac_address': device.mac_address}).fetchone()
        
        if existing:
            raise HTTPException(status_code=400, detail="Device already exists")
        
        result = conn.execute(text("""
            INSERT INTO devices
            (company_id, mac_address, device_name, device_type, owner_name, owner_email,
             authorization_type, valid_from, valid_until, notes, created_by)
            VALUES
            (:company_id, :mac_address, :device_name, :device_type, :owner_name, :owner_email,
             :authorization_type, :valid_from, :valid_until, :notes, :created_by)
        """), {
            'company_id': company_id,
            'mac_address': device.mac_address,
            'device_name': device.device_name,
            'device_type': device.device_type,
            'owner_name': device.owner_name,
            'owner_email': device.owner_email,
            'authorization_type': device.authorization_type,
            'valid_from': device.valid_from,
            'valid_until': device.valid_until,
            'notes': device.notes,
            'created_by': current_user['user_id']
        })
        conn.commit()
        
        device_id = result.lastrowid
        
        created = conn.execute(text("""
            SELECT id, company_id, mac_address, device_name, device_type, owner_name,
                   owner_email, authorization_type, status, valid_from, valid_until,
                   notes, created_at
            FROM devices WHERE id = :id
        """), {'id': device_id}).fetchone()
        
        log_audit(company_id, current_user['user_id'], 'create', 'device', device_id,
                 {'mac': device.mac_address})
        
        return {
            'id': created[0],
            'company_id': created[1],
            'mac_address': created[2],
            'device_name': created[3],
            'device_type': created[4],
            'owner_name': created[5],
            'owner_email': created[6],
            'authorization_type': created[7],
            'status': created[8],
            'valid_from': created[9],
            'valid_until': created[10],
            'notes': created[11],
            'created_at': created[12]
        }

# ====================================================
# FIREWALL ENDPOINTS
# ====================================================

@api_router.get("/firewalls", response_model=List[FirewallResponse])
async def list_firewalls(current_user: Dict = Depends(get_current_user)):
    """List firewalls (NAS)"""
    company_id = current_user['company_id']
    
    if current_user['role'] == 'super_admin':
        where_clause = "1=1"
        params = {}
    else:
        where_clause = "company_id = :company_id"
        params = {'company_id': company_id}
    
    with engine.connect() as conn:
        results = conn.execute(text(f"""
            SELECT id, company_id, nas_identifier, nas_ip_address, nas_type, nas_secret,
                   location, description, api_key, status, last_seen_at, created_at
            FROM firewalls
            WHERE {where_clause}
            ORDER BY created_at DESC
        """), params).fetchall()
        
        firewalls = []
        for row in results:
            firewalls.append({
                'id': row[0],
                'company_id': row[1],
                'nas_identifier': row[2],
                'nas_ip_address': row[3],
                'nas_type': row[4],
                'nas_secret': row[5],
                'location': row[6],
                'description': row[7],
                'api_key': row[8],
                'status': row[9],
                'last_seen_at': row[10],
                'created_at': row[11]
            })
        
        return firewalls

@api_router.post("/firewalls", response_model=FirewallResponse, status_code=status.HTTP_201_CREATED)
async def create_firewall(firewall: FirewallCreate, current_user: Dict = Depends(get_current_user)):
    """Register firewall (NAS)"""
    company_id = current_user['company_id']
    
    with engine.connect() as conn:
        # Check uniqueness
        existing = conn.execute(text("""
            SELECT id FROM firewalls WHERE nas_identifier = :nas_identifier
        """), {'nas_identifier': firewall.nas_identifier}).fetchone()
        
        if existing:
            raise HTTPException(status_code=400, detail="NAS identifier already exists")
        
        # Generate secrets
        nas_secret = generate_nas_secret()
        api_key = generate_api_key()
        
        result = conn.execute(text("""
            INSERT INTO firewalls
            (company_id, nas_identifier, nas_ip_address, nas_type, nas_secret, api_key,
             location, description)
            VALUES
            (:company_id, :nas_identifier, :nas_ip_address, :nas_type, :nas_secret, :api_key,
             :location, :description)
        """), {
            'company_id': company_id,
            'nas_identifier': firewall.nas_identifier,
            'nas_ip_address': firewall.nas_ip_address,
            'nas_type': firewall.nas_type,
            'nas_secret': nas_secret,
            'api_key': api_key,
            'location': firewall.location,
            'description': firewall.description
        })
        conn.commit()
        
        firewall_id = result.lastrowid
        
        created = conn.execute(text("""
            SELECT id, company_id, nas_identifier, nas_ip_address, nas_type, nas_secret,
                   location, description, api_key, status, last_seen_at, created_at
            FROM firewalls WHERE id = :id
        """), {'id': firewall_id}).fetchone()
        
        log_audit(company_id, current_user['user_id'], 'create', 'firewall', firewall_id,
                 {'nas_identifier': firewall.nas_identifier})
        
        return {
            'id': created[0],
            'company_id': created[1],
            'nas_identifier': created[2],
            'nas_ip_address': created[3],
            'nas_type': created[4],
            'nas_secret': created[5],
            'location': created[6],
            'description': created[7],
            'api_key': created[8],
            'status': created[9],
            'last_seen_at': created[10],
            'created_at': created[11]
        }

# ====================================================
# SESSION ENDPOINTS
# ====================================================

@api_router.get("/sessions", response_model=List[RadiusSessionResponse])
async def list_sessions(active_only: bool = True, current_user: Dict = Depends(get_current_user)):
    """List RADIUS sessions"""
    company_id = current_user['company_id']
    
    if current_user['role'] == 'super_admin':
        where_clause = "1=1"
        params = {}
    else:
        where_clause = "company_id = :company_id"
        params = {'company_id': company_id}
    
    if active_only:
        where_clause += " AND status = 'active'"
    
    with engine.connect() as conn:
        results = conn.execute(text(f"""
            SELECT id, session_id, company_id, username, mac_address, ip_address,
                   nas_identifier, nas_ip_address, session_start, session_stop,
                   session_duration, input_octets, output_octets, terminate_cause, status
            FROM radius_sessions
            WHERE {where_clause}
            ORDER BY session_start DESC
            LIMIT 1000
        """), params).fetchall()
        
        sessions = []
        for row in results:
            sessions.append({
                'id': row[0],
                'session_id': row[1],
                'company_id': row[2],
                'username': row[3],
                'mac_address': row[4],
                'ip_address': row[5],
                'nas_identifier': row[6],
                'nas_ip_address': row[7],
                'session_start': row[8],
                'session_stop': row[9],
                'session_duration': row[10],
                'input_octets': row[11],
                'output_octets': row[12],
                'terminate_cause': row[13],
                'status': row[14]
            })
        
        return sessions

# ====================================================
# VOUCHER ENDPOINTS
# ====================================================

@api_router.get("/vouchers", response_model=List[VoucherResponse])
async def list_vouchers(current_user: Dict = Depends(get_current_user)):
    """List vouchers"""
    company_id = current_user['company_id']
    
    if current_user['role'] == 'super_admin':
        where_clause = "1=1"
        params = {}
    else:
        where_clause = "company_id = :company_id"
        params = {'company_id': company_id}
    
    with engine.connect() as conn:
        results = conn.execute(text(f"""
            SELECT id, company_id, voucher_code, voucher_type, max_uses, current_uses,
                   bandwidth_limit, time_limit_minutes, valid_from, valid_until, status, created_at
            FROM vouchers
            WHERE {where_clause}
            ORDER BY created_at DESC
        """), params).fetchall()
        
        vouchers = []
        for row in results:
            vouchers.append({
                'id': row[0],
                'company_id': row[1],
                'voucher_code': row[2],
                'voucher_type': row[3],
                'max_uses': row[4],
                'current_uses': row[5],
                'bandwidth_limit': row[6],
                'time_limit_minutes': row[7],
                'valid_from': row[8],
                'valid_until': row[9],
                'status': row[10],
                'created_at': row[11]
            })
        
        return vouchers

@api_router.post("/vouchers", response_model=List[VoucherResponse], status_code=status.HTTP_201_CREATED)
async def create_vouchers(voucher: VoucherCreate, current_user: Dict = Depends(get_current_user)):
    """Generate vouchers"""
    company_id = current_user['company_id']
    
    created_vouchers = []
    
    with engine.connect() as conn:
        for _ in range(voucher.quantity):
            voucher_code = generate_voucher_code()
            
            result = conn.execute(text("""
                INSERT INTO vouchers
                (company_id, voucher_code, voucher_type, max_uses, bandwidth_limit,
                 time_limit_minutes, valid_from, valid_until, created_by)
                VALUES
                (:company_id, :voucher_code, :voucher_type, :max_uses, :bandwidth_limit,
                 :time_limit_minutes, :valid_from, :valid_until, :created_by)
            """), {
                'company_id': company_id,
                'voucher_code': voucher_code,
                'voucher_type': voucher.voucher_type,
                'max_uses': voucher.max_uses,
                'bandwidth_limit': voucher.bandwidth_limit,
                'time_limit_minutes': voucher.time_limit_minutes,
                'valid_from': voucher.valid_from,
                'valid_until': voucher.valid_until,
                'created_by': current_user['user_id']
            })
            
            voucher_id = result.lastrowid
            
            created = conn.execute(text("""
                SELECT id, company_id, voucher_code, voucher_type, max_uses, current_uses,
                       bandwidth_limit, time_limit_minutes, valid_from, valid_until, status, created_at
                FROM vouchers WHERE id = :id
            """), {'id': voucher_id}).fetchone()
            
            created_vouchers.append({
                'id': created[0],
                'company_id': created[1],
                'voucher_code': created[2],
                'voucher_type': created[3],
                'max_uses': created[4],
                'current_uses': created[5],
                'bandwidth_limit': created[6],
                'time_limit_minutes': created[7],
                'valid_from': created[8],
                'valid_until': created[9],
                'status': created[10],
                'created_at': created[11]
            })
        
        conn.commit()
        
        log_audit(company_id, current_user['user_id'], 'create', 'vouchers', None,
                 {'quantity': voucher.quantity})
    
    return created_vouchers

# ====================================================
# RADIUS INTEGRATION ENDPOINTS
# ====================================================

@api_router.post("/radius/authorize")
async def radius_authorize(request: RadiusAuthRequest):
    """FreeRADIUS REST authorization endpoint"""
    # This is called by FreeRADIUS via REST module
    # Additional validation logic can be added here
    return {"result": "ok"}

@api_router.post("/radius/accounting")
async def radius_accounting(request: RadiusAccountingRequest):
    """FreeRADIUS REST accounting endpoint"""
    # This is called by FreeRADIUS via REST module
    return {"result": "ok"}

@api_router.post("/radius/post-auth")
async def radius_post_auth(request: Dict[str, Any]):
    """FreeRADIUS REST post-auth endpoint"""
    # This is called by FreeRADIUS via REST module
    return {"result": "ok"}

# ====================================================
# STATISTICS & DASHBOARD
# ====================================================

@api_router.get("/dashboard/stats")
async def get_dashboard_stats(current_user: Dict = Depends(get_current_user)):
    """Get dashboard statistics"""
    company_id = current_user['company_id']
    
    if current_user['role'] == 'super_admin':
        where_clause = "1=1"
        params = {}
    else:
        where_clause = "company_id = :company_id"
        params = {'company_id': company_id}
    
    with engine.connect() as conn:
        # Hotspot users count
        hotspot_users = conn.execute(text(f"""
            SELECT COUNT(*) FROM hotspot_users WHERE {where_clause}
        """), params).fetchone()[0]
        
        # Active hotspot users
        active_hotspot_users = conn.execute(text(f"""
            SELECT COUNT(*) FROM hotspot_users WHERE {where_clause} AND status = 'active'
        """), params).fetchone()[0]
        
        # Devices count
        devices = conn.execute(text(f"""
            SELECT COUNT(*) FROM devices WHERE {where_clause}
        """), params).fetchone()[0]
        
        # Active devices
        active_devices = conn.execute(text(f"""
            SELECT COUNT(*) FROM devices WHERE {where_clause} AND status = 'authorized'
        """), params).fetchone()[0]
        
        # Active sessions
        active_sessions = conn.execute(text(f"""
            SELECT COUNT(*) FROM radius_sessions WHERE {where_clause} AND status = 'active'
        """), params).fetchone()[0]
        
        # Firewalls count
        firewalls = conn.execute(text(f"""
            SELECT COUNT(*) FROM firewalls WHERE {where_clause}
        """), params).fetchone()[0]
        
        return {
            'hotspot_users': hotspot_users,
            'active_hotspot_users': active_hotspot_users,
            'devices': devices,
            'active_devices': active_devices,
            'active_sessions': active_sessions,
            'firewalls': firewalls
        }

# ====================================================
# ROOT ENDPOINT
# ====================================================

@api_router.get("/")
async def root():
    return {
        "name": "Hotspot Authentication Platform API",
        "version": "1.0.0",
        "status": "operational"
    }

# Include router
app.include_router(api_router)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
