-- Smart Plant Monitor database (MySQL).
-- The app also makes these tables itself when it starts, so this file is
-- only needed to set the database up by hand.

CREATE DATABASE IF NOT EXISTS plantmonitor CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE plantmonitor;

CREATE TABLE IF NOT EXISTS `user` (
    `userID` INT NOT NULL AUTO_INCREMENT,
    `name` VARCHAR(100) NOT NULL,
    `email` VARCHAR(255) NOT NULL,
    `passwordHash` VARCHAR(255) NOT NULL,
    PRIMARY KEY (`userID`),
    CONSTRAINT `uq_user_email` UNIQUE (`email`)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `reading` (
    `readingID` INT NOT NULL AUTO_INCREMENT,
    `deviceID` VARCHAR(32) NOT NULL,
    `soilDry` BOOLEAN NOT NULL,
    `temperature` FLOAT NULL,
    `humidity` FLOAT NULL,
    `light` BOOLEAN NULL,
    `ledOn` BOOLEAN NOT NULL DEFAULT FALSE,
    `simulated` BOOLEAN NOT NULL DEFAULT FALSE,
    `recordedAt` DATETIME NOT NULL,
    PRIMARY KEY (`readingID`),
    INDEX `ix_reading_recordedAt` (`recordedAt`)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `setting` (
    `settingID` INT NOT NULL,
    `minTemperature` INT NOT NULL DEFAULT 15,
    `maxTemperature` INT NOT NULL DEFAULT 28,
    PRIMARY KEY (`settingID`)
) ENGINE=InnoDB;

-- The one settings row
INSERT IGNORE INTO `setting` (`settingID`, `minTemperature`, `maxTemperature`) VALUES (1, 15, 28);
