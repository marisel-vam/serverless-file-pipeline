CREATE DATABASE fileprocessing;
USE fileprocessing;

CREATE TABLE uploads (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  filename     VARCHAR(255),
  row_count    INT,
  status       VARCHAR(50),
  processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE records (
  id        INT AUTO_INCREMENT PRIMARY KEY,
  upload_id INT,
  name      VARCHAR(255),
  email     VARCHAR(255),
  amount    DECIMAL(10,2),
  FOREIGN KEY(upload_id) REFERENCES uploads(id)
);