import pandas as pd
from neo4j import GraphDatabase

# CONFIGURATION
CSV_FILE = "gym_exercises.csv"
URI = "bolt://localhost:7687"
AUTH = ("neo4j", "password") # <--- MAKE SURE THIS IS CORRECT

def clean_string(text):
    if pd.isna(text): return None
    return str(text).strip().title()

def clean_description(text):
    if pd.isna(text): return None
    return str(text).strip()

def import_csv():
    print("⏳ Loading and Cleaning CSV...")
    try:
        df = pd.read_csv(CSV_FILE)
        
        # CLEANING DATA
        df['Main_muscle'] = df['Main_muscle'].apply(clean_string)
        df['Target_Muscles'] = df['Target_Muscles'].apply(clean_string)
        # Fallback: If Main_muscle is missing, use Target_Muscles, then 'Full Body'
        df['Main_muscle'] = df['Main_muscle'].fillna(df['Target_Muscles']).fillna('Full Body')
        df['Equipment'] = df['Equipment'].apply(clean_string).fillna('Body Only')
        df['Difficulty (1-5)'] = pd.to_numeric(df['Difficulty (1-5)'], errors='coerce').fillna(3)
        df['Preparation'] = df['Preparation'].apply(clean_description).fillna('No preparation instructions available.')
        df['Execution'] = df['Execution'].apply(clean_description).fillna('No execution instructions available.')

    except Exception as e:
        print(f"❌ Error reading CSV: {e}")
        return

    driver = GraphDatabase.driver(URI, auth=AUTH)

    # CYPHER QUERY
    query = """
    MERGE (e:Exercise {name: $name})
    SET e.difficulty = toInteger($difficulty),
        e.mechanics = $mechanics,
        e.preparation = $preparation,
        e.execution = $execution

    MERGE (m:Muscle {name: $muscle})
    MERGE (e)-[:TARGETS]->(m)

    MERGE (eq:Equipment {name: $equipment})
    MERGE (e)-[:REQUIRES]->(eq)
    """
    
    with driver.session() as session:
        # ==========================================
        # 1. CLEAR DATABASE BEFORE IMPORTING
        # ==========================================
        print("🧹 Clearing old database data...")
        session.run("MATCH (n) DETACH DELETE n")
        print("✨ Database is empty. Starting import...")

        # ==========================================
        # 2. START IMPORT
        # ==========================================
        print(f"🚀 Importing {len(df)} exercises into Neo4j...")
        count = 0
        for index, row in df.iterrows():
            try:
                session.run(query, 
                            name=row['Exercise Name'].strip(),
                            muscle=row['Main_muscle'],
                            equipment=row['Equipment'],
                            preparation=row['Preparation'],
                            execution=row['Execution'],
                            difficulty=row['Difficulty (1-5)'],
                            mechanics=row.get('Mechanics', 'Compound')
                )
                count += 1
                if count % 100 == 0: print(f"   Processed {count}...")
            except Exception as e:
                print(f"   ⚠️ Error on row {index}: {e}")

    print(f"✅ Success! Imported {count} exercises.")
    driver.close()

if __name__ == "__main__":
    import_csv()