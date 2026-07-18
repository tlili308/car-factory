-- ============================================================
--  CAR FACTORY - Schéma Base de Données PostgreSQL
--  Généré automatiquement - Version 1.0
-- ============================================================

-- Extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";  -- Recherche full-text

-- ── USERS ──────────────────────────────────────────────────
CREATE TABLE users (
    id              BIGSERIAL PRIMARY KEY,
    username        VARCHAR(150) UNIQUE NOT NULL,
    email           VARCHAR(254) UNIQUE NOT NULL,
    password        VARCHAR(128) NOT NULL,
    first_name      VARCHAR(150) DEFAULT '',
    last_name       VARCHAR(150) DEFAULT '',
    role            VARCHAR(20) NOT NULL DEFAULT 'client'
                        CHECK (role IN ('admin','employee','client')),
    phone           VARCHAR(17) DEFAULT '',
    avatar          VARCHAR(255),
    birth_date      DATE,
    address         TEXT DEFAULT '',
    city            VARCHAR(100) DEFAULT '',
    postal_code     VARCHAR(10) DEFAULT '',
    country         VARCHAR(100) DEFAULT 'France',
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    is_staff        BOOLEAN NOT NULL DEFAULT FALSE,
    is_email_verified BOOLEAN NOT NULL DEFAULT FALSE,
    newsletter      BOOLEAN NOT NULL DEFAULT FALSE,
    last_login      TIMESTAMP WITH TIME ZONE,
    date_joined     TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    created_at      TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_active ON users(is_active);

-- ── CAR BRANDS ─────────────────────────────────────────────
CREATE TABLE car_brands (
    id          BIGSERIAL PRIMARY KEY,
    name        VARCHAR(100) UNIQUE NOT NULL,
    logo        VARCHAR(255),
    country     VARCHAR(100) DEFAULT '',
    created_at  TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ── CAR MODELS ─────────────────────────────────────────────
CREATE TABLE car_models (
    id          BIGSERIAL PRIMARY KEY,
    brand_id    BIGINT NOT NULL REFERENCES car_brands(id) ON DELETE CASCADE,
    name        VARCHAR(100) NOT NULL,
    year_start  INTEGER NOT NULL,
    year_end    INTEGER,
    UNIQUE(brand_id, name)
);

CREATE INDEX idx_car_models_brand ON car_models(brand_id);

-- ── CARS ───────────────────────────────────────────────────
CREATE TABLE cars (
    id                      BIGSERIAL PRIMARY KEY,
    brand_id                BIGINT NOT NULL REFERENCES car_brands(id) ON DELETE CASCADE,
    model_id                BIGINT NOT NULL REFERENCES car_models(id) ON DELETE CASCADE,
    slug                    VARCHAR(255) UNIQUE NOT NULL,
    year                    INTEGER NOT NULL,
    color                   VARCHAR(50) NOT NULL,
    mileage                 INTEGER NOT NULL DEFAULT 0 CHECK (mileage >= 0),
    price                   NUMERIC(12,2) NOT NULL CHECK (price >= 0),
    rental_price_per_day    NUMERIC(8,2),
    fuel_type               VARCHAR(20) NOT NULL
                                CHECK (fuel_type IN ('gasoline','diesel','electric','hybrid','lpg','hydrogen')),
    transmission            VARCHAR(20) NOT NULL
                                CHECK (transmission IN ('manual','automatic','semi_auto')),
    body_type               VARCHAR(20) NOT NULL
                                CHECK (body_type IN ('sedan','suv','coupe','convertible','hatchback','wagon','van','pickup')),
    engine_size             VARCHAR(20) DEFAULT '',
    power_hp                INTEGER CHECK (power_hp > 0),
    doors                   INTEGER NOT NULL DEFAULT 4,
    seats                   INTEGER NOT NULL DEFAULT 5,
    status                  VARCHAR(20) NOT NULL DEFAULT 'available'
                                CHECK (status IN ('available','sold','reserved','rental','maintenance')),
    is_featured             BOOLEAN NOT NULL DEFAULT FALSE,
    is_for_rent             BOOLEAN NOT NULL DEFAULT FALSE,
    is_for_sale             BOOLEAN NOT NULL DEFAULT TRUE,
    description             TEXT DEFAULT '',
    vin                     VARCHAR(17) UNIQUE,
    registration            VARCHAR(20) DEFAULT '',
    views_count             INTEGER NOT NULL DEFAULT 0,
    created_at              TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at              TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_cars_status ON cars(status);
CREATE INDEX idx_cars_brand_model ON cars(brand_id, model_id);
CREATE INDEX idx_cars_price ON cars(price);
CREATE INDEX idx_cars_year ON cars(year);
CREATE INDEX idx_cars_featured ON cars(is_featured);
CREATE INDEX idx_cars_search ON cars USING gin(to_tsvector('french', description));

-- ── CAR IMAGES ─────────────────────────────────────────────
CREATE TABLE car_images (
    id          BIGSERIAL PRIMARY KEY,
    car_id      BIGINT NOT NULL REFERENCES cars(id) ON DELETE CASCADE,
    image       VARCHAR(255) NOT NULL,
    caption     VARCHAR(200) DEFAULT '',
    is_main     BOOLEAN NOT NULL DEFAULT FALSE,
    "order"     INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX idx_car_images_car ON car_images(car_id);

-- ── CAR FEATURES ───────────────────────────────────────────
CREATE TABLE car_features (
    id          BIGSERIAL PRIMARY KEY,
    car_id      BIGINT NOT NULL REFERENCES cars(id) ON DELETE CASCADE,
    name        VARCHAR(100) NOT NULL,
    category    VARCHAR(50) DEFAULT ''
);

-- ── FAVORITES ──────────────────────────────────────────────
CREATE TABLE favorites (
    id          BIGSERIAL PRIMARY KEY,
    user_id     BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    car_id      BIGINT NOT NULL REFERENCES cars(id) ON DELETE CASCADE,
    created_at  TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_id, car_id)
);

-- ── DEPARTMENTS ────────────────────────────────────────────
CREATE TABLE departments (
    id          BIGSERIAL PRIMARY KEY,
    name        VARCHAR(100) UNIQUE NOT NULL,
    description TEXT DEFAULT ''
);

-- ── EMPLOYEES ──────────────────────────────────────────────
CREATE TABLE employees (
    id              BIGSERIAL PRIMARY KEY,
    user_id         BIGINT UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    department_id   BIGINT REFERENCES departments(id) ON DELETE SET NULL,
    specialty       VARCHAR(20) NOT NULL DEFAULT 'mechanic'
                        CHECK (specialty IN ('mechanic','electrician','salesperson','advisor','manager','admin','technician')),
    employee_id     VARCHAR(20) UNIQUE NOT NULL,
    hire_date       DATE NOT NULL,
    salary          NUMERIC(10,2),
    commission_rate NUMERIC(5,2) NOT NULL DEFAULT 0,
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    work_schedule   JSONB DEFAULT '{}',
    notes           TEXT DEFAULT '',
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_employees_specialty ON employees(specialty);
CREATE INDEX idx_employees_active ON employees(is_active);
CREATE INDEX idx_employees_dept ON employees(department_id);

-- ── REPAIR CATEGORIES ──────────────────────────────────────
CREATE TABLE repair_categories (
    id              BIGSERIAL PRIMARY KEY,
    name            VARCHAR(100) UNIQUE NOT NULL,
    description     TEXT DEFAULT '',
    base_price      NUMERIC(10,2) NOT NULL DEFAULT 0,
    estimated_hours NUMERIC(5,1) NOT NULL DEFAULT 1
);

-- ── REPAIRS ────────────────────────────────────────────────
CREATE TABLE repairs (
    id                      BIGSERIAL PRIMARY KEY,
    client_id               BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    assigned_employee_id    BIGINT REFERENCES employees(id) ON DELETE SET NULL,
    car_id                  BIGINT REFERENCES cars(id) ON DELETE SET NULL,
    category_id             BIGINT REFERENCES repair_categories(id) ON DELETE SET NULL,
    client_car_brand        VARCHAR(100) DEFAULT '',
    client_car_model        VARCHAR(100) DEFAULT '',
    client_car_year         INTEGER,
    client_car_registration VARCHAR(20) DEFAULT '',
    client_car_mileage      INTEGER,
    description             TEXT NOT NULL,
    diagnosis               TEXT DEFAULT '',
    work_done               TEXT DEFAULT '',
    estimated_price         NUMERIC(10,2),
    final_price             NUMERIC(10,2),
    labor_hours             NUMERIC(5,1),
    labor_rate              NUMERIC(8,2) NOT NULL DEFAULT 75.00,
    status                  VARCHAR(20) NOT NULL DEFAULT 'pending'
                                CHECK (status IN ('pending','diagnosed','in_progress','waiting_parts','completed','delivered','cancelled')),
    priority                VARCHAR(20) NOT NULL DEFAULT 'normal'
                                CHECK (priority IN ('low','normal','high','urgent')),
    start_date              DATE,
    end_date                DATE,
    warranty_months         INTEGER NOT NULL DEFAULT 3,
    notes                   TEXT DEFAULT '',
    created_at              TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at              TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_repairs_status ON repairs(status);
CREATE INDEX idx_repairs_priority ON repairs(priority);
CREATE INDEX idx_repairs_client ON repairs(client_id);
CREATE INDEX idx_repairs_employee ON repairs(assigned_employee_id);

-- ── REPAIR STATUS HISTORY ──────────────────────────────────
CREATE TABLE repair_status_history (
    id              BIGSERIAL PRIMARY KEY,
    repair_id       BIGINT NOT NULL REFERENCES repairs(id) ON DELETE CASCADE,
    old_status      VARCHAR(20) NOT NULL,
    new_status      VARCHAR(20) NOT NULL,
    changed_by_id   BIGINT REFERENCES users(id) ON DELETE SET NULL,
    notes           TEXT DEFAULT '',
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ── RENTALS ────────────────────────────────────────────────
CREATE TABLE rentals (
    id                  BIGSERIAL PRIMARY KEY,
    client_id           BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    car_id              BIGINT NOT NULL REFERENCES cars(id) ON DELETE CASCADE,
    start_date          DATE NOT NULL,
    end_date            DATE NOT NULL,
    pickup_location     VARCHAR(255) DEFAULT '',
    return_location     VARCHAR(255) DEFAULT '',
    daily_rate          NUMERIC(8,2) NOT NULL,
    total_price         NUMERIC(10,2) NOT NULL,
    deposit             NUMERIC(10,2) NOT NULL DEFAULT 0,
    status              VARCHAR(20) NOT NULL DEFAULT 'pending'
                            CHECK (status IN ('pending','confirmed','active','completed','cancelled')),
    notes               TEXT DEFAULT '',
    mileage_start       INTEGER,
    mileage_end         INTEGER,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    CONSTRAINT valid_dates CHECK (end_date > start_date)
);

CREATE INDEX idx_rentals_status ON rentals(status);
CREATE INDEX idx_rentals_dates ON rentals(start_date, end_date);
CREATE INDEX idx_rentals_client ON rentals(client_id);
CREATE INDEX idx_rentals_car ON rentals(car_id);

-- ── APPOINTMENTS ───────────────────────────────────────────
CREATE TABLE appointments (
    id                  BIGSERIAL PRIMARY KEY,
    client_id           BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    employee_id         BIGINT REFERENCES employees(id) ON DELETE SET NULL,
    car_id              BIGINT REFERENCES cars(id) ON DELETE SET NULL,
    appointment_type    VARCHAR(20) NOT NULL DEFAULT 'maintenance'
                            CHECK (appointment_type IN ('maintenance','repair','inspection','test_drive','purchase','other')),
    date                DATE NOT NULL,
    start_time          TIME NOT NULL,
    end_time            TIME,
    status              VARCHAR(20) NOT NULL DEFAULT 'pending'
                            CHECK (status IN ('pending','confirmed','completed','cancelled','no_show')),
    description         TEXT DEFAULT '',
    notes               TEXT DEFAULT '',
    reminder_sent       BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_appointments_date_status ON appointments(date, status);
CREATE INDEX idx_appointments_client ON appointments(client_id);
CREATE INDEX idx_appointments_employee ON appointments(employee_id);

-- ── ACCESSORY CATEGORIES ───────────────────────────────────
CREATE TABLE accessory_categories (
    id          BIGSERIAL PRIMARY KEY,
    name        VARCHAR(100) UNIQUE NOT NULL,
    slug        VARCHAR(100) UNIQUE NOT NULL,
    description TEXT DEFAULT '',
    image       VARCHAR(255),
    parent_id   BIGINT REFERENCES accessory_categories(id) ON DELETE SET NULL
);

-- ── ACCESSORIES ────────────────────────────────────────────
CREATE TABLE accessories (
    id          BIGSERIAL PRIMARY KEY,
    category_id BIGINT NOT NULL REFERENCES accessory_categories(id) ON DELETE CASCADE,
    name        VARCHAR(200) NOT NULL,
    slug        VARCHAR(255) UNIQUE NOT NULL,
    description TEXT DEFAULT '',
    brand       VARCHAR(100) DEFAULT '',
    reference   VARCHAR(100) UNIQUE,
    price       NUMERIC(10,2) NOT NULL CHECK (price >= 0),
    stock       INTEGER NOT NULL DEFAULT 0,
    min_stock   INTEGER NOT NULL DEFAULT 5,
    image       VARCHAR(255),
    is_active   BOOLEAN NOT NULL DEFAULT TRUE,
    weight_kg   NUMERIC(6,2),
    created_at  TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at  TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_accessories_category ON accessories(category_id);
CREATE INDEX idx_accessories_active ON accessories(is_active);
CREATE INDEX idx_accessories_stock ON accessories(stock);

-- ── PART CATEGORIES ────────────────────────────────────────
CREATE TABLE part_categories (
    id          BIGSERIAL PRIMARY KEY,
    name        VARCHAR(100) UNIQUE NOT NULL,
    slug        VARCHAR(100) UNIQUE NOT NULL,
    description TEXT DEFAULT ''
);

-- ── SPARE PARTS ────────────────────────────────────────────
CREATE TABLE spare_parts (
    id              BIGSERIAL PRIMARY KEY,
    category_id     BIGINT NOT NULL REFERENCES part_categories(id) ON DELETE CASCADE,
    name            VARCHAR(200) NOT NULL,
    slug            VARCHAR(255) UNIQUE NOT NULL,
    reference       VARCHAR(100) UNIQUE NOT NULL,
    oem_reference   VARCHAR(100) DEFAULT '',
    description     TEXT DEFAULT '',
    brand           VARCHAR(100) DEFAULT '',
    price           NUMERIC(10,2) NOT NULL,
    stock           INTEGER NOT NULL DEFAULT 0,
    min_stock       INTEGER NOT NULL DEFAULT 3,
    image           VARCHAR(255),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    weight_kg       NUMERIC(6,2),
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ── PART COMPATIBILITIES ───────────────────────────────────
CREATE TABLE part_compatibilities (
    id          BIGSERIAL PRIMARY KEY,
    part_id     BIGINT NOT NULL REFERENCES spare_parts(id) ON DELETE CASCADE,
    brand_id    BIGINT NOT NULL REFERENCES car_brands(id) ON DELETE CASCADE,
    model_id    BIGINT REFERENCES car_models(id) ON DELETE CASCADE,
    year_from   INTEGER,
    year_to     INTEGER
);

-- ── ORDERS ─────────────────────────────────────────────────
CREATE TABLE orders (
    id                  BIGSERIAL PRIMARY KEY,
    order_number        VARCHAR(20) UNIQUE NOT NULL,
    client_id           BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    order_type          VARCHAR(20) NOT NULL DEFAULT 'mixed'
                            CHECK (order_type IN ('car_purchase','accessory','parts','mixed')),
    status              VARCHAR(20) NOT NULL DEFAULT 'pending'
                            CHECK (status IN ('pending','confirmed','processing','shipped','delivered','cancelled','refunded')),
    subtotal            NUMERIC(12,2) NOT NULL DEFAULT 0,
    tax_rate            NUMERIC(5,2) NOT NULL DEFAULT 20.0,
    tax_amount          NUMERIC(10,2) NOT NULL DEFAULT 0,
    shipping_cost       NUMERIC(8,2) NOT NULL DEFAULT 0,
    discount_amount     NUMERIC(10,2) NOT NULL DEFAULT 0,
    total               NUMERIC(12,2) NOT NULL DEFAULT 0,
    shipping_address    TEXT DEFAULT '',
    shipping_city       VARCHAR(100) DEFAULT '',
    shipping_postal_code VARCHAR(10) DEFAULT '',
    shipping_country    VARCHAR(100) DEFAULT 'France',
    tracking_number     VARCHAR(100) DEFAULT '',
    notes               TEXT DEFAULT '',
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_orders_client ON orders(client_id);
CREATE INDEX idx_orders_number ON orders(order_number);

-- ── ORDER ITEMS ────────────────────────────────────────────
CREATE TABLE order_items (
    id          BIGSERIAL PRIMARY KEY,
    order_id    BIGINT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    item_type   VARCHAR(20) NOT NULL CHECK (item_type IN ('car','accessory','part')),
    car_id      BIGINT REFERENCES cars(id) ON DELETE SET NULL,
    accessory_id BIGINT REFERENCES accessories(id) ON DELETE SET NULL,
    part_id     BIGINT REFERENCES spare_parts(id) ON DELETE SET NULL,
    name        VARCHAR(200) NOT NULL,
    quantity    INTEGER NOT NULL DEFAULT 1 CHECK (quantity > 0),
    unit_price  NUMERIC(12,2) NOT NULL,
    line_total  NUMERIC(12,2) NOT NULL
);

-- ── CARTS ──────────────────────────────────────────────────
CREATE TABLE carts (
    id          BIGSERIAL PRIMARY KEY,
    user_id     BIGINT UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at  TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at  TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE cart_items (
    id              BIGSERIAL PRIMARY KEY,
    cart_id         BIGINT NOT NULL REFERENCES carts(id) ON DELETE CASCADE,
    item_type       VARCHAR(20) NOT NULL CHECK (item_type IN ('car','accessory','part')),
    car_id          BIGINT REFERENCES cars(id) ON DELETE CASCADE,
    accessory_id    BIGINT REFERENCES accessories(id) ON DELETE CASCADE,
    part_id         BIGINT REFERENCES spare_parts(id) ON DELETE CASCADE,
    quantity        INTEGER NOT NULL DEFAULT 1 CHECK (quantity > 0),
    added_at        TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ── PAYMENTS ───────────────────────────────────────────────
CREATE TABLE payments (
    id                  BIGSERIAL PRIMARY KEY,
    transaction_id      UUID UNIQUE NOT NULL DEFAULT uuid_generate_v4(),
    order_id            BIGINT REFERENCES orders(id) ON DELETE CASCADE,
    rental_id           BIGINT REFERENCES rentals(id) ON DELETE CASCADE,
    client_id           BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    amount              NUMERIC(12,2) NOT NULL,
    currency            CHAR(3) NOT NULL DEFAULT 'EUR',
    method              VARCHAR(20) NOT NULL
                            CHECK (method IN ('card','bank_transfer','cash','check','paypal','stripe')),
    status              VARCHAR(20) NOT NULL DEFAULT 'pending'
                            CHECK (status IN ('pending','processing','completed','failed','refunded','cancelled')),
    gateway_reference   VARCHAR(200) DEFAULT '',
    gateway_response    JSONB DEFAULT '{}',
    notes               TEXT DEFAULT '',
    paid_at             TIMESTAMP WITH TIME ZONE,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_payments_status ON payments(status);
CREATE INDEX idx_payments_client ON payments(client_id);
CREATE INDEX idx_payments_transaction ON payments(transaction_id);

-- ── INVOICES ───────────────────────────────────────────────
CREATE TABLE invoices (
    id              BIGSERIAL PRIMARY KEY,
    payment_id      BIGINT UNIQUE NOT NULL REFERENCES payments(id) ON DELETE CASCADE,
    invoice_number  VARCHAR(20) UNIQUE NOT NULL,
    pdf_file        VARCHAR(255),
    issued_at       TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ── NOTIFICATIONS ──────────────────────────────────────────
CREATE TABLE notifications (
    id                  BIGSERIAL PRIMARY KEY,
    user_id             BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    notification_type   VARCHAR(20) NOT NULL DEFAULT 'system'
                            CHECK (notification_type IN ('order','payment','repair','appointment','rental','system','promotion')),
    title               VARCHAR(200) NOT NULL,
    message             TEXT NOT NULL,
    link                VARCHAR(255) DEFAULT '',
    is_read             BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_notifications_user_read ON notifications(user_id, is_read);

-- ── REVIEWS ────────────────────────────────────────────────
CREATE TABLE reviews (
    id              BIGSERIAL PRIMARY KEY,
    client_id       BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    car_id          BIGINT REFERENCES cars(id) ON DELETE CASCADE,
    repair_id       BIGINT REFERENCES repairs(id) ON DELETE CASCADE,
    review_type     VARCHAR(20) NOT NULL DEFAULT 'car'
                        CHECK (review_type IN ('car','service','repair')),
    rating          INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    title           VARCHAR(200) DEFAULT '',
    comment         TEXT NOT NULL,
    is_approved     BOOLEAN NOT NULL DEFAULT FALSE,
    is_featured     BOOLEAN NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_reviews_car_approved ON reviews(car_id, is_approved);
CREATE INDEX idx_reviews_client ON reviews(client_id);

-- ── TRIGGERS: auto updated_at ──────────────────────────────
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN NEW.updated_at = NOW(); RETURN NEW; END;
$$ LANGUAGE plpgsql;

DO $$
DECLARE t TEXT;
BEGIN
  FOREACH t IN ARRAY ARRAY['users','cars','repairs','rentals','appointments','accessories','spare_parts','orders','payments','reviews']
  LOOP
    EXECUTE format('CREATE TRIGGER trg_%s_updated_at BEFORE UPDATE ON %s FOR EACH ROW EXECUTE FUNCTION update_updated_at_column()', t, t);
  END LOOP;
END $$;
