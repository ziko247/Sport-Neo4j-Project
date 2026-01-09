from flask import Blueprint, request, jsonify, session, current_app
from models import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    data = request.json
    
    # Validate required fields
    if not all(k in data for k in ('email', 'password', 'name')):
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Check if user already exists
    db = current_app.config['DB']
    existing_user = User.find_by_email(db, data['email'])
    
    if existing_user:
        return jsonify({'error': 'Email already registered'}), 409
    
    # Create user
    success = User.create(
        db,
        email=data['email'],
        password=data['password'],
        name=data['name'],
        age=data.get('age'),
        gender=data.get('gender'),
        fitness_level=data.get('fitness_level', 'Intermediate')
    )
    
    if success:
        return jsonify({'message': 'Registration successful'}), 201
    else:
        return jsonify({'error': 'Registration failed'}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user"""
    data = request.json
    
    if not all(k in data for k in ('email', 'password')):
        return jsonify({'error': 'Missing email or password'}), 400
    
    db = current_app.config['DB']
    user = User.find_by_email(db, data['email'])
    
    if not user or not User.verify_password(user['password'], data['password']):
        return jsonify({'error': 'Invalid email or password'}), 401
    
    # Store user in session
    session.permanent = True
    session['user_email'] = user['email']
    session['user_name'] = user['name']
    
    print(f"DEBUG: Session after login: {dict(session)}")
    print(f"DEBUG: Session ID: {session.sid if hasattr(session, 'sid') else 'N/A'}")
    
    return jsonify({
        'message': 'Login successful',
        'user': {
            'email': user['email'],
            'name': user['name'],
            'fitness_level': user['fitness_level']
        }
    }), 200


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Logout user"""
    session.clear()
    return jsonify({'message': 'Logout successful'}), 200


@auth_bp.route('/check-session', methods=['GET'])
def check_session():
    """Check if user is logged in"""
    print(f"DEBUG: Session contents: {dict(session)}")
    print(f"DEBUG: User email in session: {'user_email' in session}")
    
    if 'user_email' in session:
        return jsonify({
            'logged_in': True,
            'user': {
                'email': session['user_email'],
                'name': session['user_name']
            }
        }), 200
    else:
        return jsonify({'logged_in': False}), 200
