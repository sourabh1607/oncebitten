-- OnceBitten merchant transactions, designed for an AMP Postgres
-- database inside each merchant datapack (Meko: "Postgres in the context").
-- Structured velocity queries run here; memory and policy live in Meko.
-- Only hashed identifiers are stored, matching the sharing rules.

CREATE TABLE IF NOT EXISTS checkouts (
    id              BIGSERIAL PRIMARY KEY,
    merchant        TEXT NOT NULL,
    amount_rupees   INTEGER NOT NULL,
    device_hash     TEXT NOT NULL,
    payment_hash    TEXT NOT NULL,
    ip_country      TEXT NOT NULL,
    account_age_days INTEGER NOT NULL,
    action          TEXT NOT NULL CHECK (action IN ('allow','step_up','block')),
    risk            NUMERIC(4,3) NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS checkouts_device_time
    ON checkouts (device_hash, created_at DESC);
CREATE INDEX IF NOT EXISTS checkouts_payment_time
    ON checkouts (payment_hash, created_at DESC);

-- Velocity signal the policy agent blends with collective memory:
-- attempts by this device at this merchant in the last hour.
-- SELECT count(*) FROM checkouts
--  WHERE merchant = $1 AND device_hash = $2
--    AND created_at > now() - interval '1 hour';
