from flask import Blueprint, request, jsonify, session, current_app
from models import User

user_bp = Blueprint('user', __name__)

def login_required(f):
    """Decorator to require login"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_email' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function


@user_bp.route('/profile', methods=['GET'])
@login_required
def get_profile():
    """Get user profile"""
    db = current_app.config['DB']
    email = session['user_email']
    
    user = User.find_by_email(db, email)
    weaknesses = User.get_weaknesses(db, email)
    
    if user:
        return jsonify({
            'email': user['email'],
            'name': user['name'],
            'age': user['age'],
            'gender': user['gender'],
            'fitness_level': user['fitness_level'],
            'weaknesses': weaknesses
        }), 200
    else:
        return jsonify({'error': 'User not found'}), 404


@user_bp.route('/profile', methods=['PUT'])
@login_required
def update_profile():
    """Update user profile"""
    db = current_app.config['DB']
    email = session['user_email']
    data = request.json
    
    # Prepare updates
    updates = {}
    if 'name' in data:
        updates['name'] = data['name']
    if 'age' in data:
        updates['age'] = data['age']
    if 'gender' in data:
        updates['gender'] = data['gender']
    if 'fitness_level' in data:
        updates['fitness_level'] = data['fitness_level']
    
    success = User.update_profile(db, email, updates)
    
    if success:
        # Update session if name changed
        if 'name' in updates:
            session['user_name'] = updates['name']
        return jsonify({'message': 'Profile updated successfully'}), 200
    else:
        return jsonify({'error': 'Update failed'}), 500


@user_bp.route('/weaknesses', methods=['POST'])
@login_required
def add_weakness():
    """Add a muscle weakness/focus area"""
    db = current_app.config['DB']
    email = session['user_email']
    data = request.json
    
    if 'muscle' not in data:
        return jsonify({'error': 'Muscle name required'}), 400
    
    success = User.add_weakness(db, email, data['muscle'])
    
    if success:
        return jsonify({'message': 'Weakness added'}), 200
    else:
        return jsonify({'error': 'Failed to add weakness'}), 500


@user_bp.route('/weaknesses', methods=['GET'])
@login_required
def get_weaknesses():
    """Get user's weaknesses"""
    db = current_app.config['DB']
    email = session['user_email']
    
    weaknesses = User.get_weaknesses(db, email)
    return jsonify({'weaknesses': weaknesses}), 200


@user_bp.route('/strengths', methods=['POST'])
@login_required
def add_strength():
    """Add a muscle strength"""
    db = current_app.config['DB']
    email = session['user_email']
    data = request.json
    
    if 'muscle' not in data:
        return jsonify({'error': 'Muscle name required'}), 400
    
    success = User.add_strength(db, email, data['muscle'])
    
    if success:
        return jsonify({'message': 'Strength added'}), 200
    else:
        return jsonify({'error': 'Failed to add strength'}), 500


@user_bp.route('/strengths', methods=['GET'])
@login_required
def get_strengths():
    """Get user's strengths"""
    db = current_app.config['DB']
    email = session['user_email']
    
    strengths = User.get_strengths(db, email)
    return jsonify({'strengths': strengths}), 200


@user_bp.route('/liked-exercises', methods=['GET'])
@login_required
def get_liked_exercises():
    """Get user's liked exercises"""
    db = current_app.config['DB']
    email = session['user_email']
    
    exercises = User.get_liked_exercises(db, email)
    return jsonify({'exercises': exercises}), 200


@user_bp.route('/liked-exercises', methods=['POST'])
@login_required
def like_exercise():
    """Like an exercise"""
    db = current_app.config['DB']
    email = session['user_email']
    data = request.json
    
    if 'exercise_name' not in data:
        return jsonify({'error': 'Exercise name required'}), 400
    
    success = User.like_exercise(db, email, data['exercise_name'])
    
    if success:
        return jsonify({'message': 'Exercise liked'}), 200
    else:
        return jsonify({'error': 'Failed to like exercise'}), 500


@user_bp.route('/liked-exercises/<exercise_name>', methods=['DELETE'])
@login_required
def unlike_exercise(exercise_name):
    """Unlike an exercise"""
    db = current_app.config['DB']
    email = session['user_email']
    
    success = User.unlike_exercise(db, email, exercise_name)
    
    if success:
        return jsonify({'message': 'Exercise unliked'}), 200
    else:
        return jsonify({'error': 'Failed to unlike exercise'}), 500
