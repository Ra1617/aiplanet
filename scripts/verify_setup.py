"""Verify that all dependencies and setup are correct."""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def check_imports():
    """Check if all required packages are installed."""
    print("Checking imports...")
    
    required_packages = {
        "streamlit": "streamlit",
        "openai": "openai",
        "PIL": "pillow",
        "numpy": "numpy",
        "faiss": "faiss-cpu",
        "chromadb": "chromadb",
    }
    
    missing = []
    for module, package in required_packages.items():
        try:
            __import__(module)
            print(f"  [OK] {package}")
        except ImportError:
            print(f"  [X] {package} - MISSING")
            missing.append(package)
    
    # Optional packages
    optional_packages = {
        "pytesseract": "pytesseract (for OCR)",
        "easyocr": "easyocr (for OCR)",
        "whisper": "whisper (for ASR)",
    }
    
    print("\nOptional packages:")
    for module, package in optional_packages.items():
        try:
            __import__(module)
            print(f"  [OK] {package}")
        except ImportError:
            print(f"  [--] {package} - Not installed (optional)")
    
    return missing


def check_config():
    """Check configuration."""
    print("\nChecking configuration...")
    
    try:
        from utils.config import Config
        Config.validate()
        print("  [OK] Configuration valid")
        print(f"  [OK] OpenAI API Key: {'Set' if Config.OPENAI_API_KEY else 'NOT SET'}")
        return True
    except Exception as e:
        print(f"  ✗ Configuration error: {e}")
        return False


def check_directories():
    """Check required directories."""
    print("\nChecking directories...")
    
    dirs = ["knowledge_base", "data"]
    all_exist = True
    
    for dir_path in dirs:
        path = Path(dir_path)
        if path.exists():
            print(f"  [OK] {dir_path}/")
        else:
            print(f"  [X] {dir_path}/ - Missing (will be created)")
            path.mkdir(parents=True, exist_ok=True)
            all_exist = False
    
    return all_exist


def main():
    """Run all checks."""
    print("=" * 50)
    print("AI Math Mentor - Setup Verification")
    print("=" * 50)
    
    missing = check_imports()
    config_ok = check_config()
    dirs_ok = check_directories()
    
    print("\n" + "=" * 50)
    if missing:
        print("[FAIL] Setup incomplete")
        print(f"\nMissing packages: {', '.join(missing)}")
        print("Install with: pip install -r requirements.txt")
        return 1
    elif not config_ok:
        print("[FAIL] Configuration issue")
        print("Please set OPENAI_API_KEY in .env file")
        return 1
    else:
        print("[SUCCESS] Setup looks good!")
        print("\nYou can now run: streamlit run app.py")
        return 0


if __name__ == "__main__":
    sys.exit(main())

