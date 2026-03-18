#!/usr/bin/env python3
"""
Quick test script to verify Agniview AI installation
Run this after setup to ensure everything works
"""

import sys
import subprocess
import time
from pathlib import Path

def check_python():
    """Check Python version"""
    version = sys.version_info
    if version.major < 3 or version.minor < 9:
        print(f"❌ Python 3.9+ required, found {version.major}.{version.minor}")
        return False
    print(f"✅ Python {version.major}.{version.minor} OK")
    return True

def check_module(module_name: str) -> bool:
    """Check if Python module is installed"""
    try:
        __import__(module_name)
        print(f"✅ {module_name} installed")
        return True
    except ImportError:
        print(f"❌ {module_name} not found - run: pip install {module_name}")
        return False

def check_backend_modules():
    """Check all backend dependencies"""
    print("\n🔧 Checking Backend Dependencies...")
    modules = [
        'fastapi',
        'uvicorn',
        'cv2',
        'numpy',
        'PIL',
        'websockets'
    ]
    
    all_ok = True
    for module in modules:
        if not check_module(module):
            all_ok = False
    
    return all_ok

def check_backend_running():
    """Check if backend is running"""
    print("\n🌐 Checking Backend Server...")
    try:
        import requests
        response = requests.get('http://localhost:8000/', timeout=2)
        if response.status_code == 200:
            print("✅ Backend running at http://localhost:8000")
            return True
    except:
        print("❌ Backend not running - start with: python main.py")
        return False

def check_node_modules():
    """Check if Node dependencies are installed"""
    print("\n🎨 Checking Frontend Dependencies...")
    frontend_path = Path('frontend/node_modules')
    
    if frontend_path.exists():
        print("✅ Node modules found")
        return True
    else:
        print("❌ Node modules not found - run: npm install")
        return False

def check_frontend_running():
    """Check if frontend is running"""
    print("\n🖥️ Checking Frontend Server...")
    try:
        import requests
        response = requests.get('http://localhost:3000/', timeout=2)
        if response.status_code == 200:
            print("✅ Frontend running at http://localhost:3000")
            return True
    except:
        print("❌ Frontend not running - start with: npm run dev")
        return False

def main():
    """Run all checks"""
    print("\n" + "="*50)
    print("🔥 Agniview AI - Installation Test")
    print("="*50)
    
    checks = [
        ("Python Version", check_python),
        ("Backend Modules", check_backend_modules),
        ("Backend Running", check_backend_running),
        ("Node Modules", check_node_modules),
        ("Frontend Running", check_frontend_running),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"⚠️ Error checking {name}: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*50)
    print("📊 Summary")
    print("="*50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"{status} {name}")
    
    print(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 All checks passed! System is ready!")
        print("\n📍 Visit: http://localhost:3000")
    else:
        print("\n⚠️ Some checks failed. Review the errors above.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
