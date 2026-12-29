CREATE TABLE checks (
    id        SERIAL PRIMARY KEY,
    url  TEXT NOT NULL,
    status_code    INTEGER,
    checked_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    error              TEXT NULL
);
