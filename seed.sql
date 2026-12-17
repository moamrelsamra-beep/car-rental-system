INSERT INTO office(name,city,country) VALUES
('Cairo Airport','Cairo','Egypt'),('Alexandria Downtown','Alexandria','Egypt'),
('Dubai Marina','Dubai','UAE'),('Heathrow','London','UK');

INSERT INTO customer(name,email,password,phone,address,license_no) VALUES
('Ahmed Hassan','ahmed@mail.com','pass','0100000001','Cairo','L-1001'),
('Sara Ali','sara@mail.com','pass','0100000002','Alexandria','L-1002'),
('John Smith','john@mail.com','pass','0447000003','London','L-1003'),
('Layla Omar','layla@mail.com','pass','0501000004','Dubai','L-1004'),
('Omar Khaled','omar@mail.com','pass','0100000005','Giza','L-1005'),
('Mona Samir','mona@mail.com','pass','0100000006','Cairo','L-1006');

INSERT INTO car VALUES
('CAI-1001','Toyota','Corolla',2022,'White','Automatic','Petrol',5,40,'active',1),
('CAI-1002','Hyundai','Elantra',2021,'Black','Automatic','Petrol',5,38,'active',1),
('CAI-1003','Kia','Sportage',2023,'Grey','Automatic','Hybrid',5,60,'rented',1),
('ALX-2001','Nissan','Sunny',2020,'Silver','Manual','Petrol',5,25,'active',2),
('ALX-2002','Chevrolet','Optra',2019,'Blue','Manual','Petrol',5,22,'out_of_service',2),
('ALX-2003','Skoda','Octavia',2022,'Red','Automatic','Diesel',5,45,'active',2),
('DXB-3001','Tesla','Model 3',2024,'White','Automatic','Electric',5,120,'active',3),
('DXB-3002','Nissan','Patrol',2023,'Black','Automatic','Petrol',7,150,'active',3),
('DXB-3003','Toyota','Yaris',2021,'Yellow','Manual','Petrol',4,30,'active',3),
('LHR-4001','Ford','Focus',2022,'Blue','Manual','Diesel',5,50,'active',4),
('LHR-4002','BMW','X1',2023,'Grey','Automatic','Hybrid',5,95,'active',4),
('LHR-4003','Mini','Cooper',2021,'Green','Manual','Petrol',4,48,'active',4);

INSERT INTO reservation(customer_id,plate_id,pickup_office,return_office,start_date,end_date,status,picked_up_on,returned_on) VALUES
(1,'CAI-1001',1,1,'2026-11-01','2026-11-05','returned','2026-11-01','2026-11-05'),
(2,'ALX-2001',2,2,'2026-11-10','2026-11-12','returned','2026-11-10','2026-11-12'),
(3,'LHR-4002',4,4,'2026-11-15','2026-11-20','returned','2026-11-15','2026-11-19'),
(4,'DXB-3001',3,3,'2026-12-01','2026-12-07','returned','2026-12-01','2026-12-07'),
(1,'CAI-1003',1,2,'2026-12-14','2026-12-20','picked_up','2026-12-14',NULL),
(5,'DXB-3002',3,3,'2026-12-10','2026-12-13','returned','2026-12-10','2026-12-13'),
(6,'ALX-2003',2,2,'2026-12-18','2026-12-22','reserved',NULL,NULL),
(2,'LHR-4001',4,4,'2026-12-25','2026-12-30','reserved',NULL,NULL),
(3,'CAI-1002',1,1,'2026-12-05','2026-12-08','cancelled',NULL,NULL),
(4,'DXB-3003',3,3,'2026-12-16','2026-12-19','picked_up','2026-12-16',NULL);

INSERT INTO payment(res_id,amount,method,pay_date) VALUES
(1,160,'Card','2026-11-05'),(2,50,'Cash','2026-11-12'),(3,380,'Card','2026-11-19'),
(4,720,'Online','2026-12-07'),(6,450,'Card','2026-12-13'),(5,180,'Card','2026-12-14'),
(10,60,'Cash','2026-12-16');
