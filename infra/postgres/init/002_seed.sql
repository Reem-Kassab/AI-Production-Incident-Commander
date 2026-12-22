INSERT INTO customers VALUES
('CUS-001','Amina Hassan','premium'),('CUS-002','Omar Ali','standard'),
('CUS-003','Laila Samir','standard'),('CUS-004','Youssef Adel','premium')
ON CONFLICT DO NOTHING;
INSERT INTO products VALUES
('LAPTOP-001','Business Laptop',1200.00,50),
('PHONE-001','Smartphone',899.00,100),('MONITOR-001','27-inch Monitor',320.00,35)
ON CONFLICT DO NOTHING;
