-- ============================================================
-- Полный SQL-скрипт БД «Учёт животных в ветеринарной клинике»
-- Вариант 21 | PostgreSQL 18
-- ============================================================
-- Как выполнить в psql:
--   1) psql -U postgres -h localhost -f full_script.sql
--   либо вручную: создать БД, затем \c uchet и выполнить остальное
-- ============================================================

-- ---------- 1. СОЗДАНИЕ БАЗЫ ----------
-- (если уже подключены к uchet — этот блок можно пропустить)
SELECT 'CREATE DATABASE uchet'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'uchet')\gexec

\connect uchet

-- ---------- 2. ТАБЛИЦЫ ----------
CREATE TABLE IF NOT EXISTS owners (
    owner_id   SERIAL PRIMARY KEY,
    full_name  VARCHAR(150) NOT NULL,
    phone      VARCHAR(20)  NOT NULL UNIQUE,
    email      VARCHAR(100),
    address    VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS pets (
    pet_id       SERIAL PRIMARY KEY,
    owner_id     INTEGER NOT NULL REFERENCES owners(owner_id) ON DELETE CASCADE,
    name         VARCHAR(50)  NOT NULL,
    species      VARCHAR(50)  NOT NULL,
    breed        VARCHAR(100),
    gender       VARCHAR(10)  NOT NULL,
    birth_date   DATE,
    color        VARCHAR(100),
    coat_marks   VARCHAR(255),
    stamp        VARCHAR(50),
    chip_number  VARCHAR(30) UNIQUE
);

CREATE TABLE IF NOT EXISTS doctors (
    doctor_id       SERIAL PRIMARY KEY,
    full_name       VARCHAR(150) NOT NULL,
    specialization  VARCHAR(100) NOT NULL,
    phone           VARCHAR(20),
    room_number     VARCHAR(10),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    visit_price     NUMERIC(10,2) NOT NULL DEFAULT 1500.00
);

CREATE TABLE IF NOT EXISTS doctor_schedules (
    schedule_id         SERIAL PRIMARY KEY,
    doctor_id           INTEGER NOT NULL REFERENCES doctors(doctor_id) ON DELETE CASCADE,
    work_date           DATE NOT NULL,
    start_time          TIME NOT NULL,
    end_time            TIME NOT NULL,
    slot_duration_min   INTEGER NOT NULL DEFAULT 30,
    CONSTRAINT chk_time_range CHECK (end_time > start_time),
    CONSTRAINT uq_doctor_date UNIQUE (doctor_id, work_date)
);

CREATE TABLE IF NOT EXISTS appointments (
    appointment_id    SERIAL PRIMARY KEY,
    pet_id            INTEGER NOT NULL REFERENCES pets(pet_id) ON DELETE RESTRICT,
    doctor_id         INTEGER NOT NULL REFERENCES doctors(doctor_id) ON DELETE RESTRICT,
    appointment_date  TIMESTAMP NOT NULL,
    reason            VARCHAR(255) NOT NULL,
    diagnosis         TEXT,
    status            VARCHAR(20) NOT NULL DEFAULT 'Запланирован',
    price             NUMERIC(10,2) NOT NULL DEFAULT 0,
    paid              BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS vaccines (
    vaccine_id          SERIAL PRIMARY KEY,
    name                VARCHAR(100) NOT NULL UNIQUE,
    target_species      VARCHAR(50)  NOT NULL,
    manufacturer        VARCHAR(100),
    revaccination_days  INTEGER NOT NULL DEFAULT 365,
    stock_quantity      INTEGER NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0),
    price               NUMERIC(10,2) NOT NULL DEFAULT 800.00
);

CREATE TABLE IF NOT EXISTS vaccinations (
    vaccination_id    SERIAL PRIMARY KEY,
    pet_id            INTEGER NOT NULL REFERENCES pets(pet_id) ON DELETE CASCADE,
    appointment_id    INTEGER REFERENCES appointments(appointment_id) ON DELETE SET NULL,
    vaccine_id        INTEGER NOT NULL REFERENCES vaccines(vaccine_id) ON DELETE RESTRICT,
    batch_number      VARCHAR(50),
    vaccination_date  DATE NOT NULL DEFAULT CURRENT_DATE,
    next_due_date     DATE,
    price             NUMERIC(10,2) NOT NULL DEFAULT 0,
    paid              BOOLEAN NOT NULL DEFAULT FALSE
);

-- ---------- 3. ТРИГГЕРЫ / РАСЧЁТЫ ----------
CREATE OR REPLACE FUNCTION fn_process_vaccination() RETURNS TRIGGER AS $$
DECLARE
    v_days  INT;
    v_stock INT;
    v_price NUMERIC(10,2);
BEGIN
    SELECT revaccination_days, stock_quantity, price
      INTO v_days, v_stock, v_price
      FROM vaccines
     WHERE vaccine_id = NEW.vaccine_id;

    IF NEW.next_due_date IS NULL THEN
        NEW.next_due_date := NEW.vaccination_date + v_days;
    END IF;

    IF NEW.price IS NULL OR NEW.price = 0 THEN
        NEW.price := COALESCE(v_price, 0);
    END IF;

    IF TG_OP = 'INSERT' THEN
        IF v_stock <= 0 THEN
            RAISE EXCEPTION 'Вакцина (ID %) закончилась на складе!', NEW.vaccine_id;
        END IF;
        UPDATE vaccines SET stock_quantity = stock_quantity - 1
         WHERE vaccine_id = NEW.vaccine_id;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_process_vaccination ON vaccinations;
CREATE TRIGGER trg_process_vaccination
    BEFORE INSERT ON vaccinations
    FOR EACH ROW EXECUTE FUNCTION fn_process_vaccination();

CREATE OR REPLACE FUNCTION fn_set_appointment_price() RETURNS TRIGGER AS $$
DECLARE
    v_price NUMERIC(10,2);
BEGIN
    IF NEW.price IS NULL OR NEW.price = 0 THEN
        SELECT visit_price INTO v_price FROM doctors WHERE doctor_id = NEW.doctor_id;
        NEW.price := COALESCE(v_price, 0);
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_set_appointment_price ON appointments;
CREATE TRIGGER trg_set_appointment_price
    BEFORE INSERT ON appointments
    FOR EACH ROW EXECUTE FUNCTION fn_set_appointment_price();

-- ---------- 4. ПРЕДСТАВЛЕНИЕ РАСЧЁТОВ ----------
CREATE OR REPLACE VIEW v_pet_billing AS
SELECT
    p.pet_id,
    p.name AS pet_name,
    o.full_name AS owner_name,
    COALESCE(a.appt_sum, 0) AS appointments_total,
    COALESCE(v.vacc_sum, 0) AS vaccinations_total,
    COALESCE(a.appt_sum, 0) + COALESCE(v.vacc_sum, 0) AS grand_total,
    COALESCE(a.appt_unpaid, 0) AS appointments_unpaid,
    COALESCE(v.vacc_unpaid, 0) AS vaccinations_unpaid,
    COALESCE(a.appt_unpaid, 0) + COALESCE(v.vacc_unpaid, 0) AS unpaid_total
FROM pets p
JOIN owners o ON o.owner_id = p.owner_id
LEFT JOIN (
    SELECT pet_id,
           SUM(price) AS appt_sum,
           SUM(CASE WHEN NOT paid THEN price ELSE 0 END) AS appt_unpaid
    FROM appointments
    WHERE status <> 'Отменён'
    GROUP BY pet_id
) a ON a.pet_id = p.pet_id
LEFT JOIN (
    SELECT pet_id,
           SUM(price) AS vacc_sum,
           SUM(CASE WHEN NOT paid THEN price ELSE 0 END) AS vacc_unpaid
    FROM vaccinations
    GROUP BY pet_id
) v ON v.pet_id = p.pet_id;

-- ---------- 5. ДЕМО-ДАННЫЕ ----------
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
