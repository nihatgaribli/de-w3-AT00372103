-- Week 3 star schema (DuckDB).
-- Grain of fact_event: one row = one event (a loan / ticket / visit / enrolment
-- depending on the domain): one person, one item, one branch, one day.

CREATE SEQUENCE seq_branch_key START 1;
CREATE SEQUENCE seq_item_key START 1;
CREATE SEQUENCE seq_person_sk START 1;

CREATE TABLE dim_date (
    date_key    INTEGER  PRIMARY KEY,                 -- yyyymmdd
    full_date   DATE     NOT NULL UNIQUE,
    year        SMALLINT NOT NULL,
    quarter     TINYINT  NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month       TINYINT  NOT NULL CHECK (month BETWEEN 1 AND 12),
    day         TINYINT  NOT NULL CHECK (day BETWEEN 1 AND 31),
    iso_weekday TINYINT  NOT NULL CHECK (iso_weekday BETWEEN 1 AND 7),
    is_weekend  BOOLEAN  NOT NULL
);

CREATE TABLE dim_branch (
    branch_key  INTEGER PRIMARY KEY DEFAULT nextval('seq_branch_key'),  -- surrogate key
    branch_name VARCHAR NOT NULL UNIQUE                                 -- natural key
);

CREATE TABLE dim_item (
    item_key INTEGER      PRIMARY KEY DEFAULT nextval('seq_item_key'),  -- surrogate key
    item_id  INTEGER      NOT NULL UNIQUE,                              -- natural key
    title    VARCHAR      NOT NULL,
    category VARCHAR      NOT NULL CHECK (category IN ('A', 'B', 'C', 'D')),
    price    DECIMAL(8,2) NOT NULL CHECK (price > 0)
);

-- SCD type 2: one row per version of a person.
-- valid_to is exclusive, and the current version has valid_to = 9999-12-31.
CREATE TABLE dim_person (
    person_sk  INTEGER PRIMARY KEY DEFAULT nextval('seq_person_sk'),   -- surrogate key (per version)
    person_id  INTEGER NOT NULL,                                       -- natural key
    name       VARCHAR NOT NULL,
    branch     VARCHAR NOT NULL,
    plan       VARCHAR NOT NULL CHECK (plan IN ('standart', 'premium')),
    valid_from DATE    NOT NULL,
    valid_to   DATE    NOT NULL DEFAULT DATE '9999-12-31',
    is_current BOOLEAN NOT NULL DEFAULT TRUE,
    CHECK (valid_from < valid_to),
    UNIQUE (person_id, valid_from)
);

CREATE TABLE fact_event (
    event_id   INTEGER       PRIMARY KEY,
    date_key   INTEGER       NOT NULL REFERENCES dim_date (date_key),
    person_sk  INTEGER       NOT NULL REFERENCES dim_person (person_sk),
    item_key   INTEGER       NOT NULL REFERENCES dim_item (item_key),
    branch_key INTEGER       NOT NULL REFERENCES dim_branch (branch_key),  -- where the event happened
    quantity   SMALLINT      NOT NULL CHECK (quantity BETWEEN 1 AND 4),
    unit_price DECIMAL(8,2)  NOT NULL CHECK (unit_price > 0),
    revenue    DECIMAL(10,2) NOT NULL CHECK (revenue >= 0)
);
