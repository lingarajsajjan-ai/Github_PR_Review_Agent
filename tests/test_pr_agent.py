"""
Test suite for PR Review Agent
Run with: pytest tests/
"""

import sys
from pathlib import Path

# Add project root so "pr_review_agent" is importable (CI and local)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from unittest.mock import Mock, patch
from pr_review_agent import PRReviewAgent


class TestPRReviewAgent:
    
    @pytest.fixture
    def agent(self):
        """Create test agent instance"""
        return PRReviewAgent()
    
    def test_should_skip_file_binary(self, agent):
        """Test skipping binary files"""
        file = Mock()
        file.filename = "image.png"
        file.changes = 10
        
        assert agent._should_skip_file(file) == True
    
    def test_should_skip_file_large(self, agent):
        """Test skipping large files"""
        file = Mock()
        file.filename = "large.py"
        file.changes = 1000
        
        assert agent._should_skip_file(file) == True
    
    def test_should_not_skip_normal_file(self, agent):
        """Test not skipping normal Python files"""
        file = Mock()
        file.filename = "app.py"
        file.changes = 50
        
        assert agent._should_skip_file(file) == False
    
    def test_calculate_severity_high(self, agent):
        """Test severity calculation with security issues"""
        feedback = {
            "security": ["SQL injection", "XSS vulnerability"],
            "issues": ["Bug 1"],
            "suggestions": []
        }
        
        severity = agent._calculate_severity(feedback)
        assert severity == "high"
    
    def test_calculate_severity_medium(self, agent):
        """Test severity calculation with multiple issues"""
        feedback = {
            "security": [],
            "issues": ["Bug 1", "Bug 2", "Bug 3", "Bug 4"],
            "suggestions": []
        }
        
        severity = agent._calculate_severity(feedback)
        assert severity == "medium"
    
    def test_calculate_severity_none(self, agent):
        """Test severity calculation with no issues"""
        feedback = {
            "security": [],
            "issues": [],
            "suggestions": ["Good practice"]
        }
        
        severity = agent._calculate_severity(feedback)
        assert severity == "none"
    
    def test_parse_ai_response(self, agent):
        """Test parsing AI response"""
        response = """
BUGS:
- [Line 10] Potential null pointer
- [Line 15] Undefined variable

SECURITY:
- [Line 5] SQL injection vulnerability

SUGGESTIONS:
- Use parameterized queries
- Add input validation

SUMMARY:
Code has critical security issues that need immediate attention.
        """
        
        feedback = agent._parse_ai_response(response)
        
        assert len(feedback["issues"]) == 2
        assert len(feedback["security"]) == 1
        assert len(feedback["suggestions"]) == 2
        assert "security issues" in feedback["summary"]
    
    def test_format_review_comment_no_issues(self, agent):
        """Test formatting review with no issues"""
        reviews = []
        comment = agent._format_review_comment(reviews)
        
        assert "No issues found" in comment
    
    def test_format_review_comment_with_issues(self, agent):
        """Test formatting review with issues"""
        reviews = [{
            "file": "app.py",
            "severity": "high",
            "security": ["SQL injection"],
            "issues": ["Bug 1"],
            "suggestions": ["Fix this"]
        }]
        
        comment = agent._format_review_comment(reviews)
        
        assert "app.py" in comment
        assert "SQL injection" in comment
        assert "High Priority" in comment
    
    @patch('pr_review_agent.ollama.generate')
    def test_analyze_code_changes(self, mock_generate, agent):
        """Test code analysis with mocked AI"""
        mock_generate.return_value = {
            'response': '''
BUGS:
- [Line 5] Potential bug

SECURITY:
- [Line 10] Security issue

SUMMARY:
Needs improvement
            '''
        }
        
        diff = "+def test(): pass"
        result = agent.analyze_code_changes(diff, "test.py")
        
        assert result["file"] == "test.py"
        assert len(result["issues"]) > 0
        assert len(result["security"]) > 0


# Integration tests (require real GitHub token)
class TestGitHubIntegration:
    
    @pytest.mark.skip(reason="Requires GitHub token")
    def test_fetch_pr_files(self):
        """Test fetching PR files from GitHub"""
        agent = PRReviewAgent()
        # Add real test with test repo
        pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
