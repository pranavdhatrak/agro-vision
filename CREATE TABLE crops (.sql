CREATE TABLE crops (
    id SERIAL PRIMARY KEY,
    crop_name VARCHAR(100) NOT NULL,
    min_temp FLOAT,
    max_temp FLOAT,
    rainfall FLOAT,
    season VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
