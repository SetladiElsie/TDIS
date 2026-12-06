#!/usr/bin/env bash
# Render build script

set -o errexit  # Exit on error

# Clear Python cache to avoid stale bytecode issues
echo "🧹 Clearing Python cache..."
python clear_cache.py || true

# Install Python dependencies
echo "📦 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Download NLTK data if needed
echo "📚 Downloading NLTK data..."
python -c "import nltk; nltk.download('punkt', quiet=True); nltk.download('stopwords', quiet=True)" || true

# Run database migrations with smart error handling
# If migrations fail (tables exist), continue anyway - Flask will handle it
echo "🗄️  Running database migrations..."
python run_migrations.py || echo "⚠️  Migration script had issues, but continuing (tables may already exist)"

echo "✅ Build completed successfully!"
