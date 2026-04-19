"""
Quick Start Script for Roboflow Integration
Helps users set up the pretrained model in minutes
"""

import os
import sys

def print_banner():
    """Print welcome banner."""
    print("🐄" * 20)
    print("   CATTLE BREED CLASSIFICATION")
    print("   Roboflow Pretrained Model Setup")
    print("   90.8% Accuracy in 5 minutes!")
    print("🐄" * 20)

def check_dependencies():
    """Check if required packages are installed."""
    print("\n📦 Checking dependencies...")
    
    missing = []
    
    try:
        import roboflow
        print("✅ roboflow")
    except ImportError:
        missing.append("roboflow")
        print("❌ roboflow")
    
    try:
        import ultralytics
        print("✅ ultralytics") 
    except ImportError:
        missing.append("ultralytics")
        print("❌ ultralytics")
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print("💡 Install with: pip install " + " ".join(missing))
        return False
    
    print("✅ All dependencies installed!")
    return True

def setup_api_key():
    """Help user set up API key."""
    print("\n🔑 API Key Setup")
    print("-" * 30)
    
    print("1. Visit: https://app.roboflow.com")
    print("2. Sign up (free) or login")
    print("3. Go to Settings → API")
    print("4. Copy your API key")
    
    api_key = input("\n📋 Paste your API key here: ").strip()
    
    if not api_key or api_key == "your_roboflow_api_key_here":
        print("❌ Invalid API key. Please try again.")
        return None
    
    # Update config file
    config_path = "roboflow_config.py"
    
    try:
        with open(config_path, 'r') as f:
            content = f.read()
        
        # Replace the placeholder
        new_content = content.replace(
            '"api_key": "your_roboflow_api_key_here"',
            f'"api_key": "{api_key}"'
        )
        
        with open(config_path, 'w') as f:
            f.write(new_content)
        
        print("✅ API key saved to configuration!")
        return api_key
        
    except Exception as e:
        print(f"❌ Error updating config: {e}")
        return None

def test_setup():
    """Test the setup."""
    print("\n🧪 Testing setup...")
    
    try:
        from roboflow_config import validate_config
        valid, issues = validate_config()
        
        if valid:
            print("✅ Configuration is valid!")
            return True
        else:
            print("❌ Configuration issues:")
            for issue in issues:
                print(f"   {issue}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing setup: {e}")
        return False

def main():
    """Main setup process."""
    print_banner()
    
    # Check current directory
    if not os.path.exists("roboflow_config.py"):
        print("❌ Please run this script from the model/ directory")
        return
    
    # Step 1: Check dependencies
    if not check_dependencies():
        print("\n❌ Setup failed: Missing dependencies")
        print("💡 Install missing packages and try again")
        return
    
    # Step 2: Setup API key
    api_key = setup_api_key()
    if not api_key:
        print("\n❌ Setup failed: Invalid API key")
        return
    
    # Step 3: Test setup
    if test_setup():
        print("\n🎉 Setup completed successfully!")
        print("\n📋 Next steps:")
        print("1. Start backend: cd ../backend && python start_backend.py")
        print("2. Start frontend: cd ../frontend && npm start")
        print("3. Test model: python test_roboflow.py")
        print("\n🎯 Expected accuracy: 90.8%")
        
    else:
        print("\n❌ Setup incomplete. Please check configuration.")

if __name__ == "__main__":
    main()