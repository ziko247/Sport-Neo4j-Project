from flask import Flask, jsonify, request, session
from neo4j import GraphDatabase
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import secrets

app = Flask(__name__)
CORS(app, supports_credentials=True)
app.secret_key = secrets.token_hex(16)

URI = "bolt://localhost:7687"
AUTH = ("neo4j", "password")
driver = GraphDatabase.driver(URI, auth=AUTH)

def get_difficulty_range(level):
    if level == 'Beginner': return [1, 2]
    if level == 'Expert': return [4, 5]
    return [2, 3, 4] # Intermediate

@app.route('/')
def home():
    return jsonify({
        "message": "Gym Exercise Program API",
        "endpoints": {
            "/api/create-program": {
                "method": "POST",
                "description": "Create a personalized workout program",
                "parameters": {
                    "level": "Beginner, Intermediate, or Expert",
                    "weaknesses": "Array of muscle groups to focus on"
                }
            }
        }
    })

@app.route('/api/create-program', methods=['POST'])
def create_program():
    data = request.json
    # Data looks like: { "level": "Beginner", "weaknesses": ["Chest", "Biceps"] }
    
    level = data.get('level', 'Intermediate')
    weaknesses = data.get('weaknesses', [])
    difficulty_range = get_difficulty_range(level)

    query = """
    MATCH (e:Exercise)-[:TARGETS]->(m:Muscle)
    MATCH (e)-[:REQUIRES]->(eq:Equipment)
    
    // 1. Filter by Difficulty
    WHERE e.difficulty IN $diff_range
    
    // 2. Score: Give 10 points if muscle is a weakness, else 1 point
    WITH e, m, eq,
         CASE WHEN m.name IN $weaknesses THEN 10 ELSE 1 END AS score
    
    // 3. Sort by score (high first)
    ORDER BY score DESC, e.difficulty ASC
    
    // 4. Group by Muscle and pick top 3 exercises
    WITH m.name as muscle, collect({
        name: e.name, 
        equipment: eq.name, 
        difficulty: e.difficulty
    })[0..3] as exercises
    
    // 5. Filter: Return only relevant muscles if weaknesses are selected
    WHERE size($weaknesses) = 0 OR muscle IN $weaknesses
    
    RETURN muscle, exercises
    """

    try:
        with driver.session() as session:
            result = session.run(query, diff_range=difficulty_range, weaknesses=weaknesses)
            return jsonify([record.data() for record in result])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000, debug=True)