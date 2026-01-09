from flask import Blueprint, request, jsonify, session, current_app
from models import User

workout_bp = Blueprint('workout', __name__)

def login_required(f):
    """Decorator to require login"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_email' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function


@workout_bp.route('', methods=['GET'])
@login_required
def get_workouts():
    """Get all user workouts"""
    db = current_app.config['DB']
    email = session['user_email']
    
    workouts = User.get_workouts(db, email)
    return jsonify({'workouts': workouts}), 200


@workout_bp.route('', methods=['POST'])
@login_required
def create_workout():
    """Create a new workout"""
    db = current_app.config['DB']
    email = session['user_email']
    data = request.json
    
    if 'name' not in data:
        return jsonify({'error': 'Workout name required'}), 400
    
    success = User.create_workout(
        db, 
        email, 
        data['name'], 
        data.get('description')
    )
    
    if success:
        return jsonify({'message': 'Workout created successfully'}), 201
    else:
        return jsonify({'error': 'Failed to create workout'}), 500


@workout_bp.route('/<workout_name>', methods=['GET'])
@login_required
def get_workout_detail(workout_name):
    """Get workout details"""
    db = current_app.config['DB']
    email = session['user_email']
    
    workout = User.get_workout_details(db, email, workout_name)
    
    if workout:
        return jsonify(workout), 200
    else:
        return jsonify({'error': 'Workout not found'}), 404


@workout_bp.route('/<workout_name>', methods=['DELETE'])
@login_required
def delete_workout(workout_name):
    """Delete a workout"""
    db = current_app.config['DB']
    email = session['user_email']
    
    success = User.delete_workout(db, email, workout_name)
    
    if success:
        return jsonify({'message': 'Workout deleted'}), 200
    else:
        return jsonify({'error': 'Failed to delete workout'}), 500


@workout_bp.route('/<workout_name>/exercises', methods=['POST'])
@login_required
def add_exercise_to_workout(workout_name):
    """Add an exercise to a workout"""
    db = current_app.config['DB']
    email = session['user_email']
    data = request.json
    
    if 'exercise_name' not in data:
        return jsonify({'error': 'Exercise name required'}), 400
    
    success = User.add_exercise_to_workout(
        db, 
        email, 
        workout_name, 
        data['exercise_name']
    )
    
    if success:
        return jsonify({'message': 'Exercise added to workout'}), 200
    else:
        return jsonify({'error': 'Failed to add exercise'}), 500


@workout_bp.route('/<workout_name>/exercises/<exercise_name>', methods=['DELETE'])
@login_required
def remove_exercise_from_workout(workout_name, exercise_name):
    """Remove an exercise from a workout"""
    db = current_app.config['DB']
    email = session['user_email']
    
    success = User.remove_exercise_from_workout(db, email, workout_name, exercise_name)
    
    if success:
        return jsonify({'message': 'Exercise removed from workout'}), 200
    else:
        return jsonify({'error': 'Failed to remove exercise'}), 500
