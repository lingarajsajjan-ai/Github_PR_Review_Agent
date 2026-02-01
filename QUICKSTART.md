# 🚀 QUICK START GUIDE - GitHub PR Review Agent

## What You're Getting

A complete, production-ready AI code review bot that:
- ✅ Automatically reviews PRs when opened/updated
- ✅ Detects bugs, security issues, performance problems
- ✅ Posts comments directly on GitHub PRs
- ✅ 100% open source, no API costs
- ✅ Runs locally with Ollama + CodeLlama

## 📦 Project Structure

```
pr-review-agent/
├── pr_review_agent.py       # Main agent (FastAPI server)
├── huggingface_reviewer.py  # Alternative using HuggingFace
├── test_review.py            # CLI testing tool
├── requirements.txt          # Python dependencies
├── setup.sh                  # Automated setup script
├── Dockerfile                # Container image
├── docker-compose.yml        # Docker orchestration
├── .env.example              # Environment template
├── README.md                 # Full documentation
├── tests/                    # Test suite
│   └── test_pr_agent.py
└── .github/workflows/        # CI/CD
    └── deploy.yml
```

## ⚡ 5-Minute Setup

### Method 1: Local Setup (Recommended for Development)

```bash
# 1. Install Ollama
curl https://ollama.ai/install.sh | sh

# 2. Clone or extract files
cd pr-review-agent

# 3. Run setup
chmod +x setup.sh
./setup.sh

# 4. Edit .env file
cp .env.example .env
# Add your GitHub token from: https://github.com/settings/tokens

# 5. Start server
source venv/bin/activate
python pr_review_agent.py
```

### Method 2: Docker (Recommended for Production)

```bash
# 1. Build and run
docker-compose up -d

# 2. Check logs
docker-compose logs -f pr-review-agent
```

## 🔑 Get GitHub Token

1. Go to: https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Select scope: `repo` (full control)
4. Copy token and add to `.env` file

## 🌐 Expose Your Server

### Option A: ngrok (Quick Testing)

```bash
# Install ngrok: https://ngrok.com/download
ngrok http 8000

# Copy the HTTPS URL (e.g., https://abc123.ngrok-free.app)
```

### Option B: Deploy to Cloud (Production)

**Railway.app (Free tier):**
```bash
# Install Railway CLI
npm i -g @railway/cli

# Login and deploy
railway login
railway up
```

**Render.com (Free tier):**
1. Connect GitHub repo
2. Select "Web Service"
3. Build command: `pip install -r requirements.txt`
4. Start command: `python pr_review_agent.py`

## 🪝 Setup GitHub Webhook

1. Go to your repo: `https://github.com/OWNER/REPO/settings/hooks`
2. Click "Add webhook"
3. **Payload URL**: `https://your-url.com/webhook`
4. **Content type**: `application/json`
5. **Secret**: Copy from your `.env` (WEBHOOK_SECRET)
6. **Events**: Select "Pull requests"
7. Click "Add webhook"

## ✅ Test It!

### Manual Test (No Webhook)

```bash
python test_review.py owner/repo PR_NUMBER

# Example:
python test_review.py facebook/react 12345
```

### Create Test PR

1. Create a new branch
2. Add a file with intentional issues:

```python
# test.py
def unsafe_query(user_input):
    # SQL injection vulnerability!
    query = "SELECT * FROM users WHERE name = '" + user_input + "'"
    return execute(query)
```

3. Open PR
4. Bot should comment within 30 seconds!

## 🎯 Expected Output

The bot will post a comment like:

```markdown
## 🤖 AI Code Review

### 🚨 High Priority Issues

**File: `test.py`**

🔒 **Security Concerns:**
- [Line 3] SQL injection vulnerability detected. User input is concatenated directly into SQL query.

💡 **Suggestions:**
- Use parameterized queries or ORM instead
- Validate and sanitize all user inputs
- Consider using SQLAlchemy or similar

---
*Powered by open-source AI code reviewer*
```

## 🔧 Configuration

### Change AI Model

Edit `.env`:
```bash
# Faster but less accurate
OLLAMA_MODEL=codellama:7b

# Best balance (recommended)
OLLAMA_MODEL=codellama:13b

# Slower but most accurate
OLLAMA_MODEL=codellama:34b
```

