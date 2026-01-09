# FitGenius - Gym Exercise Recommendation System

A full-stack web application that provides personalized workout recommendations based on user fitness levels and target muscle groups.

## Project Structure

```
Sport/
├── backend/                    # Flask Backend
│   ├── app.py                 # Main Flask application
│   ├── config.py              # Configuration settings
│   ├── models.py              # Database models and queries
│   └── routes/                # API route handlers
│       ├── auth.py            # Authentication endpoints
│       ├── user.py            # User profile endpoints
│       └── exercises.py       # Exercise recommendation endpoints
│
├── frontend/                   # Frontend Application
│   ├── index.html             # Landing page
│   ├── css/
│   │   └── style.css          # All styles
│   ├── js/
│   │   └── app.js             # Client-side logic
│   └── pages/                 # Application pages
│       ├── login.html         # User login
│       ├── register.html      # User registration
│       ├── onboarding.html    # Multi-step profile setup
│       ├── dashboard.html     # User dashboard
│       ├── profile.html       # Profile management
│       ├── exercises.html     # Exercise recommendations
│       ├── workouts.html      # Workout list & creation
│       └── workout-detail.html # View/edit specific workout
│
├── gym_exercises.csv          # Exercise database (700+ exercises)
├── import_exercises.py        # Script to import exercises to Neo4j
└── requirements.txt           # Python dependencies
```

## Features

### Current Features
- 🔐 **User Authentication** - Secure registration and login
- 🎯 **Onboarding Flow** - Set your strengths and focus areas when you sign up
- 👤 **User Profile Management** - Customize fitness level, age, gender
- 💪 **Strength & Weakness Tracking** - Define what you're good at and what to improve
- 🏋️ **Personalized Recommendations** - Get exercises based on:
  - User fitness level (Beginner, Intermediate, Expert)
  - Selected focus areas/weaknesses
  - Exercise difficulty
- ❤️ **Like Exercises** - Favorite exercises for quick access
- 📋 **Workout Creation** - Create custom workout playlists
- ➕ **Add to Workout** - Build workouts by adding exercises
- 📊 **User Dashboard** - Overview of your fitness journey
- 🗂️ **Workout Management** - View, edit, and organize your workout routines
- 🏋️ **700+ Exercises** - Comprehensive database with details (equipment, difficulty, mechanics)

### Ready for Expansion
- Progress tracking
- Workout history
- Custom workout creation
- Exercise favorites
- Social features
- More coming soon...

## Tech Stack

### Backend
- **Flask** - Python web framework
- **Neo4j** - Graph database for storing exercises and relationships
- **Flask-CORS** - Cross-origin resource sharing
- **Werkzeug** - Password hashing and security

### Frontend
- **HTML5** - Structure
- **CSS3** - Modern responsive design
- **Vanilla JavaScript** - Client-side logic
- **Fetch API** - HTTP requests

## Setup Instructions

### Prerequisites
1. Python 3.8+
2. Neo4j Database (running on `bolt://localhost:7687`)
3. Neo4j credentials: username `neo4j`, password `password`

### Installation

1. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

2. **Start Neo4j Database**
   - Make sure Neo4j is running on `bolt://localhost:7687`
   - Update credentials in `backend/config.py` if needed

3. **Import Exercises (First Time Only)**
```bash
python import_exercises.py
```

4. **Start the Flask Server**
```bash
cd backend
python app.py
```

The server will start on `http://localhost:5000`

5. **Access the Application**
   - Open your browser and go to `http://localhost:5000`
   - Or directly access pages like `http://localhost:5000/pages/register.html`

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/logout` - Logout user
- `GET /api/auth/check-session` - Check if user is logged in

### User Management
- `GET /api/user/profile` - Get user profile
- `PUT /api/user/profile` - Update user profile
- `POST /api/user/weaknesses` - Add focus area
- `GET /api/user/weaknesses` - Get user's focus areas
- `POST /api/user/strengths` - Add strength area
- `GET /api/user/strengths` - Get user's strengths
- `POST /api/user/liked-exercises` - Like an exercise
- `GET /api/user/liked-exercises` - Get liked exercises
- `DELETE /api/user/liked-exercises/:name` - Unlike an exercise

### Exercises
- `GET /api/exercises/muscles` - Get all muscle groups
- `GET /api/exercises/recommendations` - Get personalized recommendations
- `POST /api/exercises/create-program` - Create custom program (legacy)

### Workouts
- `GET /api/workouts` - Get all user workouts
- `POST /api/workouts` - Create new workout
- `GET /api/workouts/:name` - Get workout details
- `DELETE /api/workouts/:name` - Delete workout
- `POST /api/workouts/:name/exercises` - Add exercise to workout
- `DELETE /api/workouts/:name/exercises/:exercise` - Remove exercise from workout

## Database Schema

### Nodes
- **User** - User accounts with profile information
- **Exercise** - Exercise details (name, difficulty, mechanics)
- **Muscle** - Muscle groups (Chest, Biceps, etc.)
- **Equipment** - Required equipment (Barbell, Dumbbell, etc.)
- **Workout** - User-created workout playlists

### Relationships
- `(User)-[:FOCUSES_ON]->(Muscle)` - User's target muscle groups (weaknesses)
- `(User)-[:STRONG_IN]->(Muscle)` - User's strong muscle groups
- `(User)-[:LIKES]->(Exercise)` - User's favorite exercises
- `(User)-[:OWNS]->(Workout)` - User's workouts
- `(Workout)-[:CONTAINS]->(Exercise)` - Exercises in a workout
- `(Exercise)-[:TARGETS]->(Muscle)` - Exercise targets muscle
- `(Exercise)-[:REQUIRES]->(Equipment)` - Exercise needs equipment

## Usage Flow

1. **Register** - Create an account with basic information
2. **Onboarding** - Set your strongest muscle groups and areas to focus on
3. **Dashboard** - View your personalized fitness overview
4. **Browse Exercises** - Get recommendations based on your profile
5. **Like Exercises** - Favorite exercises you want to remember
6. **Create Workouts** - Build custom workout routines (like playlists)
7. **Add to Workouts** - Add exercises to your workout routines
8. **Track Progress** - (Coming soon) Monitor your fitness journey

## Configuration

Edit `backend/config.py` to change:
- Neo4j connection details
- Session settings
- Debug mode

## Development Notes

- Sessions are stored server-side with 1-hour timeout
- CORS is enabled for development
- Debug mode is ON (disable for production)
- All routes except auth require authentication
- Frontend uses async/await for API calls

## Future Enhancements

- Workout plan creation and scheduling
- Exercise video demonstrations
- Progress tracking and analytics
- Social features (share workouts, follow friends)
- Mobile app version
- Exercise timer and rest periods
- Custom exercise creation
- Nutritional recommendations
- Achievement badges and gamification

## Security Notes

- Passwords are hashed using Werkzeug's secure methods
- Sessions use HTTP-only cookies
- CORS is configured for localhost development
- For production: Update secret key, disable debug, configure HTTPS

## License

MIT License - Feel free to use and modify

## Support

For issues or questions, please open an issue on the repository.
