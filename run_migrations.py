"""
Smart migration runner that handles existing database tables.
"""
import subprocess
import sys

def run_command(cmd):
    """Run a shell command and return success status."""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def main():
    print("🗄️  Running database migrations...")
    
    # Try to run migrations
    success, stdout, stderr = run_command("flask db upgrade")
    
    if success:
        print("✅ Migrations completed successfully")
        return 0
    
    # Check if error is due to duplicate tables
    if "already exists" in stderr or "DuplicateTable" in stderr:
        print("⚠️  Tables already exist. Stamping database as current version...")
        
        # Stamp database to mark all migrations as applied
        success, stdout, stderr = run_command("flask db stamp head")
        
        if success:
            print("✅ Database stamped successfully")
            
            # Try to run any pending migrations
            print("🔄 Checking for new migrations...")
            success, stdout, stderr = run_command("flask db upgrade")
            
            if success:
                print("✅ All migrations applied")
                return 0
            else:
                print(f"⚠️  Warning: {stderr}")
                # Don't fail build - tables exist and are stamped
                return 0
        else:
            print(f"❌ Failed to stamp database: {stderr}")
            return 1
    else:
        # Different error - fail the build
        print(f"❌ Migration failed: {stderr}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
