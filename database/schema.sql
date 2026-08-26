-- SmartShop AI — Database Schema
-- Run: sqlite3 database/smartshop.db < database/schema.sql

CREATE TABLE IF NOT EXISTS products (
    product_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    platform            TEXT    NOT NULL,
    category            TEXT,
    subcategory         TEXT,
    name                TEXT    NOT NULL,
    brand               TEXT,
    price               REAL,
    mrp                 REAL,
    discount_pct        REAL,
    rating              REAL,
    num_reviews         INTEGER,
    bought_past_month   TEXT,
    image_url           TEXT,
    country_of_origin   TEXT,
    warranty            TEXT,
    gender              TEXT,
    color               TEXT,
    material            TEXT,
    weight_kg           REAL,
    -- Electronics
    operating_system    TEXT,
    processor_brand     TEXT,
    processor_type      TEXT,
    ram_gb              REAL,
    storage_gb          REAL,
    screen_size_inches  REAL,
    battery_life_hours  REAL,
    model_year          REAL,
    -- Mobile
    battery_mah         REAL,
    front_camera_mp     REAL,
    rear_camera_mp      REAL,
    network_type        TEXT,
    -- Audio
    headphone_type      TEXT,
    connectivity        TEXT,
    noise_cancellation  TEXT,
    -- Appliances
    capacity            TEXT,
    power_watts         REAL,
    energy_rating_stars REAL,
    installation_type   TEXT,
    -- Fashion
    size_available      TEXT,
    pattern             TEXT,
    fit_type            TEXT,
    occasion            TEXT,
    -- Beauty
    skin_type           TEXT,
    shade               TEXT,
    volume_ml           REAL,
    spf                 REAL,
    finish_type         TEXT,
    -- Computed
    emi_per_month           REAL,
    price_per_gb_ram        REAL,
    price_per_gb_storage    REAL,
    price_per_inch_screen   REAL,
    price_zscore            REAL,
    price_to_subcat_mean_ratio REAL,
    deal_category           TEXT,
    deal_label              INTEGER
);

CREATE TABLE IF NOT EXISTS reviews (
    review_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id      INTEGER NOT NULL,
    reviewer_name   TEXT,
    rating          INTEGER,
    review_text     TEXT,
    review_date     TEXT,
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- Indexes for fast search
CREATE INDEX IF NOT EXISTS idx_platform  ON products(platform);
CREATE INDEX IF NOT EXISTS idx_category  ON products(category);
CREATE INDEX IF NOT EXISTS idx_brand     ON products(brand);
CREATE INDEX IF NOT EXISTS idx_price     ON products(price);
CREATE INDEX IF NOT EXISTS idx_rating    ON products(rating);
