from neo4j import GraphDatabase
from werkzeug.security import generate_password_hash, check_password_hash

class Database:
    def __init__(self, uri, user, password):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
    
    def close(self):
        self.driver.close()
    
    def get_session(self):
        return self.driver.session()


class User:
    @staticmethod
    def create(db, email, password, name, age=None, gender=None, fitness_level=None):
        """Create a new user account"""
        hashed_password = generate_password_hash(password)
        
        query = """
        CREATE (u:User {
            email: $email,
            password: $password,
            name: $name,
            age: $age,
            gender: $gender,
            fitness_level: $fitness_level,
            created_at: datetime()
        })
        RETURN u
        """
        
        with db.get_session() as session:
            result = session.run(query, 
                email=email,
                password=hashed_password,
                name=name,
                age=age,
                gender=gender,
                fitness_level=fitness_level
            )
            return result.single() is not None
    
    @staticmethod
    def find_by_email(db, email):
        """Find user by email"""
        query = """
        MATCH (u:User {email: $email})
        RETURN u.email as email, u.password as password, u.name as name,
               u.age as age, u.gender as gender, u.fitness_level as fitness_level
        """
        
        with db.get_session() as session:
            result = session.run(query, email=email)
            record = result.single()
            return dict(record) if record else None
    
    @staticmethod
    def verify_password(stored_password, provided_password):
        """Verify password hash"""
        return check_password_hash(stored_password, provided_password)
    
    @staticmethod
    def update_profile(db, email, updates):
        """Update user profile"""
        query = """
        MATCH (u:User {email: $email})
        SET u.name = COALESCE($name, u.name),
            u.age = COALESCE($age, u.age),
            u.gender = COALESCE($gender, u.gender),
            u.fitness_level = COALESCE($fitness_level, u.fitness_level)
        RETURN u
        """
        
        with db.get_session() as session:
            result = session.run(query, email=email, **updates)
            return result.single() is not None
    
    @staticmethod
    def add_weakness(db, email, muscle):
        """Add a muscle weakness/focus area for user"""
        query = """
        MATCH (u:User {email: $email})
        MATCH (m:Muscle {name: $muscle})
        MERGE (u)-[:FOCUSES_ON]->(m)
        RETURN u, m
        """
        
        with db.get_session() as session:
            result = session.run(query, email=email, muscle=muscle)
            return result.single() is not None
    
    @staticmethod
    def get_weaknesses(db, email):
        """Get user's muscle weaknesses"""
        query = """
        MATCH (u:User {email: $email})-[:FOCUSES_ON]->(m:Muscle)
        RETURN collect(m.name) as weaknesses
        """
        
        with db.get_session() as session:
            result = session.run(query, email=email)
            record = result.single()
            return record['weaknesses'] if record else []
    
    @staticmethod
    def add_strength(db, email, muscle):
        """Add a muscle strength for user"""
        query = """
        MATCH (u:User {email: $email})
        MATCH (m:Muscle {name: $muscle})
        MERGE (u)-[:STRONG_IN]->(m)
        RETURN u, m
        """
        
        with db.get_session() as session:
            result = session.run(query, email=email, muscle=muscle)
            return result.single() is not None
    
    @staticmethod
    def get_strengths(db, email):
        """Get user's muscle strengths"""
        query = """
        MATCH (u:User {email: $email})-[:STRONG_IN]->(m:Muscle)
        RETURN collect(m.name) as strengths
        """
        
        with db.get_session() as session:
            result = session.run(query, email=email)
            record = result.single()
            return record['strengths'] if record else []
    
    @staticmethod
    def like_exercise(db, email, exercise_name):
        """Like/favorite an exercise and increment likes count"""
        query = """
        MATCH (u:User {email: $email})
        MATCH (e:Exercise {name: $exercise_name})
        MERGE (u)-[:LIKES]->(e)
        SET e.likes = COALESCE(e.likes, 0) + 5
        RETURN u, e
        """
        
        with db.get_session() as session:
            result = session.run(query, email=email, exercise_name=exercise_name)
            return result.single() is not None
    
    @staticmethod
    def unlike_exercise(db, email, exercise_name):
        """Unlike/unfavorite an exercise and decrement likes count"""
        query = """
        MATCH (u:User {email: $email})-[r:LIKES]->(e:Exercise {name: $exercise_name})
        DELETE r
        SET e.likes = CASE WHEN e.likes > 5 THEN e.likes - 5 ELSE 0 END
        RETURN count(r) as deleted
        """
        
        with db.get_session() as session:
            result = session.run(query, email=email, exercise_name=exercise_name)
            record = result.single()
            return record['deleted'] > 0 if record else False
    
    @staticmethod
    def get_liked_exercises(db, email):
        """Get user's liked exercises"""
        query = """
        MATCH (u:User {email: $email})-[:LIKES]->(e:Exercise)
        MATCH (e)-[:TARGETS]->(m:Muscle)
        MATCH (e)-[:REQUIRES]->(eq:Equipment)
        RETURN e.name as name, e.difficulty as difficulty, e.mechanics as mechanics,
               m.name as muscle, eq.name as equipment
        ORDER BY e.name
        """
        
        with db.get_session() as session:
            result = session.run(query, email=email)
            return [dict(record) for record in result]
    
    @staticmethod
    def create_workout(db, email, workout_name, description=None):
        """Create a new workout"""
        query = """
        MATCH (u:User {email: $email})
        CREATE (w:Workout {
            name: $workout_name,
            description: $description,
            created_at: datetime(),
            updated_at: datetime()
        })
        MERGE (u)-[:OWNS]->(w)
        RETURN w.name as name, w.description as description
        """
        
        with db.get_session() as session:
            result = session.run(query, email=email, workout_name=workout_name, description=description)
            return result.single() is not None
    
    @staticmethod
    def get_workouts(db, email):
        """Get all user's workouts"""
        query = """
        MATCH (u:User {email: $email})-[:OWNS]->(w:Workout)
        OPTIONAL MATCH (w)-[c:CONTAINS]->(e:Exercise)
        WITH w, count(e) as exercise_count
        RETURN w.name as name, w.description as description, 
               toString(w.created_at) as created_at, toString(w.updated_at) as updated_at,
               exercise_count
        ORDER BY w.updated_at DESC
        """
        
        with db.get_session() as session:
            result = session.run(query, email=email)
            return [dict(record) for record in result]
    
    @staticmethod
    def get_workout_details(db, email, workout_name):
        """Get workout details with exercises"""
        query = """
        MATCH (u:User {email: $email})-[:OWNS]->(w:Workout {name: $workout_name})
        OPTIONAL MATCH (w)-[c:CONTAINS]->(e:Exercise)
        OPTIONAL MATCH (e)-[:TARGETS]->(m:Muscle)
        OPTIONAL MATCH (e)-[:REQUIRES]->(eq:Equipment)
        WITH w, e, m, eq, c
        ORDER BY c.order
        RETURN w.name as workout_name, w.description as description,
               collect({
                   name: e.name,
                   difficulty: e.difficulty,
                   mechanics: e.mechanics,
                   muscle: m.name,
                   equipment: eq.name,
                   order: c.order
               }) as exercises
        """
        
        with db.get_session() as session:
            result = session.run(query, email=email, workout_name=workout_name)
            record = result.single()
            if record:
                data = dict(record)
                # Filter out None exercises (when workout is empty)
                data['exercises'] = [e for e in data['exercises'] if e['name'] is not None]
                return data
            return None
    
    @staticmethod
    def add_exercise_to_workout(db, email, workout_name, exercise_name):
        """Add an exercise to a workout"""
        query = """
        MATCH (u:User {email: $email})-[:OWNS]->(w:Workout {name: $workout_name})
        MATCH (e:Exercise {name: $exercise_name})
        OPTIONAL MATCH (w)-[r:CONTAINS]->()
        WITH w, e, count(r) as current_count
        MERGE (w)-[c:CONTAINS]->(e)
        ON CREATE SET c.order = current_count, w.updated_at = datetime()
        RETURN w, e
        """
        
        with db.get_session() as session:
            result = session.run(query, email=email, workout_name=workout_name, exercise_name=exercise_name)
            return result.single() is not None
    
    @staticmethod
    def remove_exercise_from_workout(db, email, workout_name, exercise_name):
        """Remove an exercise from a workout"""
        query = """
        MATCH (u:User {email: $email})-[:OWNS]->(w:Workout {name: $workout_name})
        MATCH (w)-[c:CONTAINS]->(e:Exercise {name: $exercise_name})
        DELETE c
        SET w.updated_at = datetime()
        RETURN count(c) as deleted
        """
        
        with db.get_session() as session:
            result = session.run(query, email=email, workout_name=workout_name, exercise_name=exercise_name)
            record = result.single()
            return record['deleted'] > 0 if record else False
    
    @staticmethod
    def delete_workout(db, email, workout_name):
        """Delete a workout"""
        query = """
        MATCH (u:User {email: $email})-[:OWNS]->(w:Workout {name: $workout_name})
        DETACH DELETE w
        RETURN count(w) as deleted
        """
        
        with db.get_session() as session:
            result = session.run(query, email=email, workout_name=workout_name)
            record = result.single()
            return record['deleted'] > 0 if record else False


