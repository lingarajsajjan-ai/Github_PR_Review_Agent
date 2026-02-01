#!/usr/bin/env python3
"""
CLI tool to test PR reviews manually
Usage: python test_review.py owner/repo PR_NUMBER
"""

import sys
import json
from pr_review_agent import PRReviewAgent
from dotenv import load_dotenv
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

load_dotenv()


def main():
    if len(sys.argv) < 3:
        print("Usage: python test_review.py OWNER/REPO PR_NUMBER")
        print("Example: python test_review.py octocat/Hello-World 1")
        sys.exit(1)
    
    repo_name = sys.argv[1]
    pr_number = int(sys.argv[2])
    
    print(f"🔍 Reviewing PR #{pr_number} in {repo_name}...")
    print()
    
    # Initialize agent
    agent = PRReviewAgent()
    
    # Review PR
    results = agent.review_pull_request(repo_name, pr_number)
    
    # Print results
    if results.get("error"):
        print(f"❌ Error: {results['error']}")
        sys.exit(1)
    
    print(f"✅ Reviewed {results['total_files_reviewed']} files")
    print()
    
    if not results.get("reviews"):
        print("✅ No issues found!")
        return
    
    # Print detailed results
    print("=" * 80)
    print("REVIEW RESULTS")
    print("=" * 80)
    
    for review in results["reviews"]:
        print(f"\n📄 File: {review['file']}")
        print(f"   Severity: {review.get('severity', 'unknown').upper()}")
        
        if review.get("security"):
            print("\n   🔒 Security Concerns:")
            for concern in review["security"]:
                print(f"      - {concern}")
        
        if review.get("issues"):
            print("\n   🐛 Issues:")
            for issue in review["issues"]:
                print(f"      - {issue}")
        
        if review.get("suggestions"):
            print("\n   💡 Suggestions:")
            for suggestion in review["suggestions"]:
                print(f"      - {suggestion}")
        
        if review.get("overall_comment"):
            print(f"\n   📝 Summary: {review['overall_comment']}")
        
        print()
    
    # Ask if should post to GitHub
    print("=" * 80)
    response = input("Post this review to GitHub? (y/n): ")
    
    if response.lower() == 'y':
        print("📤 Posting review to GitHub...")
        success = agent.post_review_comments(
            repo_name, 
            pr_number, 
            results["reviews"]
        )
        
        if success:
            print("✅ Review posted successfully!")
        else:
            print("❌ Failed to post review")
    else:
        print("ℹ️  Review not posted")
    
    # Save results to file
    output_file = f"review_pr_{pr_number}.json"
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n💾 Results saved to: {output_file}")


if __name__ == "__main__":
    main()
