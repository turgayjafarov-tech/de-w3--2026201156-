CREATE TABLE IF NOT EXISTS dim_date (
    date_sk INTEGER PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year_num INTEGER NOT NULL,
    month_num INTEGER NOT NULL CHECK (month_num BETWEEN 1 AND 12),
    day_num INTEGER NOT NULL CHECK (day_num BETWEEN 1 AND 31),
    quarter_num INTEGER NOT NULL CHECK (quarter_num BETWEEN 1 AND 4),
    month_start DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_branch (
    branch_sk INTEGER PRIMARY KEY,
    branch_name VARCHAR NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS dim_item (
    item_sk INTEGER PRIMARY KEY,
    source_item_id INTEGER NOT NULL UNIQUE,
    title VARCHAR NOT NULL,
    category VARCHAR NOT NULL,
    price DECIMAL(10, 2) NOT NULL CHECK (price > 0)
);

CREATE TABLE IF NOT EXISTS dim_person (
    person_sk INTEGER PRIMARY KEY,
    person_id INTEGER NOT NULL,
    name VARCHAR NOT NULL,
    branch_sk INTEGER NOT NULL REFERENCES dim_branch(branch_sk),
    plan VARCHAR NOT NULL CHECK (plan IN ('standart', 'premium')),
    valid_from DATE NOT NULL,
    valid_to DATE NOT NULL,
    is_current BOOLEAN NOT NULL,
    UNIQUE (person_id, valid_from),
    CHECK (valid_to > valid_from)
);

CREATE TABLE IF NOT EXISTS stg_person_change (
    source_change_id INTEGER PRIMARY KEY,
    person_id INTEGER NOT NULL,
    new_branch_sk INTEGER NOT NULL REFERENCES dim_branch(branch_sk),
    new_plan VARCHAR NOT NULL CHECK (new_plan IN ('standart', 'premium')),
    changed_at DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_event (
    event_id INTEGER PRIMARY KEY,
    date_sk INTEGER NOT NULL REFERENCES dim_date(date_sk),
    person_sk INTEGER NOT NULL REFERENCES dim_person(person_sk),
    item_sk INTEGER NOT NULL REFERENCES dim_item(item_sk),
    event_branch_sk INTEGER NOT NULL REFERENCES dim_branch(branch_sk),
    quantity INTEGER NOT NULL CHECK (quantity BETWEEN 1 AND 4),
    unit_price DECIMAL(10, 2) NOT NULL CHECK (unit_price > 0)
);

CREATE INDEX IF NOT EXISTS idx_fact_event_item ON fact_event(item_sk);
