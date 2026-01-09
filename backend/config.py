class Config:
    # Flask Config
    SECRET_KEY = 'your-secret-key-change-in-production-12345678901234567890'
    DEBUG = True
    
    # Neo4j Config
    NEO4J_URI = "bolt://localhost:7687"
    NEO4J_USER = "neo4j"
    NEO4J_PASSWORD = "password"
    
    # Session Config
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'  # Lax for same-origin requests
    SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
    SESSION_COOKIE_NAME = 'fitgenius_session'
    PERMANENT_SESSION_LIFETIME = 3600  # 1 hour
