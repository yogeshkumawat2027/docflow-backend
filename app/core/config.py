import os

class Settings:
    # Production URLs (Render)
    DATABASE_URL = "postgresql://docdb_ujos_user:8G9BTrRxoVOIWU3fSHDwKpDSOwkYMJqJ@dpg-d74gmspaae7s73bgor00-a/docdb_ujos"
    REDIS_URL = "rediss://default_ro:ggAAAAAAAVUdAAIgcDJb6x9NGzMVI8tS8ABBjWQoxyjZX6C-SsKg_IseWScrFA@internal-ladybird-87325.upstash.io:6379"
    
    # Local URLs (for local development - uncomment to use)
    # DATABASE_URL = "postgresql://postgres:password@localhost:5432/docdb"
    # REDIS_URL = "redis://localhost:6379/0"
    
    UPLOAD_DIR = "uploads"

settings = Settings()