"""
Clear Python cache files before deployment.
Run this during Render build to ensure no stale bytecode.
"""
import os
import shutil
from pathlib import Path

def clear_pycache():
    """Remove all __pycache__ directories and .pyc files."""
    removed_count = 0
    
    # Walk through all directories
    for root, dirs, files in os.walk('.'):
        # Remove __pycache__ directories
        if '__pycache__' in dirs:
            cache_path = os.path.join(root, '__pycache__')
            shutil.rmtree(cache_path)
            print(f"Removed: {cache_path}")
            removed_count += 1
        
        # Remove .pyc files
        for file in files:
            if file.endswith('.pyc') or file.endswith('.pyo'):
                file_path = os.path.join(root, file)
                os.remove(file_path)
                print(f"Removed: {file_path}")
                removed_count += 1
    
    print(f"\n✅ Cleared {removed_count} cached Python files")

if __name__ == '__main__':
    clear_cache()