class Exercise:
    @staticmethod
    def get_all_muscles(db):
        """Get all muscle groups"""
        query = "MATCH (m:Muscle) RETURN DISTINCT m.name as name ORDER BY name"
        
        with db.get_session() as session:
            result = session.run(query)
            return [record['name'] for record in result]
    
    @staticmethod
    def get_recommended_exercises(db, fitness_level, weaknesses=None):
        """Get personalized exercise recommendations"""
        # Determine difficulty range based on fitness level
        difficulty_map = {
            'Beginner': [1, 2],
            'Intermediate': [2, 3, 4],
            'Expert': [4, 5]
        }
        difficulty_range = difficulty_map.get(fitness_level, [2, 3, 4])
        weaknesses = weaknesses or []
        
        query = """
        MATCH (e:Exercise)-[:TARGETS]->(m:Muscle)
        MATCH (e)-[:REQUIRES]->(eq:Equipment)
        WHERE e.difficulty IN $diff_range
        
        WITH e, m, eq,
             CASE WHEN m.name IN $weaknesses THEN 10 ELSE 1 END AS score
        
        ORDER BY score DESC, COALESCE(e.likes, 0) DESC, e.difficulty ASC
        
        WITH m.name as muscle, collect({
            name: e.name, 
            equipment: eq.name, 
            difficulty: e.difficulty,
            mechanics: e.mechanics,
            likes: COALESCE(e.likes, 0),
            preparation: e.preparation,
            execution: e.execution
        }) as exercises
        
        WHERE size($weaknesses) = 0 OR muscle IN $weaknesses
        
        RETURN muscle, exercises[0..3] as top_exercises, size(exercises) as total_count
        ORDER BY muscle
        """
        
        with db.get_session() as session:
            result = session.run(query, diff_range=difficulty_range, weaknesses=weaknesses)
            return [dict(record) for record in result]
