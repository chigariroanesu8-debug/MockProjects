CREATE TABLE IF NOT EXISTS customers (
    id BIGSERIAL PRIMARY KEY,
    full_name VARCHAR(200) NOT NULL,
    email VARCHAR(320) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS recipients (
    id BIGSERIAL PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(id) ON DELETE RESTRICT,
    full_name VARCHAR(200) NOT NULL,
    account_number VARCHAR(100) NOT NULL,
    bank_details VARCHAR(300) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS transfers (
    id BIGSERIAL PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(id) ON DELETE RESTRICT,
    recipient_id BIGINT NOT NULL REFERENCES recipients(id) ON DELETE RESTRICT,
    amount NUMERIC(12,2) NOT NULL CHECK (amount BETWEEN 10.00 AND 1000.00),
    fee NUMERIC(12,2) NOT NULL,
    total NUMERIC(12,2) NOT NULL,
    status VARCHAR(10) NOT NULL CHECK (status IN ('PENDING','PAID','FAILED','CANCELLED')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (total = amount + fee)
);

CREATE INDEX IF NOT EXISTS idx_recipients_customer_id ON recipients(customer_id);
CREATE INDEX IF NOT EXISTS idx_transfers_customer_id ON transfers(customer_id);
CREATE INDEX IF NOT EXISTS idx_transfers_status ON transfers(status);
CREATE INDEX IF NOT EXISTS idx_transfers_created_at ON transfers(created_at);
