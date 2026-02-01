"""
GitHub PR Review Agent using Open Source AI
Analyzes PRs and provides intelligent code reviews
"""

import os
import sys

# Check dependencies before importing rest of app (clear error if venv not activated)
def _check_deps():
    try:
        import github  # noqa: F401
        import ollama  # noqa: F401
        import fastapi  # noqa: F401
        import uvicorn  # noqa: F401
        import dotenv  # noqa: F401
    except ImportError as e:
        print("Missing dependency:", e.name or str(e), file=sys.stderr)
        print(
            "\nInstall dependencies first (use the project venv):\n"
            "  source venv/bin/activate\n"
            "  pip install -r requirements.txt\n\n"
            "Or run setup once: ./setup.sh\n"
            "Then start with: python pr_review_agent.py",
            file=sys.stderr,
        )
        sys.exit(1)


_check_deps()

import json
from typing import List, Dict, Optional
from datetime import datetime

from github import Github
import ollama
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
import uvicorn
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "your-secret-here")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "codellama:13b")
# Alternative models: "deepseek-coder:6.7b", "starcoder:7b", "wizardcoder:7b"

# Initialize GitHub client
github_client = Github(GITHUB_TOKEN)

# Initialize FastAPI app
app = FastAPI(title="GitHub PR Review Agent")


