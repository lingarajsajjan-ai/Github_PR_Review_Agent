# Sample bad code for testing the PR Review Agent

These Python files contain **intentional** security issues, style violations, and poor practices so you can verify the PR review agent catches them.

## Files

| File | Issues |
|------|--------|
| **unsafe_api.py** | SQL injection, hardcoded secrets, `eval()` on user input, shell injection, wrong naming (camelCase), missing validation |
| **messy_utils.py** | Spacing/syntax (PEP 8), long lines, missing docstrings, wildcard import, `import` not at top, `ZeroDivisionError`/`AttributeError` risks, trailing whitespace, unused variables |
| **weak_auth.py** | Weak hashing (MD5), no salt, timing attack risk, XSS, unsafe `pickle`, mutable default argument, bare `except` |

## How to test the review agent

### Option 1: Create a test PR

1. Create a new branch and add/copy these files (or make a small commit that introduces bad code).
2. Open a PR against `main`.
3. Ensure your webhook is set up and the agent is running (with ngrok if local).
4. The agent should comment on the PR with review findings.

### Option 2: Use the CLI (no webhook)

From the project root with `.env` configured:

```bash
source venv/bin/activate
# Replace with your repo and a PR number that includes these files (or any PR)
python test_review.py owner/repo PR_NUMBER
```

### Option 3: One-file quick test

Create a single bad file in your repo, push a branch, open a PR, and check the agent’s review comments.

## What the agent should flag (examples)

- **Security:** SQL injection, `eval()`, shell injection, hardcoded secrets, weak crypto (MD5), XSS, unsafe `pickle`, mutable default args.
- **Style:** Naming (snake_case), line length, imports at top, no wildcard import, docstrings, spacing.
- **Robustness:** Missing validation, possible `ZeroDivisionError`/`AttributeError`/`KeyError`, bare `except`.
