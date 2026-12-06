-- Расширение существующей БД uchet (если уже восстановлен uchet.sql)
-- Добавляет поля паспорта и расчёт стоимости приёма/вакцинации.

ALTER TABLE pets
    ADD COLUMN IF NOT EXISTS color VARCHAR(100),
    ADD COLUMN IF NOT EXISTS coat_marks VARCHAR(255),
    ADD COLUMN IF NOT EXISTS stamp VARCHAR(50);

ALTER TABLE doctors
    ADD COLUMN IF NOT EXISTS visit_price NUMERIC(10,2) NOT NULL DEFAULT 1500.00;

ALTER TABLE vaccines
    ADD COLUMN IF NOT EXISTS price NUMERIC(10,2) NOT NULL DEFAULT 800.00;

ALTER TABLE appointments
    ADD COLUMN IF NOT EXISTS price NUMERIC(10,2) NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS paid BOOLEAN NOT NULL DEFAULT FALSE;

ALTER TABLE vaccinations
    ADD COLUMN IF NOT EXISTS price NUMERIC(10,2) NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS paid BOOLEAN NOT NULL DEFAULT FALSE;

UPDATE pets SET color = 'палевый с черным', coat_marks = 'пятно на ухе'
 WHERE name = 'Дина' AND color IS NULL;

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
