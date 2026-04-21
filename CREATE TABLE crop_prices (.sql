CREATE TABLE crop_prices (
    id SERIAL PRIMARY KEY,
    crop_name VARCHAR(100),
    market VARCHAR(100),
    price_per_quintal FLOAT,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);