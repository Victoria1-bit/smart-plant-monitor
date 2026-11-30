-- Creates the database and a limited user for the app.
-- Run once on the server as root:  sudo mysql < create_app_user.sql
-- Replace CHANGE_ME with a long random password first, and put the same
-- password in DATABASE_URL in /opt/smart-plant-monitor/.env

CREATE DATABASE IF NOT EXISTS plantmonitor CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;

-- Only allowed to connect from the server itself
CREATE USER IF NOT EXISTS 'plantapp'@'localhost' IDENTIFIED BY 'CHANGE_ME';

-- CREATE is needed once so the app can make its tables on first start;
-- it is removed afterwards (see deployment.md)
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, INDEX ON plantmonitor.* TO 'plantapp'@'localhost';
FLUSH PRIVILEGES;
