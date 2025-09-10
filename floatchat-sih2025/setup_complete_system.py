#!/usr/bin/env python3
"""
Complete FloatChat System Setup Script
Smart India Hackathon 2025

This script sets up the complete FloatChat system with one command.
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def print_banner():
    """Print setup banner."""
    print("=" * 70)
    print("    FloatChat - Complete System Setup")
    print("    Smart India Hackathon 2025")
    print("=" * 70)
    print()

def install_dependencies():
    """Install all required dependencies."""
    print("Installing dependencies...")
    
    dependencies = [
        "streamlit>=1.28.0",
        "openai>=1.0.0",
        "pandas>=1.3.0", 
        "plotly>=5.15.0",
        "numpy>=1.21.0",
        "faiss-cpu>=1.7.3",
        "scikit-learn>=1.0.0"
    ]
    
    for dep in dependencies:
        try:
            print(f"  Installing {dep}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep], 
                                stdout=subprocess.DEVNULL, 
                                stderr=subprocess.DEVNULL)
            print(f"  ✅ {dep} installed successfully")
        except subprocess.CalledProcessError:
            print(f"  ❌ Failed to install {dep}")
            return False
    
    print("📦 All dependencies installed successfully!")
    return True

def setup_environment():
    """Setup environment and configuration."""
    print("\n🔧 Setting up environment...")
    
    # Get Groq API key
    api_key = os.getenv('GROQ_API_KEY')
    
    if not api_key:
        print("🔑 Groq API Key Setup")
        print("Get your free API key from: https://console.groq.com")
        api_key = input("Enter your Groq API Key: ").strip()
        
        if api_key:
            # Set for current session
            os.environ['GROQ_API_KEY'] = api_key
            
            # Create .env file
            try:
                with open('.env', 'w') as f:
                    f.write(f"GROQ_API_KEY={api_key}\n")
                print("✅ API key saved to .env file")
            except Exception as e:
                print(f"⚠️  Could not create .env file: {e}")
        else:
            print("⚠️  No API key provided. AI features will be limited.")
    else:
        print("✅ Groq API key found in environment")
    
    # Create configuration file
    config = {
        "groq_api_key": api_key or "",
        "database_path": "floatchat_indian_ocean_enhanced.db",
        "cache_size": 1000,
        "max_query_results": 10000,
        "visualization_sample_size": 5000
    }
    
    try:
        with open('config.json', 'w') as f:
            json.dump(config, f, indent=2)
        print("✅ Configuration file created")
    except Exception as e:
        print(f"⚠️  Could not create config file: {e}")
    
    return True

def verify_database():
    """Verify database file exists."""
    print("\n🗄️  Verifying database...")
    
    db_paths = [
        "floatchat_indian_ocean_enhanced.db",
        os.path.join(os.getcwd(), "floatchat_indian_ocean_enhanced.db")
    ]
    
    for db_path in db_paths:
        if os.path.exists(db_path):
            print(f"✅ Database found: {db_path}")
            
            # Quick database test
            try:
                import sqlite3
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM measurements")
                count = cursor.fetchone()[0]
                conn.close()
                print(f"✅ Database verified: {count:,} measurements")
                return True
            except Exception as e:
                print(f"⚠️  Database test failed: {e}")
                return False
    
    print("❌ Database file not found!")
    print("Please ensure 'floatchat_indian_ocean_enhanced.db' is in the project directory")
    return False

def test_system():
    """Test system components."""
    print("\n🧪 Testing system components...")
    
    # Test imports
    try:
        import streamlit
        print("✅ Streamlit ready")
        
        import plotly
        print("✅ Plotly ready")
        
        import pandas
        print("✅ Pandas ready")
        
        from openai import AsyncOpenAI
        print("✅ OpenAI client ready")
        
        import faiss
        print("✅ FAISS ready")
        
    except ImportError as e:
        print(f"❌ Import test failed: {e}")
        return False
    
    # Test API key
    api_key = os.getenv('GROQ_API_KEY')
    if api_key:
        print("✅ API key configured")
    else:
        print("⚠️  API key not configured (AI features will be limited)")
    
    print("🧪 System tests completed!")
    return True

def launch_application():
    """Launch the FloatChat application."""
    print("\n🚀 Launching FloatChat...")
    print("\n" + "="*60)
    print("🎉 Setup Complete! FloatChat is starting...")
    print("="*60)
    print("📊 Access the application at: http://localhost:8501")
    print("🤖 AI features:", "✅ Enabled" if os.getenv('GROQ_API_KEY') else "⚠️  Limited")
    print("🗄️  Database:", "✅ Connected" if verify_database() else "❌ Not Found")
    print("="*60)
    print()
    
    try:
        # Launch Streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "floatchat_main.py",
            "--server.port=8501",
            "--server.headless=true",
            "--browser.gatherUsageStats=false"
        ])
    except KeyboardInterrupt:
        print("\n👋 FloatChat stopped by user")
    except Exception as e:
        print(f"❌ Failed to launch application: {e}")
        print("\nTry running manually:")
        print("streamlit run floatchat_main.py")

def main():
    """Main setup function."""
    print_banner()
    
    print("🎯 This script will set up the complete FloatChat system")
    print("📋 Steps: Install dependencies → Setup environment → Test system → Launch app")
    print()
    
    # Step 1: Install dependencies
    if not install_dependencies():
        print("❌ Dependency installation failed. Please check your internet connection.")
        sys.exit(1)
    
    # Step 2: Setup environment
    if not setup_environment():
        print("❌ Environment setup failed.")
        sys.exit(1)
    
    # Step 3: Verify database
    if not verify_database():
        print("❌ Database verification failed.")
        print("Please ensure the database file is in the project directory.")
        sys.exit(1)
    
    # Step 4: Test system
    if not test_system():
        print("❌ System tests failed.")
        sys.exit(1)
    
    # Step 5: Launch application
    print("\n🎉 All setup steps completed successfully!")
    print("🚀 Ready to launch FloatChat!")
    
    launch_choice = input("\nLaunch FloatChat now? (y/n): ").strip().lower()
    if launch_choice == 'y':
        launch_application()
    else:
        print("\n✅ Setup complete! To launch later, run:")
        print("   streamlit run floatchat_main.py")
        print("\n📚 Quick start commands:")
        print("   python floatchat_main.py              # Launch main app")
        print("   python comprehensive_tests.py         # Run full tests")
        print("   python run_tests.py quick            # Quick system check")

if __name__ == "__main__":
    main()