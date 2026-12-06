-- Демо-данные (безопасно перезапускать после очистки)

TRUNCATE vaccinations, appointments, doctor_schedules, vaccines, doctors, pets, owners
    RESTART IDENTITY CASCADE;

INSERT INTO owners (full_name, phone, email, address) VALUES
('Иванов И.И.', '123-45-67', 'ivanov@mail.ru', 'ул. Ветеринарная, д. 1'),
('Петрова А.С.', '89001234567', 'petrova@mail.ru', 'ул. Ленина, д. 15, кв. 3'),
('Сидоров К.В.', '89007654321', 'sidorov@mail.ru', 'пр. Мира, д. 8');

INSERT INTO pets (owner_id, name, species, breed, gender, birth_date, color, coat_marks, stamp, chip_number) VALUES
(1, 'Дина', 'собака', 'метис', 'Самка', '2007-10-10', 'палевый с черным', 'пятно на ухе', NULL, 'CHIP001'),
(2, 'Барсик', 'кошка', 'британская', 'Самец', '2020-03-15', 'серый', 'без отметин', 'K-101', 'CHIP002'),
(3, 'Рекс', 'собака', 'немецкая овчарка', 'Самец', '2019-06-01', 'чёрно-рыжий', 'шрам на лапе', NULL, 'CHIP003');

INSERT INTO doctors (full_name, specialization, phone, room_number, visit_price) VALUES
('Смирнова Е.В.', 'Терапевт', '89001112233', '101', 1500.00),
('Кузнецов П.А.', 'Хирург', '89004445566', '102', 2500.00),
('Новикова М.И.', 'Вакцинолог', '89007778899', '103', 1200.00);

INSERT INTO vaccines (name, target_species, manufacturer, revaccination_days, stock_quantity, price) VALUES
('Нобивак DHPPi', 'собака', 'MSD Animal Health', 365, 50, 1200.00),
('Нобивак Rabies', 'собака', 'MSD Animal Health', 365, 40, 900.00),
('Purevax RCP', 'кошка', 'Boehringer', 365, 30, 1100.00),
('Рабизин', 'кошка', 'Boehringer', 365, 25, 850.00);

INSERT INTO doctor_schedules (doctor_id, work_date, start_time, end_time, slot_duration_min) VALUES
(1, CURRENT_DATE, '09:00', '17:00', 30),
(1, CURRENT_DATE + 1, '09:00', '17:00', 30),
(2, CURRENT_DATE, '10:00', '16:00', 30),
(3, CURRENT_DATE, '09:00', '15:00', 30),
(3, CURRENT_DATE + 1, '09:00', '15:00', 30);

INSERT INTO appointments (pet_id, doctor_id, appointment_date, reason, diagnosis, status) VALUES
(1, 1, CURRENT_DATE + TIME '10:00', 'Плановый осмотр', 'Здоров', 'Завершён'),
(1, 3, CURRENT_DATE + TIME '11:00', 'Вакцинация', NULL, 'Запланирован'),
(2, 1, CURRENT_DATE + TIME '12:00', 'Расстройство ЖКТ', 'Гастрит', 'Завершён');

INSERT INTO vaccinations (pet_id, appointment_id, vaccine_id, batch_number, vaccination_date) VALUES
(1, 2, 1, 'B2024-001', CURRENT_DATE - 30),
(1, NULL, 2, 'R2024-015', CURRENT_DATE - 30),
(2, NULL, 3, 'C2024-008', CURRENT_DATE - 60);
