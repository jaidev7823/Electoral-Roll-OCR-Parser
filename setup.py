#!/usr/bin/env python3
"""
Setup script for Electoral Data Parser & Analyzer
"""

import os
import sys

def check_requirements():
    """Check if all requirements are met"""
    print("Checking requirements...")
    
    # Check Python version
    if sys.version_info < (3, 6):
        print("❌ Python 3.6+ is required")
        return False
    else:
        print(f"✅ Python {sys.version.split()[0]} detected")
    
    # Check SQLite
    try:
        import sqlite3
        print("✅ SQLite3 available")
    except ImportError:
        print("❌ SQLite3 not available")
        return False
    
    return True

def setup_project():
    """Setup the project"""
    print("\n🔧 Setting up Electoral Data Parser & Analyzer...")
    
    # Check if data.txt exists
    if not os.path.exists('data.txt'):
        print("⚠️  data.txt not found. Please add your electoral data file as 'data.txt'")
        print("   You can use sample_data.txt as a reference for the expected format.")
    else:
        print("✅ data.txt found")
    
    # Check if database exists
    if os.path.exists('electoral_data.db'):
        print("⚠️  electoral_data.db already exists. Delete it if you want to reparse data.")
    
    print("\n📋 Next steps:")
    print("1. Place your electoral data text file as 'data.txt'")
    print("2. Run: python parse_electoral_data.py")
    print("3. Run: python query_electoral.py")
    print("\n🎉 Setup complete!")

if __name__ == "__main__":
    if check_requirements():
        setup_project()
    else:
        print("\n❌ Setup failed. Please fix the requirements above.")
        sys.exit(1)