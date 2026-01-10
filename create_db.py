import os
import cs50

DB_PATH = "carbonlens.db"

# Create database file if it does not exist (required by cs50.SQL)
if not os.path.exists(DB_PATH):
    open(DB_PATH, "w").close()

# Create database connection
db = cs50.SQL(f"sqlite:///{DB_PATH}")

# Create cities table
db.execute("""
    CREATE TABLE IF NOT EXISTS cities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        pm25 REAL NOT NULL,
        no2 REAL NOT NULL,
        aqi INTEGER NOT NULL,
        latitude REAL NOT NULL,
        longitude REAL NOT NULL
    )
""")

# Add latitude and longitude columns if they don't exist (for existing databases)
try:
    db.execute("ALTER TABLE cities ADD COLUMN latitude REAL")
    db.execute("ALTER TABLE cities ADD COLUMN longitude REAL")
except:
    pass  # Columns already exist

# Insert sample data for 8 Indian cities with coordinates
# Format: (name, pm25, no2, aqi, latitude, longitude)
cities_data = [
    ("Delhi", 180.5, 95.2, 350, 28.6139, 77.2090),
    ("Mumbai", 120.3, 78.5, 280, 19.0760, 72.8777),
    ("Bhubaneswar", 65.2, 42.1, 150, 20.2961, 85.8245),
    ("Kolkata", 145.8, 88.3, 320, 22.5726, 88.3639),
    ("Chennai", 98.7, 62.4, 220, 13.0827, 80.2707),
    ("Bengaluru", 85.4, 55.6, 195, 12.9716, 77.5946),
    ("Hyderabad", 92.1, 58.9, 210, 17.3850, 78.4867),
    ("Pune", 88.6, 56.2, 200, 18.5204, 73.8567)
]

# Delete existing data and reinsert with coordinates
db.execute("DELETE FROM cities")

for city in cities_data:
    db.execute("INSERT INTO cities (name, pm25, no2, aqi, latitude, longitude) VALUES (?, ?, ?, ?, ?, ?)", 
               city[0], city[1], city[2], city[3], city[4], city[5])

# Add a table for pollution reports
db.execute("""
CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    description TEXT NOT NULL,
    location TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

print("Database created and populated successfully!")


