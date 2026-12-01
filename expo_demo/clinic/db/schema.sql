-- 杏安診所 schema (SQLite for development / demo; MySQL 8 in production)

CREATE TABLE IF NOT EXISTS patients (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    chart_no     TEXT NOT NULL UNIQUE,
    name         TEXT NOT NULL,
    national_id  TEXT NOT NULL UNIQUE,
    birthday     TEXT NOT NULL,
    phone        TEXT NOT NULL,
    email        TEXT,
    address      TEXT,
    allergies    TEXT,
    created_at   TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_patients_phone ON patients(phone);

CREATE TABLE IF NOT EXISTS staff (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    username       TEXT NOT NULL UNIQUE,
    password_hash  TEXT NOT NULL,
    role           TEXT NOT NULL CHECK (role IN ('nurse', 'clerk', 'admin')),
    active         INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS appointments (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id  INTEGER NOT NULL REFERENCES patients(id),
    doctor      TEXT NOT NULL,
    visit_date  TEXT NOT NULL,
    session     TEXT NOT NULL CHECK (session IN ('morning', 'afternoon', 'evening')),
    queue_no    INTEGER NOT NULL,
    status      TEXT NOT NULL DEFAULT 'booked',
    slot_time   TEXT NOT NULL,
    reminded_at TEXT,
    UNIQUE (doctor, visit_date, session, queue_no)
);
CREATE INDEX IF NOT EXISTS idx_appt_date ON appointments(visit_date);

CREATE TABLE IF NOT EXISTS lab_reports (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id  INTEGER NOT NULL REFERENCES patients(id),
    title       TEXT NOT NULL,
    file_name   TEXT NOT NULL,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
