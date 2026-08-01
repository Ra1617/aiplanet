"""Initialize the knowledge base."""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from rag.knowledge_base import KnowledgeBase
import json


def main():
    """Initialize knowledge base."""
    print("Initializing knowledge base...")
    
    kb = KnowledgeBase()
    chunks = kb.load_chunks()
    
    print(f"Loaded {len(chunks)} knowledge chunks")
    
    # Display categories
    categories = {}
    for chunk in chunks:
        cat = chunk.get("category", "unknown")
        categories[cat] = categories.get(cat, 0) + 1
    
    print("\nChunks by category:")
    for cat, count in categories.items():
        print(f"  {cat}: {count}")
    
    print("\n✅ Knowledge base initialized successfully!")


if __name__ == "__main__":
    main()

