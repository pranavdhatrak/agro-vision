import psycopg2

def get_connection():
    try:
        connection = psycopg2.connect(
            host="localhost",
            database="farmer_project",
            user="postgres",
            password="radhe@0711"
        )
        print("Database connected successfully!")
        return connection
    except Exception as e:
        print("Error connecting to database:", e)
        return None