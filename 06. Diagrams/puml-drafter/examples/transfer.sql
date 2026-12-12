-- UC-TRF-01 · Lược đồ giả lập để đọc cấu trúc
CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL
);

CREATE TABLE accounts (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    available_balance DECIMAL(18,0) NOT NULL
);

CREATE TABLE transfer_requests (
    id INTEGER PRIMARY KEY,
    source_account_id INTEGER NOT NULL REFERENCES accounts(id),
    target_account_id INTEGER NOT NULL REFERENCES accounts(id),
    amount DECIMAL(18,0) NOT NULL,
    status VARCHAR(30) NOT NULL,
    CHECK (source_account_id <> target_account_id)
);
