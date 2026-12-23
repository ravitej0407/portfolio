-- =========================================================
-- RaviTejCodeSphere — MySQL Database Schema (MySQL 8+ / 9+)
-- Run this directly in MySQL Workbench or via:
--   mysql -u root -p < backend/schema.sql
-- =========================================================

CREATE DATABASE IF NOT EXISTS portfolio_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE portfolio_db;

-- 1. Site profile (single row: id = 1)
CREATE TABLE IF NOT EXISTS site_profile (
  id TINYINT UNSIGNED PRIMARY KEY,
  brand_name VARCHAR(100) NOT NULL,
  brand_handle VARCHAR(100) NOT NULL,
  logo_short VARCHAR(10) NOT NULL,
  copyright_year SMALLINT UNSIGNED NOT NULL,
  hero_greeting VARCHAR(80) NOT NULL,
  hero_name VARCHAR(100) NOT NULL,
  hero_main_title VARCHAR(160) NOT NULL,
  hero_tagline TEXT NOT NULL,
  typing_phrases JSON NOT NULL,
  availability VARCHAR(140) NOT NULL,
  profile_image VARCHAR(255) NOT NULL,
  profile_alt VARCHAR(140) NOT NULL,
  profile_badge VARCHAR(120) NOT NULL,
  about_eyebrow VARCHAR(60) NOT NULL,
  about_title VARCHAR(200) NOT NULL,
  about_paragraphs JSON NOT NULL,
  about_highlights JSON NOT NULL,
  about_meta JSON NOT NULL,
  contact_email VARCHAR(160) NOT NULL,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Education & learning timeline
CREATE TABLE IF NOT EXISTS education_entries (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  period VARCHAR(80) NOT NULL,
  degree VARCHAR(180) NOT NULL,
  institution VARCHAR(180) NOT NULL,
  score VARCHAR(120) NULL,
  summary TEXT NOT NULL,
  tags JSON NOT NULL,
  display_order INT NOT NULL DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_education_degree (degree),
  INDEX idx_education_order (display_order)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Skill categories
CREATE TABLE IF NOT EXISTS skill_categories (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  slug VARCHAR(60) NOT NULL,
  label VARCHAR(100) NOT NULL,
  icon VARCHAR(80) NOT NULL,
  display_order INT NOT NULL DEFAULT 0,
  UNIQUE KEY uq_skill_category_slug (slug),
  INDEX idx_skill_categories_order (display_order)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Skills (normalized with FK to skill_categories)
CREATE TABLE IF NOT EXISTS skills (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  category_id INT UNSIGNED NOT NULL,
  name VARCHAR(100) NOT NULL,
  icon VARCHAR(80) NOT NULL,
  level VARCHAR(50) NOT NULL,
  tone ENUM('core', 'working', 'project', 'next') NOT NULL DEFAULT 'working',
  accent VARCHAR(20) NOT NULL DEFAULT '#00f2fe',
  description VARCHAR(255) NOT NULL,
  display_order INT NOT NULL DEFAULT 0,
  UNIQUE KEY uq_skill_per_category (category_id, name),
  INDEX idx_skills_order (category_id, display_order),
  CONSTRAINT fk_skills_category
    FOREIGN KEY (category_id) REFERENCES skill_categories(id)
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Featured projects
CREATE TABLE IF NOT EXISTS projects (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  slug VARCHAR(100) NOT NULL,
  title VARCHAR(160) NOT NULL,
  category VARCHAR(80) NOT NULL,
  icon VARCHAR(80) NOT NULL,
  gradient VARCHAR(255) NOT NULL,
  description TEXT NOT NULL,
  live_url VARCHAR(255) NULL,
  repo_url VARCHAR(255) NULL,
  is_featured BOOLEAN NOT NULL DEFAULT TRUE,
  click_count INT UNSIGNED NOT NULL DEFAULT 0,
  display_order INT NOT NULL DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_project_slug (slug),
  INDEX idx_projects_featured_order (is_featured, display_order),
  INDEX idx_projects_category (category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Project tags (normalized 1-to-many with FK to projects)
CREATE TABLE IF NOT EXISTS project_tags (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  project_id INT UNSIGNED NOT NULL,
  tag VARCHAR(60) NOT NULL,
  UNIQUE KEY uq_project_tag (project_id, tag),
  INDEX idx_project_tags_tag (tag),
  CONSTRAINT fk_project_tags_project
    FOREIGN KEY (project_id) REFERENCES projects(id)
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. Social links
CREATE TABLE IF NOT EXISTS social_links (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(60) NOT NULL,
  handle VARCHAR(120) NOT NULL,
  url VARCHAR(255) NOT NULL,
  icon VARCHAR(80) NOT NULL,
  display_order INT NOT NULL DEFAULT 0,
  UNIQUE KEY uq_social_name (name),
  INDEX idx_social_order (display_order)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 8. Contact form messages
CREATE TABLE IF NOT EXISTS contact_messages (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(160) NOT NULL,
  message TEXT NOT NULL,
  status ENUM('new', 'read', 'replied', 'archived') NOT NULL DEFAULT 'new',
  email_sent BOOLEAN NOT NULL DEFAULT FALSE,
  email_error VARCHAR(255) NULL,
  emailed_at TIMESTAMP NULL,
  ip_hash CHAR(64) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_messages_status_created (status, created_at),
  INDEX idx_messages_email (email),
  INDEX idx_messages_email_sent (email_sent)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 9. Lightweight privacy-friendly page view analytics
CREATE TABLE IF NOT EXISTS page_views (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  page_path VARCHAR(160) NOT NULL DEFAULT '/',
  visitor_hash CHAR(64) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_page_views_created (created_at),
  INDEX idx_page_views_path (page_path)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