### Customize Review Focus

Edit `pr_review_agent.py`, find `_create_review_prompt()`:

```python
def _create_review_prompt(self, diff: str, file_path: str) -> str:
    prompt = f"""You are a senior engineer. Focus ONLY on:
    
    1. Critical bugs that will cause crashes
    2. Security vulnerabilities (top priority)
    3. Performance bottlenecks
    
    Skip: Style issues, minor refactoring suggestions
    
    {diff}
    """
    return prompt
```

## 🐛 Troubleshooting

### "Module 'ollama' not found"
```bash
pip install ollama
```

### "Ollama server not running"
```bash
ollama serve
```

### "GitHub token invalid"
- Regenerate token with `repo` scope
- Update `.env` file
- Restart server

### "Webhook not triggering"
- Check ngrok URL hasn't expired
- Verify webhook secret matches
- Check GitHub webhook delivery logs

## 📊 Performance Tips

### Speed Up Reviews

1. **Use smaller model**: `codellama:7b` instead of `13b`
2. **Limit file size**: Already limited to 500 lines
3. **Skip node_modules**: Already implemented
4. **Run on GPU**: Ollama automatically uses GPU if available

### Reduce False Positives

1. **Lower temperature**: Set to 0.1-0.2 in `analyze_code_changes()`
2. **More specific prompts**: Edit `_create_review_prompt()`
3. **Add context**: Include project-specific rules

## 🚀 Next Steps

1. **Add to Multiple Repos**: Repeat webhook setup for each repo
2. **Create Custom Rules**: Edit prompts for your team's needs
3. **Monitor Performance**: Check review accuracy and adjust
4. **Deploy to Production**: Use Railway/Render for always-on service
5. **Add Notifications**: Integrate with Slack/Discord

## 🔐 Security Notes

- **Never commit `.env` file** (add to .gitignore)
- **Use webhook secrets** (verify signatures in production)
- **Limit token scope** (only `repo` permission needed)
- **Run behind firewall** (if handling sensitive code)

## 📚 Advanced Features

### Add Line-Specific Comments

Currently posts file-level comments. To add line-specific:

```python
# In post_review_comments()
pr.create_review_comment(
    body="Bug found here",
    commit=pr.get_commits()[0],
    path="file.py",
    line=10
)
```

### Integrate with CI/CD

Add to `.github/workflows/pr-review.yml`:

```yaml
name: AI Review
on: [pull_request]
jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run AI Review
        run: python test_review.py ${{ github.repository }} ${{ github.event.pull_request.number }}
```

## 💡 Tips & Tricks

1. **Test locally first** before deploying
2. **Start with small repos** to tune prompts
3. **Combine with human review** (AI assists, doesn't replace)
4. **Review the reviews** (check for false positives)
5. **Update model regularly** (`ollama pull codellama:13b`)

## 🎓 Learn More

- **Ollama Models**: https://ollama.ai/library
- **GitHub API**: https://docs.github.com/en/rest
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Code Analysis**: Learn about AST, static analysis

## ❓ FAQ

**Q: Does this cost money?**
A: No! 100% open source, runs locally.

**Q: How fast is it?**
A: ~10-30 seconds per PR (depends on model size and code length)

**Q: Can I use OpenAI instead?**
A: Yes! Replace Ollama calls with OpenAI API. But costs ~$0.01-0.10 per review.

**Q: Is it accurate?**
A: 70-80% accuracy for catching real issues. Tune prompts to improve.

**Q: Can multiple repos use one instance?**
A: Yes! Add webhooks from multiple repos to same server.

## 🏆 Success Checklist

- [ ] Ollama installed and model downloaded
- [ ] GitHub token created with `repo` scope
- [ ] `.env` file configured
- [ ] Server running (locally or deployed)
- [ ] ngrok/public URL obtained
- [ ] GitHub webhook added
- [ ] Test PR created and reviewed
- [ ] Bot posted comment successfully

## 🎉 You're Done!

Your AI code review bot is now live! It will automatically review all new PRs in your repository.

---

**Questions?** Check the main README.md or open an issue!

**Star the repo** if this helped you! ⭐
