DROP DATABASE IF EXISTS car_rental;
CREATE DATABASE rental_car CHARACTER SET utf8mb4;
USE car_rental;

CREATE TABLE office (
  office_id INT AUTO_INCREMENT PRIMARY KEY,
  name      VARCHAR(100) NOT NULL,
  city      VARCHAR(60)  NOT NULL,
  country   VARCHAR(60)  NOT NULL
) ENGINE=InnoDB;

CREATE TABLE customer (
  customer_id INT AUTO_INCREMENT PRIMARY KEY,
  name        VARCHAR(100) NOT NULL,
  email       VARCHAR(100) NOT NULL UNIQUE,
  password    VARCHAR(100) NOT NULL,
  phone       VARCHAR(30),
  address     VARCHAR(200),
  license_no  VARCHAR(40)  NOT NULL UNIQUE,
  created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE car (
  plate_id     VARCHAR(20) PRIMARY KEY,
  brand        VARCHAR(40) NOT NULL,
  model        VARCHAR(40) NOT NULL,
  year         INT NOT NULL,
  color        VARCHAR(30),
  transmission ENUM('Manual','Automatic'),
  fuel         ENUM('Petrol','Diesel','Electric','Hybrid'),
  seats        INT NOT NULL,
  daily_rate   DECIMAL(10,2) NOT NULL,
  status       ENUM('active','out_of_service','rented') NOT NULL DEFAULT 'active',
  office_id    INT NOT NULL,
  FOREIGN KEY (office_id) REFERENCES office(office_id)
) ENGINE=InnoDB;

CREATE TABLE reservation (
  res_id        INT AUTO_INCREMENT PRIMARY KEY,
  customer_id   INT NOT NULL,
  plate_id      VARCHAR(20) NOT NULL,
  pickup_office INT NOT NULL,
  return_office INT NOT NULL,
  start_date    DATE NOT NULL,
  end_date      DATE NOT NULL,
  status        ENUM('reserved','picked_up','returned','cancelled') NOT NULL DEFAULT 'reserved',
  picked_up_on  DATE NULL,
  returned_on   DATE NULL,
  FOREIGN KEY (customer_id)   REFERENCES customer(customer_id),
  FOREIGN KEY (plate_id)      REFERENCES car(plate_id),
  FOREIGN KEY (pickup_office) REFERENCES office(office_id),
  FOREIGN KEY (return_office) REFERENCES office(office_id)
) ENGINE=InnoDB;

CREATE TABLE payment (
  payment_id INT AUTO_INCREMENT PRIMARY KEY,
  res_id     INT NOT NULL,
  amount     DECIMAL(10,2) NOT NULL,
  method     ENUM('Cash','Card','Online') NOT NULL,
  pay_date   DATE NOT NULL,
  FOREIGN KEY (res_id) REFERENCES reservation(res_id)
) ENGINE=InnoDB;
