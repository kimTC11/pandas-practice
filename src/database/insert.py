import psycopg2
from pathlib import Path

# Handle both direct execution and package import
try:
    from .config import load_config
except ImportError:
    from config import load_config

def create_tables():
    """Create e-commerce tables in the PostgreSQL database"""
    
    # Get the SQL schema file path
    project_root = Path(__file__).parent.parent.parent
    schema_file = project_root / 'sql' / 'schema.sql'
    
    try:
        # Read the schema file
        with open(schema_file, 'r') as f:
            schema_sql = f.read()
        
        # Load database config and connect
        config = load_config()
        with psycopg2.connect(**config) as conn:
            with conn.cursor() as cur:
                # Execute the entire schema file
                cur.execute(schema_sql)
                print("✅ All tables created successfully!")
                
                # Show created tables
                cur.execute("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema = 'public'
                    ORDER BY table_name
                """)
                tables = cur.fetchall()
                print(f"\n📋 Created {len(tables)} tables:")
                for table in tables:
                    print(f"   - {table[0]}")
                    
    except FileNotFoundError:
        print(f"❌ Schema file not found: {schema_file}")
        print("   Make sure sql/schema.sql exists in the project root")
    except (psycopg2.DatabaseError, Exception) as error:
        print(f"❌ Error creating tables: {error}")

if __name__ == '__main__':
    create_tables()