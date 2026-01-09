from flask import Blueprint, request, jsonify, session, current_app
from models import Exercise, User

exercise_bp = Blueprint('exercise', __name__)

def login_required(f):
    """Decorator to require login"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_email' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function


@exercise_bp.route('/muscles', methods=['GET'])
def get_muscles():
    """Get all available muscle groups"""
    db = current_app.config['DB']
    muscles = Exercise.get_all_muscles(db)
    return jsonify({'muscles': muscles}), 200


@exercise_bp.route('/recommendations', methods=['GET'])
@login_required
def get_recommendations():
    """Get personalized exercise recommendations"""
    db = current_app.config['DB']
    email = session['user_email']
    
    # Get user info
    user = User.find_by_email(db, email)
    weaknesses = User.get_weaknesses(db, email)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # Get recommendations
    fitness_level = user.get('fitness_level', 'Intermediate')
    recommendations = Exercise.get_recommended_exercises(db, fitness_level, weaknesses)
    
    return jsonify({
        'fitness_level': fitness_level,
        'weaknesses': weaknesses,
        'recommendations': recommendations
    }), 200


@exercise_bp.route('/create-program', methods=['POST'])
def create_program():
    """Create a custom workout program (legacy endpoint)"""
    db = current_app.config['DB']
    data = request.json
    
    level = data.get('level', 'Intermediate')
    weaknesses = data.get('weaknesses', [])
    
    recommendations = Exercise.get_recommended_exercises(db, level, weaknesses)
    
    return jsonify(recommendations), 200


@exercise_bp.route('/by-muscle/<muscle_name>', methods=['GET'])
def get_exercises_by_muscle(muscle_name):
    """Get all exercises for a specific muscle"""
    db = current_app.config['DB']
    
    # Get fitness level from session if logged in
    fitness_level = 'Intermediate'
    if 'user_email' in session:
        user = User.find_by_email(db, session['user_email'])
        if user:
            fitness_level = user.get('fitness_level', 'Intermediate')
    
    difficulty_map = {
        'Beginner': [1, 2],
        'Intermediate': [2, 3, 4],
        'Expert': [4, 5]
    }
    difficulty_range = difficulty_map.get(fitness_level, [2, 3, 4])
    
    query = """
    MATCH (e:Exercise)-[:TARGETS]->(m:Muscle {name: $muscle})
    MATCH (e)-[:REQUIRES]->(eq:Equipment)
    WHERE e.difficulty IN $diff_range
    RETURN e.name as name, e.difficulty as difficulty, e.mechanics as mechanics,
           eq.name as equipment, COALESCE(e.likes, 0) as likes,
           e.preparation as preparation, e.execution as execution
    ORDER BY likes DESC, e.difficulty ASC
    """
    
    with db.get_session() as db_session:
        result = db_session.run(query, muscle=muscle_name, diff_range=difficulty_range)
        exercises = [dict(record) for record in result]
    
    return jsonify({'muscle': muscle_name, 'exercises': exercises}), 200
