-- KinoBot Supabase Database Schema
-- Execute this SQL in Supabase SQL editor to create all tables

-- ==================== USERS TABLE ====================
CREATE TABLE users (
  id BIGSERIAL PRIMARY KEY,
  telegram_id BIGINT UNIQUE NOT NULL,
  username VARCHAR(255),
  first_seen TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
  last_seen TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_telegram_id ON users(telegram_id);
CREATE INDEX idx_users_last_seen ON users(last_seen);

-- ==================== MOVIES TABLE ====================
CREATE TABLE movies (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  code VARCHAR(50) UNIQUE NOT NULL,
  title VARCHAR(255) NOT NULL,
  description TEXT,
  genre VARCHAR(100),
  year INTEGER,
  rating DECIMAL(3, 1) DEFAULT 0,
  file_id TEXT,
  poster_url VARCHAR(500),
  created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_movies_code ON movies(code);
CREATE INDEX idx_movies_title ON movies(title);
CREATE INDEX idx_movies_genre ON movies(genre);
CREATE INDEX idx_movies_year ON movies(year);
CREATE INDEX idx_movies_rating ON movies(rating DESC);

-- ==================== CHANNELS TABLE ====================
CREATE TABLE channels (
  id BIGSERIAL PRIMARY KEY,
  channel_id BIGINT UNIQUE NOT NULL,
  channel_name VARCHAR(255) NOT NULL,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_channels_channel_id ON channels(channel_id);

-- ==================== VIEW: MOVIE STATISTICS ====================
CREATE OR REPLACE VIEW movie_stats AS
SELECT 
  COUNT(DISTINCT id) as total_movies,
  COUNT(DISTINCT CASE WHEN year = EXTRACT(YEAR FROM CURRENT_DATE) THEN id END) as movies_this_year,
  AVG(rating) as avg_rating,
  MAX(rating) as highest_rating,
  MIN(rating) as lowest_rating
FROM movies;

-- ==================== VIEW: USER STATISTICS ====================
CREATE OR REPLACE VIEW user_stats AS
SELECT 
  COUNT(DISTINCT id) as total_users,
  COUNT(DISTINCT CASE WHEN DATE(last_seen) = CURRENT_DATE THEN id END) as dau,
  COUNT(DISTINCT CASE WHEN last_seen >= CURRENT_DATE - INTERVAL '30 days' THEN id END) as mau,
  AVG(EXTRACT(EPOCH FROM (last_seen - first_seen)) / 3600) as avg_session_hours
FROM users;

-- ==================== ROW LEVEL SECURITY (OPTIONAL) ====================
-- Enable RLS for production
-- ALTER TABLE users ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE movies ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE channels ENABLE ROW LEVEL SECURITY;

-- ==================== INITIAL DATA (OPTIONAL) ====================
-- You can add initial movies here
-- INSERT INTO movies (code, title, description, genre, year, rating, poster_url)
-- VALUES 
-- ('MOV001', 'Avatar', 'Distant world of Pandora...', 'Sci-Fi', 2009, 8.3, 'https://example.com/avatar.jpg'),
-- ('MOV002', 'Inception', 'A sci-fi thriller about dreams...', 'Sci-Fi', 2010, 8.8, 'https://example.com/inception.jpg');

-- ==================== BACKUP OF TABLE STRUCTURE ====================
-- Use this if you need to recreate tables

-- DROP TABLE IF EXISTS channels;
-- DROP TABLE IF EXISTS movies;
-- DROP TABLE IF EXISTS users;
-- DROP VIEW IF EXISTS movie_stats;
-- DROP VIEW IF EXISTS user_stats;
