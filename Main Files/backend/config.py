import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Database
DB_PATH = os.path.join(BASE_DIR, "database", "violations.db")

# Image storage
IMAGE_DIR = os.path.join(BASE_DIR, "static", "violation_images")

# Simulation settings
SIMULATION_INTERVAL_MIN = 5   # seconds between violations (min)
SIMULATION_INTERVAL_MAX = 12  # seconds between violations (max)

# Detection thresholds
REPEAT_OFFENDER_THRESHOLD = 3  # violations before flagged as repeat offender
CONFIDENCE_THRESHOLD = 0.75

# Locations for simulation
LOCATIONS = [
    "MG Road Junction, Bangalore",
    "Andheri Signal, Mumbai",
    "Connaught Place, Delhi",
    "Anna Salai Crossing, Chennai",
    "Banjara Hills Signal, Hyderabad",
    "FC Road Junction, Pune",
    "Salt Lake Sector V, Kolkata",
    "CG Road Signal, Ahmedabad",
]

# Indian state codes for plate generation
STATE_CODES = ["MH", "TN", "KA", "DL", "AP", "GJ", "WB", "RJ", "UP", "MP"]