class PRReviewAgent:
    """AI-powered GitHub PR review agent"""
    
    def __init__(self, model_name: str = OLLAMA_MODEL):
        self.model_name = model_name
        self.max_diff_lines = 500  # Limit for large PRs
        
    def analyze_code_changes(self, diff: str, file_path: str) -> Dict:
        """
        Analyze code changes using AI model
        
        Args:
            diff: Git diff content
            file_path: Path to the changed file
            
        Returns:
            Dictionary with review comments and suggestions
        """
        
        # Prepare prompt for AI model
        prompt = self._create_review_prompt(diff, file_path)
        
        try:
            # Call Ollama API
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={
                    "temperature": 0.3,  # Lower = more focused
                    "top_p": 0.9,
                    "num_predict": 1000,  # Max tokens
                }
            )
            
            # Parse AI response
            review_text = response['response']
            
            # Extract structured feedback
            feedback = self._parse_ai_response(review_text)
            
            return {
                "file": file_path,
                "issues": feedback.get("issues", []),
                "suggestions": feedback.get("suggestions", []),
                "security_concerns": feedback.get("security", []),
                "overall_comment": feedback.get("summary", ""),
                "severity": self._calculate_severity(feedback)
            }
            
        except Exception as e:
            print(f"Error analyzing code: {str(e)}")
            return {
                "file": file_path,
                "issues": [],
                "error": str(e)
            }
    
    def _create_review_prompt(self, diff: str, file_path: str) -> str:
        """Create optimized prompt for code review"""
        
        file_ext = file_path.split('.')[-1]
        
        prompt = f"""You are an expert code reviewer. Analyze this code change and provide a structured review.

File: {file_path}
Language: {file_ext}

Code Changes:
```diff
{diff[:3000]}  # Limit diff size
```

Please analyze and provide:

1. BUGS: Any potential bugs or errors
2. SECURITY: Security vulnerabilities (SQL injection, XSS, secrets, etc.)
3. PERFORMANCE: Performance issues or inefficiencies
4. BEST_PRACTICES: Code quality and best practice violations
5. SUGGESTIONS: Improvement recommendations

Format your response as:

BUGS:
- [Line X] Issue description

SECURITY:
- [Line X] Security concern

PERFORMANCE:
- [Line X] Performance issue

BEST_PRACTICES:
- [Line X] Best practice violation

SUGGESTIONS:
- General improvement suggestions

SUMMARY:
Overall assessment (1-2 sentences)

Focus on actionable, specific feedback. Be concise."""

        return prompt
    
    def _parse_ai_response(self, response: str) -> Dict:
        """Parse structured feedback from AI response"""
        
        feedback = {
            "issues": [],
            "suggestions": [],
            "security": [],
            "summary": ""
        }
        
        # Simple parsing logic (can be enhanced with regex)
        lines = response.split('\n')
        current_section = None
        
        for line in lines:
            line = line.strip()
            
            if line.startswith("BUGS:"):
                current_section = "issues"
            elif line.startswith("SECURITY:"):
                current_section = "security"
            elif line.startswith("PERFORMANCE:") or line.startswith("BEST_PRACTICES:"):
                current_section = "issues"
            elif line.startswith("SUGGESTIONS:"):
                current_section = "suggestions"
            elif line.startswith("SUMMARY:"):
                current_section = "summary"
            elif line.startswith("-") and current_section:
                item = line[1:].strip()
                if current_section == "summary":
                    feedback["summary"] += item + " "
                else:
                    feedback[current_section].append(item)
        
        return feedback
    
    def _calculate_severity(self, feedback: Dict) -> str:
        """Calculate overall severity of issues"""
        
        security_count = len(feedback.get("security", []))
        issues_count = len(feedback.get("issues", []))
        
        if security_count > 0:
            return "high"
        elif issues_count > 3:
            return "medium"
        elif issues_count > 0:
            return "low"
        else:
            return "none"
    
    def review_pull_request(self, repo_name: str, pr_number: int) -> Dict:
        """
        Review a complete pull request
        
        Args:
            repo_name: Repository name (owner/repo)
            pr_number: PR number
            
        Returns:
            Review results with all file analyses
        """
        
        try:
            # Get repository and PR
            repo = github_client.get_repo(repo_name)
            pr = repo.get_pull(pr_number)
            
            print(f"Reviewing PR #{pr_number}: {pr.title}")
            
            # Get PR files
            files = pr.get_files()
            
            reviews = []
            
            for file in files:
                # Skip binary files, large files, etc.
                if self._should_skip_file(file):
                    continue
                
                print(f"  Analyzing: {file.filename}")
                
                # Get diff for this file
                diff = file.patch
                
                if not diff:
                    continue
                
                # Analyze with AI
                review = self.analyze_code_changes(diff, file.filename)
                
                if review.get("issues") or review.get("security"):
                    reviews.append(review)
            
            return {
                "pr_number": pr_number,
                "pr_title": pr.title,
                "reviews": reviews,
                "total_files_reviewed": len(reviews),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error reviewing PR: {str(e)}")
            return {"error": str(e)}
    
    def _should_skip_file(self, file) -> bool:
        """Determine if file should be skipped"""
        
        skip_extensions = {'.min.js', '.lock', '.svg', '.png', '.jpg', 
                          '.gif', '.pdf', '.zip', '.tar', '.gz'}
        skip_paths = {'node_modules/', 'vendor/', 'dist/', 'build/', 
                     'package-lock.json', 'yarn.lock'}
        
        # Check file extension
        if any(file.filename.endswith(ext) for ext in skip_extensions):
            return True
        
        # Check path
        if any(path in file.filename for path in skip_paths):
            return True
        
        # Check file size (skip large files)
        if file.changes > 500:
            print(f"  Skipping {file.filename} (too large: {file.changes} lines)")
            return True
        
        return False
    
    def post_review_comments(self, repo_name: str, pr_number: int, 
                            reviews: List[Dict]) -> bool:
        """
        Post review comments to GitHub PR
        
        Args:
            repo_name: Repository name
            pr_number: PR number
            reviews: List of review results
            
        Returns:
            Success status
        """
        
        try:
            repo = github_client.get_repo(repo_name)
            pr = repo.get_pull(pr_number)
            
            # Prepare review body
            review_body = self._format_review_comment(reviews)
            
            # Post as PR comment
            pr.create_issue_comment(review_body)
            
            print(f"✅ Posted review to PR #{pr_number}")
            return True
            
        except Exception as e:
            print(f"Error posting review: {str(e)}")
            return False
    
    def _format_review_comment(self, reviews: List[Dict]) -> str:
        """Format reviews into GitHub markdown comment"""
        
        comment = "## 🤖 AI Code Review\n\n"
        
        if not reviews:
            comment += "✅ No issues found! Code looks good.\n"
            return comment
        
        # Group by severity
        high_severity = [r for r in reviews if r.get("severity") == "high"]
        medium_severity = [r for r in reviews if r.get("severity") == "medium"]
        low_severity = [r for r in reviews if r.get("severity") == "low"]
        
        if high_severity:
            comment += "### 🚨 High Priority Issues\n\n"
            for review in high_severity:
                comment += self._format_file_review(review)
        
        if medium_severity:
            comment += "### ⚠️ Medium Priority Issues\n\n"
            for review in medium_severity:
                comment += self._format_file_review(review)
        
        if low_severity:
            comment += "### ℹ️ Suggestions\n\n"
            for review in low_severity:
                comment += self._format_file_review(review)
        
        comment += "\n---\n*Powered by open-source AI code reviewer*"
        
        return comment
    
    def _format_file_review(self, review: Dict) -> str:
        """Format single file review"""
        
        text = f"**File: `{review['file']}`**\n\n"
        
        if review.get("security"):
            text += "🔒 **Security Concerns:**\n"
            for concern in review["security"]:
                text += f"- {concern}\n"
            text += "\n"
        
        if review.get("issues"):
            text += "🐛 **Issues:**\n"
            for issue in review["issues"]:
                text += f"- {issue}\n"
            text += "\n"
        
        if review.get("suggestions"):
            text += "💡 **Suggestions:**\n"
            for suggestion in review["suggestions"]:
                text += f"- {suggestion}\n"
            text += "\n"
        
        return text


# Initialize agent
agent = PRReviewAgent()


@app.post("/webhook")
async def github_webhook(request: Request):
    """
    Handle GitHub webhook events
    Triggered when PR is opened/updated
    """
    
    # Verify webhook signature (important for security!)
    # signature = request.headers.get("X-Hub-Signature-256")
    # TODO: Implement signature verification
    
    try:
        payload = await request.json()
        
        # Check event type
        event_type = request.headers.get("X-GitHub-Event")
        
        if event_type == "pull_request":
            action = payload.get("action")
            
            # Trigger review on PR open or synchronize (new commits)
            if action in ["opened", "synchronize"]:
                pr_data = payload["pull_request"]
                repo_name = payload["repository"]["full_name"]
                pr_number = pr_data["number"]
                
                print(f"\n📬 Webhook received: PR #{pr_number} in {repo_name}")
                
                # Review PR
                results = agent.review_pull_request(repo_name, pr_number)
                
                # Post comments
                if results.get("reviews"):
                    agent.post_review_comments(
                        repo_name, 
                        pr_number, 
                        results["reviews"]
                    )
                
                return JSONResponse({"status": "success", "results": results})
        
        return JSONResponse({"status": "ignored"})
        
    except Exception as e:
        print(f"Webhook error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "model": OLLAMA_MODEL}


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "GitHub PR Review Agent",
        "status": "running",
        "model": OLLAMA_MODEL,
        "endpoints": {
            "webhook": "/webhook",
            "health": "/health"
        }
    }


if __name__ == "__main__":
    # Run server
    port = int(os.getenv("PORT", 8000))
    print(f"🚀 Starting PR Review Agent on port {port}")
    print(f"🤖 Using model: {OLLAMA_MODEL}")
    
    uvicorn.run(app, host="0.0.0.0", port=port)
