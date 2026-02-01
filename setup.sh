#!/bin/bash

# GitHub PR Review Agent - Setup Script

echo "🚀 Setting up GitHub PR Review Agent..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+"
    exit 1
fi

echo "✅ Python found: $(python3 --version)"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo ""
    echo "⚠️  Ollama is not installed!"
    echo "Please install Ollama from: https://ollama.ai/"
    echo ""
    echo "Installation commands:"
    echo "  macOS/Linux: curl https://ollama.ai/install.sh | sh"
    echo "  Or visit: https://ollama.ai/download"
    echo ""
else
    echo "✅ Ollama found: $(ollama --version)"
    
    # Pull recommended model
    echo "📥 Pulling CodeLlama model (this may take a while)..."
    ollama pull codellama:13b
    
    echo "✅ Model ready!"
fi

# Create .env file if not exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo ""
    echo "⚠️  Please edit .env file and add your GITHUB_TOKEN"
    echo "   Get token from: https://github.com/settings/tokens"
    echo ""
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your GitHub token"
echo "2. Run: python pr_review_agent.py"
echo "3. Expose server with ngrok: ngrok http 8000"
echo "4. Add webhook URL to your GitHub repo"
echo ""
