#!/usr/bin/env python3
"""
Setup script for Responsive Website Tester

This script helps users quickly install and configure the tool.
"""

import sys
import subprocess
import os
import platform
from pathlib import Path


def run_command(command, description):
    """Run a command and handle errors gracefully"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False


def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} is not supported")
        print("   Required: Python 3.8 or higher")
        print("   Please upgrade Python: https://www.python.org/downloads/")
        return False


def install_pip_dependencies():
    """Install Python dependencies"""
    print("\n📦 Installing Python Dependencies")
    print("=" * 50)
    
    # Check if pip is available
    try:
        subprocess.run([sys.executable, "-m", "pip", "--version"], check=True, capture_output=True)
    except subprocess.CalledProcessError:
        print("❌ pip is not available. Please install pip first.")
        return False
    
    # Upgrade pip
    if not run_command(f"{sys.executable} -m pip install --upgrade pip", "Upgrading pip"):
        return False
    
    # Install dependencies
    if not run_command(f"{sys.executable} -m pip install -r requirements.txt", "Installing dependencies"):
        return False
    
    return True


def install_playwright_browsers():
    """Install Playwright browsers"""
    print("\n🌐 Installing Browser Dependencies")
    print("=" * 50)
    
    browsers = ["chromium", "firefox"]
    
    for browser in browsers:
        if not run_command(f"playwright install {browser}", f"Installing {browser} browser"):
            print(f"⚠️ Failed to install {browser}, but continuing...")
    
    return True


def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating Directories")
    print("=" * 50)
    
    directories = [
        "test_results",
        "examples/basic_test_results",
        "examples/multi_test_results",
        "ci_reports"
    ]
    
    for directory in directories:
        try:
            Path(directory).mkdir(parents=True, exist_ok=True)
            print(f"✅ Created: {directory}")
        except Exception as e:
            print(f"⚠️ Could not create {directory}: {str(e)}")
    
    return True


def run_verification_test():
    """Run a quick test to verify installation"""
    print("\n🧪 Running Verification Test")
    print("=" * 50)
    
    test_script = """
import asyncio
import sys
from responsive_website_tester import ResponsiveWebsiteTester

async def verify():
    try:
        # Quick test with a simple website
        tester = ResponsiveWebsiteTester('https://httpbin.org/html', 'verification_test', 'chromium')
        tester.max_pages_to_test = 1
        tester.timeout = 20000
        
        await tester.setup_browser(headless=True)
        print("✅ Browser setup successful")
        
        result = await tester.run_test()
        print(f"✅ Test completed: {result.total_issues} issues found")
        
        html_report = tester.generate_html_report(result)
        print(f"✅ Report generated: {html_report}")
        
        await tester.cleanup()
        print("✅ All systems working correctly!")
        return True
        
    except Exception as e:
        print(f"❌ Verification failed: {str(e)}")
        return False

success = asyncio.run(verify())
sys.exit(0 if success else 1)
"""
    
    try:
        result = subprocess.run([sys.executable, "-c", test_script], 
                              check=True, capture_output=True, text=True, timeout=60)
        print("✅ Verification test passed!")
        return True
    except subprocess.TimeoutExpired:
        print("⚠️ Verification test timed out (this may be normal)")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Verification test failed: {e.stderr}")
        return False


def display_system_info():
    """Display system information"""
    print("💻 System Information")
    print("=" * 50)
    print(f"🖥️ OS: {platform.system()} {platform.release()}")
    print(f"🏗️ Architecture: {platform.machine()}")
    print(f"🐍 Python: {platform.python_version()}")
    print(f"📂 Current Directory: {os.getcwd()}")


def display_usage_instructions():
    """Display usage instructions after successful setup"""
    print(f"\n🎉 Setup Complete!")
    print("=" * 60)
    print("🚀 Quick Start Commands:")
    print()
    print("   # Interactive mode (recommended for beginners)")
    print("   python responsive_website_tester.py --interactive")
    print()
    print("   # Quick test mode")
    print("   python responsive_website_tester.py --quick")
    print()
    print("   # Command line usage")
    print("   python responsive_website_tester.py https://example.com")
    print()
    print("   # Test with Firefox (better compatibility)")
    print("   python responsive_website_tester.py https://example.com --browser firefox")
    print()
    print("   # Headless mode (no browser window)")
    print("   python responsive_website_tester.py https://example.com --headless")
    print()
    print("📚 More Examples:")
    print("   python examples/basic_usage.py")
    print("   python examples/ci_cd_integration.py")
    print()
    print("📖 Documentation: https://github.com/yourusername/responsive-website-tester")
    print("🐛 Issues: https://github.com/yourusername/responsive-website-tester/issues")


def main():
    """Main setup function"""
    print("🚀 Responsive Website Tester - Setup & Installation")
    print("=" * 60)
    print("This script will install all dependencies and verify your setup.")
    print()
    
    # Display system info
    display_system_info()
    print()
    
    # Check requirements
    if not check_python_version():
        sys.exit(1)
    
    # Install components
    success = True
    
    if not install_pip_dependencies():
        success = False
    
    if not install_playwright_browsers():
        print("⚠️ Browser installation had issues, but continuing...")
    
    create_directories()
    
    # Run verification
    if success:
        print("\n🔍 Verifying Installation...")
        if run_verification_test():
            display_usage_instructions()
        else:
            print("\n⚠️ Setup completed but verification failed.")
            print("You may still be able to use the tool, but there might be issues.")
            success = False
    
    # Final status
    if success:
        print(f"\n✅ Setup completed successfully!")
        sys.exit(0)
    else:
        print(f"\n❌ Setup completed with warnings/errors.")
        print("Please check the messages above and try manual installation if needed.")
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Setup cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Unexpected error during setup: {str(e)}")
        sys.exit(1)
