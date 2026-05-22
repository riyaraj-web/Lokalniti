-- Initialize PostGIS extension and create database schema
-- This file is automatically executed when the PostgreSQL container starts

-- Enable PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name       VARCHAR(100),
    phone      VARCHAR(15) UNIQUE NOT NULL,
    pincode    VARCHAR(10) NOT NULL,
    location   GEOGRAPHY(Point, 4326),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create shops table
CREATE TABLE IF NOT EXISTS shops (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name       VARCHAR(200) NOT NULL,
    category   VARCHAR(50) NOT NULL,
    location   GEOGRAPHY(Point, 4326) NOT NULL,
    address    TEXT,
    pincode    VARCHAR(10),
    phone      VARCHAR(15),
    is_open    BOOLEAN DEFAULT true,
    verified   BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create spatial index on shops location
CREATE INDEX IF NOT EXISTS shops_location_idx ON shops USING GIST(location);

-- Create index on shops category for faster filtering
CREATE INDEX IF NOT EXISTS shops_category_idx ON shops(category);

-- Create index on shops pincode
CREATE INDEX IF NOT EXISTS shops_pincode_idx ON shops(pincode);

-- Create posts table
CREATE TABLE IF NOT EXISTS posts (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID REFERENCES users(id) ON DELETE CASCADE,
    shop_id     UUID REFERENCES shops(id) ON DELETE SET NULL,
    content     TEXT NOT NULL,
    category    VARCHAR(50),
    upvotes     INT DEFAULT 0,
    ai_verified BOOLEAN DEFAULT false,
    created_at  TIMESTAMP DEFAULT NOW()
);

-- Create index on posts for faster queries
CREATE INDEX IF NOT EXISTS posts_user_id_idx ON posts(user_id);
CREATE INDEX IF NOT EXISTS posts_shop_id_idx ON posts(shop_id);
CREATE INDEX IF NOT EXISTS posts_created_at_idx ON posts(created_at DESC);
CREATE INDEX IF NOT EXISTS posts_category_idx ON posts(category);

-- Create alerts table
CREATE TABLE IF NOT EXISTS alerts (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id    UUID REFERENCES users(id) ON DELETE CASCADE,
    keyword    VARCHAR(100) NOT NULL,
    radius_km  FLOAT DEFAULT 2.0,
    is_active  BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create index on alerts for faster queries
CREATE INDEX IF NOT EXISTS alerts_user_id_idx ON alerts(user_id);
CREATE INDEX IF NOT EXISTS alerts_is_active_idx ON alerts(is_active);

-- Create OTP verification table for authentication
CREATE TABLE IF NOT EXISTS otp_verifications (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    phone      VARCHAR(15) NOT NULL,
    otp_code   VARCHAR(6) NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    verified   BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create index on OTP table
CREATE INDEX IF NOT EXISTS otp_phone_idx ON otp_verifications(phone);
CREATE INDEX IF NOT EXISTS otp_expires_at_idx ON otp_verifications(expires_at);

-- Insert a test user for development
INSERT INTO users (name, phone, pincode, location) 
VALUES (
    'Test User',
    '+919999999999',
    '201001',
    ST_GeogFromText('POINT(77.43 28.66)')
) ON CONFLICT (phone) DO NOTHING;
