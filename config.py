import os

class Config:
    SECRET_KEY = "your-secret-key-here-change-in-production"

    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    DB_PATH = os.path.join(BASE_DIR, "database", "voting_system.db")

    SQLALCHEMY_DATABASE_URI = "sqlite:///" + DB_PATH.replace("\\", "/")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    OTP_EXPIRY_MINUTES = 5
    FACE_MATCH_THRESHOLD = 0.6
    MAX_OTP_ATTEMPTS = 3