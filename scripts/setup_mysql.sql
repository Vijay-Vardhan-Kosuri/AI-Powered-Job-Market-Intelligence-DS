-- CareerScope MySQL 8.0 Database Initialization Script
CREATE DATABASE IF NOT EXISTS careerscope_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- Optional dedicated application user (update password before use):
-- CREATE USER IF NOT EXISTS 'careerscope_user'@'localhost' IDENTIFIED BY 'ChangeThisStrongPassword!';
-- GRANT ALL PRIVILEGES ON careerscope_db.* TO 'careerscope_user'@'localhost';
-- FLUSH PRIVILEGES;
