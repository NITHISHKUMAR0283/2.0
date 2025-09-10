#!/usr/bin/env python3
"""
Simple test runner for FloatChat system validation.
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    """Run tests based on command line arguments."""
    print("🧪 FloatChat Test Runner")
    print("=" * 25)
    
    if len(sys.argv) > 1:
        test_type = sys.argv[1].lower()
    else:
        print("Usage: python run_tests.py [quick|full|component]")
        print("")
        print("Options:")
        print("  quick     - Quick system validation")
        print("  full      - Complete test suite")
        print("  component - Test individual components")
        print("")
        test_type = input("Choose test type (quick/full/component): ").lower()
    
    if test_type == "quick":
        print("\n⚡ Running quick validation...")
        subprocess.run([sys.executable, "comprehensive_tests.py", "--quick"])
    
    elif test_type == "full":
        print("\n🚀 Running full test suite...")
        subprocess.run([sys.executable, "comprehensive_tests.py"])
    
    elif test_type == "component":
        print("\n🔧 Component Tests:")
        print("1. Test Groq API")
        print("2. Test RAG Pipeline")  
        print("3. Test Visualizations")
        print("4. Test Database")
        print("5. Test All Components")
        
        choice = input("Choose component (1-5): ")
        
        if choice == "1":
            subprocess.run([sys.executable, "quick_groq_test.py"])
        elif choice == "2":
            subprocess.run([sys.executable, "simplified_rag_pipeline.py"])
        elif choice == "3":
            subprocess.run([sys.executable, "visualization_tools.py"])
        elif choice == "4":
            print("Testing database connection...")
            test_db()
        elif choice == "5":
            subprocess.run([sys.executable, "comprehensive_tests.py"])
        else:
            print("Invalid choice")
    
    else:
        print("Invalid test type. Use: quick, full, or component")

def test_db():
    """Simple database test."""
    try:
        import sqlite3
        
        db_paths = [
            "floatchat_indian_ocean_enhanced.db",
            os.path.join(os.getcwd(), "floatchat_indian_ocean_enhanced.db")
        ]
        
        db_path = None
        for path in db_paths:
            if os.path.exists(path):
                db_path = path
                break
        
        if not db_path:
            print("❌ Database file not found")
            return
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM measurements")
        measurements = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM profiles")
        profiles = cursor.fetchone()[0]
        
        conn.close()
        
        print(f"✅ Database connected successfully")
        print(f"   Measurements: {measurements:,}")
        print(f"   Profiles: {profiles:,}")
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")

if __name__ == "__main__":
    main()