"""
Sample/test PDF translation script.
Demonstrates pipeline usage without CLI.
"""

from src.orchestrator import TranslationAgentOrchestrator
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    # Example usage
    orchestrator = TranslationAgentOrchestrator(output_dir="./output")
    
    # You would use this with an actual PDF file
    pdf_path = "sample.pdf"  # Replace with actual PDF path
    
    print("To use this script:")
    print(f"1. Place a PDF file at '{pdf_path}'")
    print("2. Set ANTHROPIC_API_KEY environment variable")
    print("3. Run: python sample_usage.py")
    print("\nFor CLI usage instead, use:")
    print("  python cli.py translate path/to/paper.pdf -o output -f txt")
