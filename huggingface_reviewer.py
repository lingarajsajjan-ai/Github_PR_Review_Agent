"""
Alternative PR Review Agent using HuggingFace Transformers
Use this if you prefer HuggingFace over Ollama
"""

from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
from typing import Dict


class HuggingFacePRReviewer:
    """
    PR Review Agent using HuggingFace models
    Uses StarCoder or CodeLlama from HuggingFace Hub
    """
    
    def __init__(self, model_name: str = "bigcode/starcoder"):
        """
        Initialize HuggingFace model
        
        Alternative models:
        - "bigcode/starcoder" (15B - good for code)
        - "codellama/CodeLlama-7b-hf" (7B - fast)
        - "Salesforce/codegen-350M-mono" (350M - very fast)
        """
        
        print(f"Loading model: {model_name}...")
        
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float16,
            device_map="auto",
            low_cpu_mem_usage=True
        )
        
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Model loaded on: {self.device}")
    
    def analyze_code(self, diff: str, file_path: str) -> Dict:
        """Analyze code changes using HuggingFace model"""
        
        # Create prompt
        prompt = f"""Review this code change and identify issues:

File: {file_path}

Changes:
{diff[:2000]}

Review:
"""
        
        # Tokenize
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
        
        # Generate
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=500,
                temperature=0.3,
                top_p=0.9,
                do_sample=True
            )
        
        # Decode
        review = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract only the generated part (after prompt)
        review = review[len(prompt):].strip()
        
        return {
            "file": file_path,
            "review": review,
            "model": "huggingface"
        }


# Example usage
if __name__ == "__main__":
    # Test with sample diff
    sample_diff = """
+def process_user_input(input):
+    query = "SELECT * FROM users WHERE name = '" + input + "'"
+    return db.execute(query)
    """
    
    reviewer = HuggingFacePRReviewer()
    result = reviewer.analyze_code(sample_diff, "app.py")
    
    print("Review:")
    print(result["review"])
