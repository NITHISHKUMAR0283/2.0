#!/usr/bin/env python3
"""
🚀 FloatChat Ultimate Launcher
Quick launch script for the ultimate FloatChat system
Smart India Hackathon 2025 - Final Production Solution
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking system requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        return False
    else:
        print(f"✅ Python {sys.version.split()[0]}")
    
    # Check database
    db_path = Path("floatchat_indian_ocean_enhanced.db")
    if not db_path.exists():
        print("❌ Database not found. Please run: python enhanced_indian_ocean_setup.py")
        return False
    else:
        db_size_mb = db_path.stat().st_size / (1024 * 1024)
        print(f"✅ Database found ({db_size_mb:.1f} MB)")
    
    # Check required packages
    required_packages = [
        'streamlit', 'pandas', 'plotly', 'numpy', 'sqlite3', 'requests'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package}")
    
    if missing_packages:
        print(f"\n📦 Install missing packages: pip install {' '.join(missing_packages)}")
        return False
    
    return True

def setup_api_key():
    """Setup API key if not configured"""
    api_key = os.getenv('GROQ_API_KEY')
    
    if not api_key:
        print("\n🔑 Groq API Key Setup Required")
        print("1. Get free API key from: https://console.groq.com/")
        print("2. Set environment variable: export GROQ_API_KEY='your_key_here'")
        print("3. Or add to config.json file")
        
        # Check config.json
        try:
            import json
            if Path("config.json").exists():
                with open("config.json", 'r') as f:
                    config = json.load(f)
                    if config.get('groq_api_key'):
                        print("✅ API key found in config.json")
                        return True
        except:
            pass
        
        print("⚠️  Warning: Running without API key (limited functionality)")
        return False
    else:
        print(f"✅ API key configured")
        return True

def launch_ultimate():
    """Launch FloatChat Ultimate"""
    print("\n🌊 Launching FloatChat Ultimate...")
    print("=" * 50)
    print("🏆 Smart India Hackathon 2025 - Final Solution")
    print("🌊 AI-Powered ARGO Ocean Data Interface")
    print("🔬 Ministry of Earth Sciences (MoES) - INCOIS")
    print("=" * 50)
    
    try:
        # Launch Streamlit
        cmd = [sys.executable, "-m", "streamlit", "run", "floatchat_ultimate.py", "--server.port", "8501"]
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n👋 FloatChat Ultimate stopped")
    except Exception as e:
        print(f"❌ Launch error: {e}")

def main():
    """Main launcher function"""
    print("🚀 FloatChat Ultimate Launcher")
    print("=" * 40)
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Requirements not met. Please fix issues above.")
        return
    
    # Setup API key
    setup_api_key()
    
    # Launch application
    launch_ultimate()

if __name__ == "__main__":
    main()