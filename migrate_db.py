"""Standalone script to migrate database schema."""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text, create_engine


def migrate():
    """Add age and sex columns to users table."""
    # Check multiple possible database locations
    possible_paths = [
        os.path.join(os.getcwd(), "piyuuu.sqlite3"),
        os.path.join(os.path.expanduser("~"), "piyuuu.sqlite3"),
        os.path.join(".", "piyuuu.sqlite3"),
        os.path.join(os.environ.get("PIYUUU_DB_DIR", "."), "piyuuu.sqlite3"),
    ]
    
    # Find all existing databases
    found_databases = []
    for path in possible_paths:
        abs_path = os.path.abspath(path)
        if os.path.exists(abs_path) and abs_path not in found_databases:
            found_databases.append(abs_path)
    
    if not found_databases:
        print("Database not found. It will be created with the correct schema on next run.")
        return
    
    # Migrate all found databases
    for db_path in found_databases:
        print(f"\nMigrating database at: {db_path}")
        db_url = f"sqlite:///{db_path}"
        engine = create_engine(db_url)
        
        try:
            with engine.begin() as conn:
                # Check if age column exists
                try:
                    result = conn.execute(text(
                        "SELECT COUNT(*) FROM pragma_table_info('users') WHERE name='age'"
                    ))
                    age_exists = result.scalar() > 0
                except Exception:
                    age_exists = False
                
                # Check if sex column exists
                try:
                    result = conn.execute(text(
                        "SELECT COUNT(*) FROM pragma_table_info('users') WHERE name='sex'"
                    ))
                    sex_exists = result.scalar() > 0
                except Exception:
                    sex_exists = False
                
                if age_exists and sex_exists:
                    print("[OK] Database already has age and sex columns")
                    continue
                
                # Add age column if missing
                if not age_exists:
                    conn.execute(text("ALTER TABLE users ADD COLUMN age INTEGER"))
                    print("[OK] Added 'age' column to users table")
                
                # Add sex column if missing
                if not sex_exists:
                    conn.execute(text("ALTER TABLE users ADD COLUMN sex VARCHAR(20)"))
                    print("[OK] Added 'sex' column to users table")
                
                print(f"[OK] Migration completed successfully for {db_path}!")
            
        except Exception as e:
            print(f"[ERROR] Migration error for {db_path}: {e}")
            print("\nTry closing Streamlit app and running this script again.")


if __name__ == "__main__":
    migrate()

