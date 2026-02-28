#!/usr/bin/env python3
"""
Final verification script for Bronze and Silver Tier setup
"""

import sys
import os
from pathlib import Path

def test_bronze_tier():
    """Test Bronze Tier components"""
    print("Testing Bronze Tier...")
    
    bronze_path = Path("Personal_AI_Employee_Hackathon/Bronze_Tier")
    
    # Check if Bronze Tier exists
    if not bronze_path.exists():
        print("Bronze Tier folder does not exist")
        return False
    
    # Check required files
    required_files = [
        "dashboard.md",
        "company_handbook.md",
        "file_system_watcher.py"
    ]
    
    for file in required_files:
        file_path = bronze_path / file
        if file_path.exists():
            print(f"Bronze Tier: {file} - OK")
        else:
            print(f"Bronze Tier: {file} - Missing")
            return False
    
    # Check required folders
    required_folders = [
        "drop_folder",
        "inbox",
        "needs_action",
        "done",
        "skills"
    ]
    
    for folder in required_folders:
        folder_path = bronze_path / folder
        if folder_path.exists():
            print(f"Bronze Tier: {folder}/ - OK")
        else:
            print(f"Bronze Tier: {folder}/ - Missing")
            return False
    
    # Test if file_system_watcher can be imported
    sys.path.insert(0, str(bronze_path))
    try:
        import file_system_watcher
        print("Bronze Tier: file_system_watcher.py imports successfully")
    except ImportError as e:
        print(f"Bronze Tier: file_system_watcher.py import failed: {e}")
        return False
    
    print("Bronze Tier verification complete")
    return True


def test_silver_tier():
    """Test Silver Tier components"""
    print("\nTesting Silver Tier...")
    
    silver_path = Path("Personal_AI_Employee_Hackathon/Silver_Tier")
    
    # Check if Silver Tier exists
    if not silver_path.exists():
        print("Silver Tier folder does not exist")
        return False
    
    # Check required files
    required_files = [
        "dashboard.md",
        "company_handbook.md",
        "gmail_watcher.py",
        "linkedin_poster.py",
        "mcp_email_server.js",
        "process_loop.py"
    ]
    
    for file in required_files:
        file_path = silver_path / file
        if file_path.exists():
            print(f"Silver Tier: {file} - OK")
        else:
            print(f"Silver Tier: {file} - Missing")
            return False
    
    # Check required folders
    required_folders = [
        "pending_approval",
        "approved",
        "logs",
        "skills"
    ]
    
    for folder in required_folders:
        folder_path = silver_path / folder
        if folder_path.exists():
            print(f"Silver Tier: {folder}/ - OK")
        else:
            print(f"Silver Tier: {folder}/ - Missing")
            return False
    
    # Test if Silver Tier modules can be imported
    sys.path.insert(0, str(silver_path))
    try:
        import gmail_watcher
        print("Silver Tier: gmail_watcher.py imports successfully")
    except ImportError as e:
        print(f"Silver Tier: gmail_watcher.py import failed: {e}")
        return False
    
    try:
        import linkedin_poster
        print("Silver Tier: linkedin_poster.py imports successfully")
    except ImportError as e:
        print(f"Silver Tier: linkedin_poster.py import failed: {e}")
        return False
    
    try:
        import process_loop
        print("Silver Tier: process_loop.py imports successfully")
    except ImportError as e:
        print(f"Silver Tier: process_loop.py import failed: {e}")
        return False
    
    print("Silver Tier verification complete")
    return True


def test_shared_components():
    """Test Shared components"""
    print("\nTesting Shared components...")
    
    shared_path = Path("Personal_AI_Employee_Hackathon/Shared")
    
    if not shared_path.exists():
        print("Shared folder does not exist")
        return False
    
    # Check for shared files
    shared_files = [
        ".env",
        "credentials.json",
        "requirements.txt"
    ]
    
    for file in shared_files:
        file_path = shared_path / file
        if file_path.exists():
            print(f"Shared: {file} - OK")
        else:
            print(f"Shared: {file} - Not found (may be intentional)")
    
    print("Shared components verification complete")
    return True


def main():
    """Run all verification tests"""
    print("Starting Bronze and Silver Tier verification...\n")
    
    bronze_ok = test_bronze_tier()
    silver_ok = test_silver_tier()
    shared_ok = test_shared_components()
    
    print(f"\nVerification Summary:")
    print(f"Bronze Tier: {'PASS' if bronze_ok else 'FAIL'}")
    print(f"Silver Tier: {'PASS' if silver_ok else 'FAIL'}")
    print(f"Shared Components: {'PASS' if shared_ok else 'FAIL'}")
    
    if bronze_ok and silver_ok:
        print(f"\nSUCCESS: Both Bronze and Silver tiers are properly set up!")
        print("The project is organized tier-wise and ready for Gold Tier addition.")
        return True
    else:
        print(f"\nFAILURE: Some components are missing or misconfigured.")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)