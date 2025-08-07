#!/usr/bin/env python3
"""
Verification script to check if the Arisyn project is set up correctly.
"""

import sys
import os

def verify_imports():
    """Verify all necessary imports work."""
    try:
        from backend.audio_processor import apply_fx_effects, validate_audio_file
        from api.route import app
        print("✅ All imports successful!")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def verify_structure():
    """Verify project structure is correct."""
    required_dirs = [
        "api",
        "backend", 
        "models/fx_presets",
        "tests"
    ]
    
    required_files = [
        "main.py",
        "requirements.txt",
        "README.md",
        "api/route.py",
        "backend/audio_processor.py",
        "tests/test_audio_processor.py"
    ]
    
    print("\n📁 Verifying project structure...")
    
    all_good = True
    
    # Check directories
    for dir_path in required_dirs:
        if os.path.exists(dir_path):
            print(f"  ✅ {dir_path}/")
        else:
            print(f"  ❌ Missing: {dir_path}/")
            all_good = False
    
    # Check files
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ Missing: {file_path}")
            all_good = False
    
    return all_good

def display_presets():
    """Display available FX presets."""
    print("\n🎵 Available FX Presets:")
    presets = [
        "default - Light enhancement with gentle compression",
        "professional - Multi-stage professional processing",
        "vocal_enhancer - Vocal-focused enhancement",
        "warm_tube - Warm tube saturation",
        "crystal_clear - Crystal clear with de-essing",
        "vintage_vibe - Vintage-style processing"
    ]
    for preset in presets:
        print(f"  • {preset}")

def display_tree():
    """Display project tree structure."""
    print("\n📂 Project Tree:")
    for root, dirs, files in os.walk("."):
        # Skip hidden directories and __pycache__
        dirs[:] = [d for d in dirs if not d.startswith('.') and d != '__pycache__']
        
        level = root.replace(".", "", 1).count(os.sep)
        indent = "  " * level
        print(f"{indent}{os.path.basename(root)}/")
        
        subindent = "  " * (level + 1)
        for file in files:
            if not file.startswith('.') and not file.endswith('.pyc'):
                print(f"{subindent}{file}")

def main():
    """Main verification function."""
    print("=" * 50)
    print("🚀 ARISYN PROJECT VERIFICATION")
    print("=" * 50)
    
    # Verify imports
    imports_ok = verify_imports()
    
    # Verify structure
    structure_ok = verify_structure()
    
    # Display presets
    display_presets()
    
    # Display tree
    display_tree()
    
    # Final status
    print("\n" + "=" * 50)
    if imports_ok and structure_ok:
        print("✅ PROJECT SETUP COMPLETE AND VERIFIED!")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Run the server: python main.py")
        print("3. Visit API docs: http://localhost:8000/docs")
    else:
        print("⚠️  PROJECT SETUP INCOMPLETE")
        print("Please fix the issues above before proceeding.")
    print("=" * 50)

if __name__ == "__main__":
    main()
