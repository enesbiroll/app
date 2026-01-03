# ====================================================
# DATABASE MIGRATION SCRIPT
# ====================================================
import os
import sys
import time
import pymysql as MySQLdb
from pathlib import Path

def wait_for_mysql(host, port, user, password, database, max_attempts=30):
    """Wait for MySQL to be ready"""
    print(f"Waiting for MySQL at {host}:{port}...")
    
    for attempt in range(max_attempts):
        try:
            conn = MySQLdb.connect(
                host=host,
                port=int(port),
                user=user,
                passwd=password,
                database=database
            )
            conn.close()
            print("✓ MySQL is ready!")
            return True
        except Exception as e:
            if attempt < max_attempts - 1:
                print(f"  Attempt {attempt + 1}/{max_attempts} - waiting...")
                time.sleep(2)
            else:
                print(f"✗ Failed to connect to MySQL: {e}")
                return False
    return False

def run_migrations():
    """Run database migrations"""
    # Get database credentials from environment
    host = os.environ.get('MYSQL_HOST', 'localhost')
    port = int(os.environ.get('MYSQL_PORT', 3306))
    user = os.environ.get('MYSQL_USER', 'root')
    password = os.environ.get('MYSQL_PASSWORD', '')
    database = os.environ.get('MYSQL_DATABASE', 'hotspot_db')
    
    # Wait for MySQL to be ready
    if not wait_for_mysql(host, port, user, password, database):
        print("Failed to connect to MySQL. Exiting.")
        sys.exit(1)
    
    print("\n" + "="*50)
    print("RUNNING DATABASE MIGRATIONS")
    print("="*50 + "\n")
    
    try:
        # Connect to database
        conn = MySQLdb.connect(
            host=host,
            port=port,
            user=user,
            passwd=password,
            database=database
        )
        cursor = conn.cursor()
        
        # Check if migrations have already been run
        cursor.execute("""
            SELECT COUNT(*) FROM information_schema.tables 
            WHERE table_schema = %s AND table_name = 'companies'
        """, (database,))
        
        result = cursor.fetchone()
        if result[0] > 0:
            print("✓ Database already initialized. Skipping migrations.")
        else:
            print("Running migrations...")
            
            # Read and execute migration file
            migration_file = Path('/migrations/01-schema.sql')
            if not migration_file.exists():
                # Fallback to local path for development
                migration_file = Path(__file__).parent.parent / 'database' / 'init' / '01-schema.sql'
            
            if migration_file.exists():
                with open(migration_file, 'r') as f:
                    sql = f.read()
                
                # Execute SQL statements
                for statement in sql.split(';'):
                    if statement.strip():
                        try:
                            cursor.execute(statement)
                        except Exception as e:
                            print(f"Warning: {e}")
                
                conn.commit()
                print("✓ Migrations completed successfully!")
            else:
                print(f"✗ Migration file not found: {migration_file}")
        
        cursor.close()
        conn.close()
        
        print("\n" + "="*50)
        print("DATABASE READY")
        print("="*50 + "\n")
        
    except Exception as e:
        print(f"✗ Migration failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_migrations()