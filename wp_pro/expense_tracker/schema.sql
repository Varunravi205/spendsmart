-- ============================================================
--  SpendSmart – MySQL Database Schema
--  Run this in MySQL before starting the Django project.
-- ============================================================

CREATE DATABASE IF NOT EXISTS expense_tracker_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE expense_tracker_db;

-- Django built-in tables are created automatically via migrations.
-- The tables below mirror the Django ORM models for reference.

-- ------------------------------------------------------------
-- expenses_category
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS expenses_category (
    id    INT AUTO_INCREMENT PRIMARY KEY,
    name  VARCHAR(100) NOT NULL,
    icon  VARCHAR(50)  NOT NULL DEFAULT '💰',
    color VARCHAR(20)  NOT NULL DEFAULT '#6366f1'
);

-- ------------------------------------------------------------
-- expenses_expense
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS expenses_expense (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    title       VARCHAR(200)   NOT NULL,
    amount      DECIMAL(10,2)  NOT NULL,
    date        DATE           NOT NULL,
    description TEXT           NOT NULL DEFAULT '',
    created_at  DATETIME(6)    NOT NULL,
    updated_at  DATETIME(6)    NOT NULL,
    category_id INT            NULL,
    user_id     INT            NOT NULL,
    CONSTRAINT fk_expense_category FOREIGN KEY (category_id)
        REFERENCES expenses_category(id) ON DELETE SET NULL,
    CONSTRAINT fk_expense_user FOREIGN KEY (user_id)
        REFERENCES auth_user(id) ON DELETE CASCADE
);

-- Indexes for common queries
CREATE INDEX idx_expense_user_date     ON expenses_expense (user_id, date);
CREATE INDEX idx_expense_user_category ON expenses_expense (user_id, category_id);
