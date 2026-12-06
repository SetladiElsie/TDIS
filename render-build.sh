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

# Run database migrations
echo "🗄️ Running database migrations..."
flask db upgrade || true

echo "✅ Build completed successfully!"
