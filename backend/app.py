from flask import Flask, send_from_directory
from flask_cors import CORS
from config import Config
from models import Database

# Import routes
from routes.auth import auth_bp
from routes.user import user_bp
from routes.exercises import exercise_bp
from routes.workouts import workout_bp

app = Flask(__name__, static_folder='../frontend')
app.config.from_object(Config)

# Configure CORS to allow credentials and multiple origins
CORS(app, 
     supports_credentials=True,
     origins=['http://localhost:5000', 'http://127.0.0.1:5000', 
              'http://localhost:5500', 'http://127.0.0.1:5500'],
     allow_headers=['Content-Type'],
     expose_headers=['Set-Cookie'],
     max_age=3600)

# Initialize database
db = Database(
    uri=app.config['NEO4J_URI'],
    user=app.config['NEO4J_USER'],
    password=app.config['NEO4J_PASSWORD']
)
app.config['DB'] = db

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(user_bp, url_prefix='/api/user')
app.register_blueprint(exercise_bp, url_prefix='/api/exercises')
app.register_blueprint(workout_bp, url_prefix='/api/workouts')


# Serve frontend
@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')


@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('../frontend', path)


@app.route('/api')
def api_info():
    """API information"""
    return {
        "name": "Gym Exercise Recommendation API",
        "version": "2.0",
        "endpoints": {
            "auth": {
                "/api/auth/register": "POST - Register new user",
                "/api/auth/login": "POST - Login user",
                "/api/auth/logout": "POST - Logout user",
                "/api/auth/check-session": "GET - Check login status"
            },
            "user": {
                "/api/user/profile": "GET/PUT - Get or update user profile",
                "/api/user/weaknesses": "GET/POST - Manage muscle weaknesses"
            },
            "exercises": {
                "/api/exercises/muscles": "GET - Get all muscle groups",
                "/api/exercises/recommendations": "GET - Get personalized recommendations",
                "/api/exercises/create-program": "POST - Create custom program"
            }
        }
    }


if __name__ == '__main__':
    try:
        app.run(host='0.0.0.0', port=5000, debug=True)
    finally:
        db.close()
