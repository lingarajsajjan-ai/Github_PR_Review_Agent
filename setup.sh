#!/bin/bash

# GitHub PR Review Agent - Setup Script

echo "🚀 Setting up GitHub PR Review Agent..."

# Prefer Python 3.12 or 3.11 (3.14+ lacks pre-built wheels for pydantic-core, tree-sitter)
PYTHON=""
for cmd in python3.12 python3.11 python3; do
    if command -v "$cmd" &> /dev/null; then
        ver=$("$cmd" -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>/dev/null)
        if [ -n "$ver" ]; then
            major=$(echo "$ver" | cut -d. -f1)
            minor=$(echo "$ver" | cut -d. -f2)
            if [ "$major" -eq 3 ] && [ "$minor" -lt 14 ]; then
                PYTHON="$cmd"
                break
            fi
        fi
    fi
done

if [ -z "$PYTHON" ]; then
    echo "❌ Need Python 3.11 or 3.12 (Python 3.14+ is not supported yet - no wheels for pydantic-core/tree-sitter)."
    echo "   Install Python 3.12: https://www.python.org/downloads/ or: brew install python@3.12"
    echo "   Then run: python3.12 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

echo "✅ Using: $($PYTHON --version)"

# Create virtual environment
echo "📦 Creating virtual environment..."
"$PYTHON" -m venv venv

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
