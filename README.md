# 🤖 GitHub PR Review Agent

An **AI-powered code review bot** that automatically reviews pull requests using open-source AI models. No API costs, runs 100% locally!

## ✨ Features

- ✅ **Automated PR Reviews** - Triggered on PR open/update
- 🔍 **Code Analysis** - Detects bugs, security issues, performance problems
- 💡 **Smart Suggestions** - Best practices and improvements
- 🔒 **Security Scanning** - SQL injection, XSS, exposed secrets
- 📝 **GitHub Integration** - Posts comments directly on PRs
- 🆓 **100% Open Source** - No API costs, runs locally
- 🚀 **Easy Deployment** - Docker support included

## 🛠️ Tech Stack

- **AI Model**: Ollama + CodeLlama (13B parameters)
- **GitHub API**: PyGithub
- **Web Framework**: FastAPI
- **Language**: Python 3.11+

## 📋 Prerequisites

- **Python 3.11 or 3.12** (3.14+ is not supported—pydantic-core/tree-sitter have no pre-built wheels yet)
- [Ollama](https://ollama.ai/) installed
- GitHub Personal Access Token
- Public URL for webhooks (ngrok or deployment)

## 🚀 Quick Start

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/pr-review-agent.git
cd pr-review-agent
```

### 2. Run Setup Script

```bash
chmod +x setup.sh
./setup.sh
```

This will:
- Create virtual environment
- Install dependencies
- Download AI model (CodeLlama)
- Create .env template

### 3. Configure Environment

Edit `.env` file:

```bash
GITHUB_TOKEN=ghp_your_token_here  # Get from https://github.com/settings/tokens
WEBHOOK_SECRET=your-secret-key
OLLAMA_MODEL=codellama:13b
PORT=8000
```

**GitHub Token Permissions Required:**
- `repo` (full control)

### 4. Start Server

```bash
# Option A: Use run script (recommended - uses venv automatically)
chmod +x run.sh
./run.sh

# Option B: Manual
source venv/bin/activate
python pr_review_agent.py
```

Server runs on `http://localhost:8000`

### 5. Get a public URL (so GitHub can reach your local app)

GitHub sends webhook events from **their servers** to **your app**. They cannot reach `http://localhost:8000` on your machine. You need a **public URL** that forwards to your local server.

**Use ngrok** (free tunnel):

1. Install: [ngrok.com/download](https://ngrok.com/download) (sign up for a free account if needed).
2. **Terminal 1:** Keep your app running (`python pr_review_agent.py`).
3. **Terminal 2:** Run:
   ```bash
   ngrok http 8000
   ```
4. ngrok shows a line like: `Forwarding  https://abc123.ngrok-free.app -> http://localhost:8000`
5. Your **public webhook URL** is: `https://abc123.ngrok-free.app/webhook`  
   (use your actual ngrok URL; the path must be `/webhook`).

### 6. Add the webhook in GitHub

In your GitHub repository:

1. Go to **Settings → Webhooks → Add webhook**
2. **Payload URL**: `https://YOUR-NGROK-URL/webhook` (e.g. `https://abc123.ngrok-free.app/webhook`)
3. **Content type**: `application/json`
4. **Secret**: same value as `WEBHOOK_SECRET` in your `.env`
5. **Events**: Select **Pull requests**
6. Click **Add webhook**

**Note:** With free ngrok, the URL changes each time you restart ngrok. Update the webhook URL in GitHub when it changes. Keep both the app and ngrok running while you want to receive PR events.

## 🧪 Testing

Test manually without webhook:

```bash
python test_review.py owner/repo PR_NUMBER

# Example:
python test_review.py facebook/react 12345
```

This will:
- Fetch PR details
- Analyze code changes
- Display review results
- Optionally post to GitHub

## 🐳 Docker Deployment

### Build and Run

```bash
# Build image
docker build -t pr-review-agent .

# Run container
docker run -d \
  -p 8000:8000 \
  -e GITHUB_TOKEN=your_token \
  -e WEBHOOK_SECRET=your_secret \
  --name pr-reviewer \
  pr-review-agent
```

### Using Docker Compose

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 📊 Supported Languages

The AI model understands:
- Python
- JavaScript/TypeScript
- Java
- C/C++
- Go
- Rust
- PHP
- Ruby
- And more...

## 🔧 Configuration Options

### AI Models

You can use different models by changing `OLLAMA_MODEL` in `.env`:

| Model | Size | Speed | Quality |
|-------|------|-------|---------|
| `codellama:7b` | 4GB | Fast | Good |
| `codellama:13b` | 7GB | Medium | Better ⭐ |
| `codellama:34b` | 20GB | Slow | Best |
| `deepseek-coder:6.7b` | 4GB | Fast | Good |
| `starcoder:7b` | 4GB | Fast | Good |

**Recommended**: `codellama:13b` (best balance)

### Custom Prompts

Edit the `_create_review_prompt()` method in `pr_review_agent.py` to customize review focus:

```python
def _create_review_prompt(self, diff: str, file_path: str) -> str:
    # Customize prompt here
    prompt = f"""Focus on:
    1. Security vulnerabilities
    2. Performance bottlenecks
    3. Code maintainability
    ...
    """
    return prompt
```

## 🔒 Security Best Practices

1. **Webhook Signature Verification**: Implement in production
2. **Token Permissions**: Use minimum required scope
3. **Rate Limiting**: Add to prevent abuse
4. **Secret Management**: Use environment variables, never commit `.env`

## 📈 Advanced Features

### Add Code Complexity Analysis

```python
# Install radon
pip install radon

# In analyze_code_changes():
from radon.complexity import cc_visit

complexity = cc_visit(code)
```

### Add Static Analysis

```python
# Install pylint
pip install pylint

# Run pylint checks
from pylint import epylint as lint
(stdout, stderr) = lint.py_run('file.py', return_std=True)
```

### Multi-Language Support

The agent automatically detects language from file extension and adjusts prompts accordingly.

## 🚧 Roadmap

- [ ] Line-specific comments (not just file-level)
- [ ] Custom rules configuration (YAML)
- [ ] Integration with CI/CD (GitHub Actions)
- [ ] Support for GitLab, Bitbucket
- [ ] Web dashboard for review history
- [ ] Fine-tuned model for specific codebases

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create feature branch
3. Make changes
4. Submit pull request

## 📝 License

MIT License - feel free to use in your projects!

## 🐛 Troubleshooting

### "Ollama not found"

Install Ollama:
```bash
curl https://ollama.ai/install.sh | sh
```

### "Model not found"

Pull the model:
```bash
ollama pull codellama:13b
```

### "GitHub token invalid"

1. Check token permissions (needs `repo`)
2. Regenerate token if expired
3. Update `.env` file

### "Webhook not triggering"

1. Check ngrok URL is correct
2. Verify webhook secret matches
3. Check GitHub webhook delivery logs

### "Failed building wheel for pydantic-core" / "Failed to build tree-sitter"

**Cause:** You're using **Python 3.14** (or another very new version). Many packages don't have pre-built wheels yet, so pip tries to build from source and fails.

**Fix:** Use Python 3.11 or 3.12. Install if needed (`brew install python@3.12` or from [python.org](https://www.python.org/downloads/)), then recreate the venv:

```bash
rm -rf venv
./setup.sh
```

If you don't have 3.11/3.12, install it first; `setup.sh` will pick it automatically.

### "No module named 'github'" (or other ModuleNotFoundError)

**Cause:** Dependencies are not installed—usually because the virtual environment wasn’t activated, or setup wasn’t run.

**Fix:**

```bash
# One-time setup (creates venv and installs everything)
./setup.sh

# Then always run with venv active, or use the run script:
source venv/bin/activate
python pr_review_agent.py
# Or: ./run.sh
```

## 💬 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/pr-review-agent/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/pr-review-agent/discussions)

## ⭐ Acknowledgments

- [Ollama](https://ollama.ai/) - Local AI runtime
- [CodeLlama](https://github.com/facebookresearch/codellama) - Meta's code model
- [PyGithub](https://github.com/PyGithub/PyGithub) - GitHub API wrapper

---

**Made with ❤️ using open-source AI**
