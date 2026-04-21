DROP TABLE IF EXISTS plant_diseases;
CREATE TABLE plant_diseases (
    id SERIAL PRIMARY KEY,
    disease_name VARCHAR(100) NOT NULL UNIQUE,
    fertilizer TEXT NOT NULL,
    precautions TEXT,
    fertilizer_quantity VARCHAR(100),
    application_method TEXT,
    recommended_stage VARCHAR(100),
    organic_solution VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO plant_diseases 
(disease_name, fertilizer, precautions, fertilizer_quantity, application_method, recommended_stage, organic_solution)
VALUES
(
    'Pepper__bell__Bacterial_spot',
    'Mancozeb',
    'Remove infected leaves and avoid overhead watering',
    '2 grams per litre of water',
    'Foliar spray on leaves',
    'Early infection stage',
    'Neem oil spray (5 ml per litre)'
);
SELECT disease_name from plant_diseases;