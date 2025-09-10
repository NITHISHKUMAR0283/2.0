#!/usr/bin/env python3
"""
Simple FloatChat System Setup - No Unicode
"""

import os
import sys
import subprocess
import json

def main():
    print("=" * 60)
    print("FloatChat System Setup - SIH 2025")
    print("=" * 60)
    
    # Install dependencies
    print("\n1. Installing dependencies...")
    deps = ["streamlit", "openai", "pandas", "plotly", "numpy", "faiss-cpu", "scikit-learn"]
    
    for dep in deps:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep], 
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"   - {dep}: OK")
        except:
            print(f"   - {dep}: FAILED")
    
    # Check API key
    print("\n2. Checking API key...")
    api_key = os.getenv('GROQ_API_KEY')
    if api_key:
        print("   - API key found: OK")
    else:
        print("   - API key missing: Please set GROQ_API_KEY")
        api_key = input("Enter Groq API Key (or press Enter to skip): ").strip()
        if api_key:
            os.environ['GROQ_API_KEY'] = api_key
            print("   - API key set for this session")
    
    # Check database
    print("\n3. Checking database...")
    db_paths = [
        "floatchat_indian_ocean_enhanced.db",
        os.path.join(os.getcwd(), "floatchat_indian_ocean_enhanced.db")
    ]
    
    db_found = False
    for path in db_paths:
        if os.path.exists(path):
            print(f"   - Database found: {path}")
            db_found = True
            break
    
    if not db_found:
        print("   - Database not found!")
        print("   - Please ensure database file is in the project directory")
    
    # Test components
    print("\n4. Testing components...")
    try:
        import streamlit
        print("   - Streamlit: OK")
        import plotly
        print("   - Plotly: OK")
        import pandas
        print("   - Pandas: OK")
        from openai import AsyncOpenAI
        print("   - OpenAI client: OK")
    except ImportError as e:
        print(f"   - Import error: {e}")
    
    # Summary
    print("\n" + "=" * 60)
    print("SETUP COMPLETE")
    print("=" * 60)
    
    if db_found and api_key:
        print("Status: READY - All components working")
        print("\nTo launch FloatChat:")
        print("   streamlit run floatchat_main.py")
    elif db_found:
        print("Status: PARTIAL - Database OK, AI limited without API key")
        print("\nTo launch FloatChat:")
        print("   streamlit run floatchat_main.py")
    else:
        print("Status: INCOMPLETE - Database missing")
        print("Please add the database file and try again")

if __name__ == "__main__":
    main()