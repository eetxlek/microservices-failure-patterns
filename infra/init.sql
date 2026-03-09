CREATE TABLE items (
    id VARCHAR PRIMARY KEY,
    name VARCHAR,
    stock INT DEFAULT 0
);

CREATE TABLE orders (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR,
    amount FLOAT,
    status VARCHAR,   -- 'CREATED', 'PAID', 'FAILED'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);