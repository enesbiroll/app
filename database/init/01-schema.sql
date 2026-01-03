-- ====================================================
-- HOTSPOT AUTHENTICATION PLATFORM - DATABASE SCHEMA
-- MySQL 8.0+ | UTF8MB4 | InnoDB
-- ====================================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ====================================================
-- 1. COMPANIES TABLE
-- ====================================================
CREATE TABLE IF NOT EXISTS companies (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(100) NOT NULL UNIQUE,
    contact_email VARCHAR(255) NOT NULL,
    contact_phone VARCHAR(50),
    address TEXT,
    status ENUM('active', 'suspended', 'inactive') DEFAULT 'active',
    max_hotspot_users INT UNSIGNED DEFAULT 100,
    max_devices INT UNSIGNED DEFAULT 500,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_status (status),
    INDEX idx_slug (slug)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ====================================================
-- 2. COMPANY USERS (Admin Panel Users)
-- ====================================================
CREATE TABLE IF NOT EXISTS company_users (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    company_id BIGINT UNSIGNED,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role ENUM('super_admin', 'company_admin', 'company_manager') NOT NULL,
    status ENUM('active', 'inactive') DEFAULT 'active',
    last_login_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    INDEX idx_email (email),
    INDEX idx_company_role (company_id, role),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ====================================================
-- 3. HOTSPOT USERS (CRITICAL - Username/Password Auth)
-- ====================================================
CREATE TABLE IF NOT EXISTS hotspot_users (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    company_id BIGINT UNSIGNED NOT NULL,
    username VARCHAR(100) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    email VARCHAR(255),
    phone VARCHAR(50),
    linked_mac_address VARCHAR(17) NULL COMMENT 'Format: AA:BB:CC:DD:EE:FF',
    max_sessions INT UNSIGNED DEFAULT 1,
    simultaneous_use INT UNSIGNED DEFAULT 1,
    valid_from TIMESTAMP NULL,
    valid_until TIMESTAMP NULL,
    bandwidth_limit VARCHAR(50) COMMENT 'Format: upload/download in kbps',
    status ENUM('active', 'suspended', 'expired', 'inactive') DEFAULT 'active',
    created_by BIGINT UNSIGNED,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES company_users(id) ON DELETE SET NULL,
    UNIQUE KEY unique_username_per_company (company_id, username),
    INDEX idx_username (username),
    INDEX idx_mac (linked_mac_address),
    INDEX idx_status (status),
    INDEX idx_company (company_id),
    INDEX idx_validity (valid_from, valid_until)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ====================================================
-- 4. DEVICES (MAC Authorization)
-- ====================================================
CREATE TABLE IF NOT EXISTS devices (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    company_id BIGINT UNSIGNED NOT NULL,
    mac_address VARCHAR(17) NOT NULL COMMENT 'Format: AA:BB:CC:DD:EE:FF',
    device_name VARCHAR(255),
    device_type VARCHAR(100) COMMENT 'smartphone, laptop, tablet, iot',
    owner_name VARCHAR(255),
    owner_email VARCHAR(255),
    authorization_type ENUM('permanent', 'temporary', 'guest') DEFAULT 'permanent',
    status ENUM('authorized', 'blocked', 'pending') DEFAULT 'authorized',
    valid_from TIMESTAMP NULL,
    valid_until TIMESTAMP NULL,
    notes TEXT,
    created_by BIGINT UNSIGNED,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES company_users(id) ON DELETE SET NULL,
    UNIQUE KEY unique_mac_per_company (company_id, mac_address),
    INDEX idx_mac (mac_address),
    INDEX idx_status (status),
    INDEX idx_company (company_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ====================================================
-- 5. DEVICE IPS (IP + MAC Binding)
-- ====================================================
CREATE TABLE IF NOT EXISTS device_ips (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    device_id BIGINT UNSIGNED NOT NULL,
    ip_address VARCHAR(45) NOT NULL,
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_seen_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(id) ON DELETE CASCADE,
    INDEX idx_device (device_id),
    INDEX idx_ip (ip_address),
    INDEX idx_last_seen (last_seen_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ====================================================
-- 6. FIREWALLS (NAS Registry)
-- ====================================================
CREATE TABLE IF NOT EXISTS firewalls (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    company_id BIGINT UNSIGNED,
    nas_identifier VARCHAR(255) NOT NULL UNIQUE,
    nas_ip_address VARCHAR(45) NOT NULL,
    nas_type VARCHAR(50) COMMENT 'mikrotik, pfsense, fortigate, cisco, aruba, other',
    nas_secret VARCHAR(255) NOT NULL COMMENT 'RADIUS shared secret',
    location VARCHAR(255),
    description TEXT,
    api_key VARCHAR(255) UNIQUE COMMENT 'For REST API authentication',
    status ENUM('active', 'inactive', 'maintenance') DEFAULT 'active',
    last_seen_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    INDEX idx_nas_identifier (nas_identifier),
    INDEX idx_nas_ip (nas_ip_address),
    INDEX idx_company (company_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ====================================================
-- 7. RADIUS SESSIONS (Active Sessions)
-- ====================================================
CREATE TABLE IF NOT EXISTS radius_sessions (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL UNIQUE,
    company_id BIGINT UNSIGNED,
    username VARCHAR(100),
    mac_address VARCHAR(17) NOT NULL,
    ip_address VARCHAR(45),
    nas_identifier VARCHAR(255),
    nas_ip_address VARCHAR(45),
    session_start TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    session_stop TIMESTAMP NULL,
    session_duration INT UNSIGNED COMMENT 'in seconds',
    input_octets BIGINT UNSIGNED DEFAULT 0,
    output_octets BIGINT UNSIGNED DEFAULT 0,
    terminate_cause VARCHAR(50),
    status ENUM('active', 'stopped') DEFAULT 'active',
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    INDEX idx_session_id (session_id),
    INDEX idx_username (username),
    INDEX idx_mac (mac_address),
    INDEX idx_nas (nas_identifier),
    INDEX idx_status (status),
    INDEX idx_company (company_id),
    INDEX idx_session_times (session_start, session_stop)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ====================================================
-- 8. AUDIT LOGS
-- ====================================================
CREATE TABLE IF NOT EXISTS audit_logs (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    company_id BIGINT UNSIGNED,
    user_id BIGINT UNSIGNED COMMENT 'company_users.id',
    action VARCHAR(100) NOT NULL COMMENT 'create, update, delete, login, authorize, etc',
    entity_type VARCHAR(50) COMMENT 'company, user, device, firewall, etc',
    entity_id BIGINT UNSIGNED,
    details JSON,
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES company_users(id) ON DELETE SET NULL,
    INDEX idx_company (company_id),
    INDEX idx_user (user_id),
    INDEX idx_action (action),
    INDEX idx_entity (entity_type, entity_id),
    INDEX idx_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ====================================================
-- 9. VOUCHERS
-- ====================================================
CREATE TABLE IF NOT EXISTS vouchers (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    company_id BIGINT UNSIGNED NOT NULL,
    voucher_code VARCHAR(50) NOT NULL UNIQUE,
    voucher_type ENUM('single_use', 'multi_use', 'time_based') DEFAULT 'single_use',
    max_uses INT UNSIGNED DEFAULT 1,
    current_uses INT UNSIGNED DEFAULT 0,
    bandwidth_limit VARCHAR(50),
    time_limit_minutes INT UNSIGNED,
    valid_from TIMESTAMP NULL,
    valid_until TIMESTAMP NULL,
    status ENUM('active', 'used', 'expired', 'revoked') DEFAULT 'active',
    created_by BIGINT UNSIGNED,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES company_users(id) ON DELETE SET NULL,
    INDEX idx_voucher_code (voucher_code),
    INDEX idx_company (company_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ====================================================
-- 10. VOUCHER USAGE
-- ====================================================
CREATE TABLE IF NOT EXISTS voucher_usage (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    voucher_id BIGINT UNSIGNED NOT NULL,
    mac_address VARCHAR(17) NOT NULL,
    ip_address VARCHAR(45),
    used_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (voucher_id) REFERENCES vouchers(id) ON DELETE CASCADE,
    INDEX idx_voucher (voucher_id),
    INDEX idx_mac (mac_address)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ====================================================
-- 11. PMS INTEGRATIONS (Pluggable)
-- ====================================================
CREATE TABLE IF NOT EXISTS pms_integrations (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    company_id BIGINT UNSIGNED NOT NULL,
    pms_type VARCHAR(50) NOT NULL COMMENT 'opera, mews, protel, custom',
    api_endpoint VARCHAR(255),
    api_key VARCHAR(255),
    api_secret VARCHAR(255),
    config JSON COMMENT 'Additional configuration',
    status ENUM('active', 'inactive') DEFAULT 'active',
    last_sync_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    INDEX idx_company (company_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ====================================================
-- 12. GUESTS (PMS Integration)
-- ====================================================
CREATE TABLE IF NOT EXISTS guests (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    company_id BIGINT UNSIGNED NOT NULL,
    pms_integration_id BIGINT UNSIGNED,
    external_guest_id VARCHAR(100) COMMENT 'Guest ID from PMS',
    room_number VARCHAR(50),
    guest_name VARCHAR(255) NOT NULL,
    guest_email VARCHAR(255),
    guest_phone VARCHAR(50),
    tc_identity_hash VARCHAR(255) COMMENT 'KVKK compliant - salted hash only',
    check_in TIMESTAMP NULL,
    check_out TIMESTAMP NULL,
    status ENUM('checked_in', 'checked_out', 'cancelled') DEFAULT 'checked_in',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    FOREIGN KEY (pms_integration_id) REFERENCES pms_integrations(id) ON DELETE SET NULL,
    INDEX idx_company (company_id),
    INDEX idx_pms_integration (pms_integration_id),
    INDEX idx_external_id (external_guest_id),
    INDEX idx_room (room_number),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ====================================================
-- SEED DATA: Super Admin
-- ====================================================
INSERT INTO companies (name, slug, contact_email, status) VALUES 
('System', 'system', 'admin@system.local', 'active');

INSERT INTO company_users (company_id, email, password_hash, full_name, role, status) VALUES 
(1, 'admin@admin.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5ck0NzYZw1aga', 'Super Administrator', 'super_admin', 'active');
-- Default password: Admin@12345

SET FOREIGN_KEY_CHECKS = 1;