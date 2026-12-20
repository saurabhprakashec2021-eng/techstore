CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    price NUMERIC(10, 2) NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO products (name, description, price, quantity)
VALUES
    ('Wireless Mouse', 'Ergonomic wireless mouse', 799.00, 25),
    ('Mechanical Keyboard', 'RGB mechanical keyboard', 2499.00, 12),
    ('USB-C Hub', 'Seven-port USB-C hub', 1899.00, 18),
    ('Laptop Stand', 'Adjustable aluminium stand', 1299.00, 9),
    ('Webcam', '1080p USB webcam', 2199.00, 15);
