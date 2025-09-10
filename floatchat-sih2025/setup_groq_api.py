#!/usr/bin/env python3
"""
Setup script for FloatChat with Groq API integration.
"""

import os
import subprocess
import sys

def install_dependencies():
    """Install required packages."""
    print("📦 Installing required packages...")
    
    packages = [
        "streamlit",
        "openai>=1.0.0",  # For Groq API
        "pandas",
        "plotly",
        "numpy",
        "faiss-cpu",
        "scikit-learn"
    ]
    
    for package in packages:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ {package} installed")
        except subprocess.CalledProcessError:
            print(f"❌ Failed to install {package}")

def setup_environment():
    """Setup environment variables."""
    print("\n🔑 Environment Setup")
    print("="*50)
    
    api_key = input("Enter your Groq API Key (from https://groq.com): ").strip()
    
    if not api_key:
        print("❌ No API key provided")
        return False
    
    # Option 1: Set environment variable for current session
    os.environ['GROQ_API_KEY'] = api_key
    print("✅ API key set for current session")
    
    # Option 2: Create .env file
    try:
        with open('.env', 'w') as f:
            f.write(f"GROQ_API_KEY={api_key}\n")
        print("✅ API key saved to .env file")
    except Exception as e:
        print(f"⚠️  Could not create .env file: {e}")
    
    return True

def test_setup():
    """Test the setup."""
    print("\n🧪 Testing Setup...")
    
    try:
        # Test imports
        print("Testing imports...")
        import streamlit
        from openai import AsyncOpenAI
        import pandas as pd
        import plotly.express as px
        print("✅ All imports successful")
        
        # Test API key
        api_key = os.getenv('GROQ_API_KEY')
        if api_key:
            print("✅ API key found")
        else:
            print("❌ API key not found")
            return False
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def main():
    """Main setup function."""
    print("🌊 FloatChat Setup with Groq AI")
    print("="*50)
    
    print("\nThis script will help you set up FloatChat with Groq AI integration.")
    print("You'll need:")
    print("1. A free Groq API key from https://groq.com")
    print("2. Python packages (will be installed automatically)")
    
    proceed = input("\nDo you want to proceed? (y/n): ").strip().lower()
    if proceed != 'y':
        print("Setup cancelled.")
        return
    
    # Step 1: Install dependencies
    install_dependencies()
    
    # Step 2: Setup environment
    if not setup_environment():
        return
    
    # Step 3: Test setup
    if not test_setup():
        print("\n❌ Setup test failed. Please check the errors above.")
        return
    
    print("\n🎉 Setup Complete!")
    print("\nNext steps:")
    print("1. Run: python simplified_rag_pipeline.py (to test the AI pipeline)")
    print("2. Run: streamlit run streamlit_with_groq.py (to start the web interface)")
    print("\nIf you encounter issues:")
    print("- Make sure your Groq API key is correct")
    print("- Check that the database file exists in the project directory")
    print("- Verify all packages are installed correctly")

if __name__ == "__main__":
    main()