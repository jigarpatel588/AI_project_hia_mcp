#!/usr/bin/env python3
"""
HIA Project Startup Script
Handles common issues and provides easy startup for the HIA project.
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def check_dependencies():
    """Check if all required dependencies are installed."""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'streamlit',
        'groq',
        'pdfplumber',
        'supabase',
        'pydantic'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️ Missing packages: {', '.join(missing_packages)}")
        print("Installing missing packages...")
        
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing_packages)
            print("✅ Dependencies installed successfully!")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            return False
    
    return True

def check_configuration():
    """Check if configuration files exist and are properly set up."""
    print("\n🔍 Checking configuration...")
    
    # Check secrets file
    secrets_file = Path(".streamlit/secrets.toml")
    if not secrets_file.exists():
        print("❌ .streamlit/secrets.toml not found")
        print("Please create this file with your API keys:")
        print("""
[secrets]
SUPABASE_URL = "your-supabase-url"
SUPABASE_KEY = "your-supabase-key"
GROQ_API_KEY = "your-groq-api-key"
        """)
        return False
    
    print("  ✅ Configuration file found")
    
    # Check if secrets are not placeholder values
    with open(secrets_file, 'r') as f:
        content = f.read()
        if 'your-' in content:
            print("⚠️ Please update your API keys in .streamlit/secrets.toml")
            return False
    
    print("  ✅ Configuration looks good")
    return True

def test_simple_agent():
    """Test the simplified MCP agent."""
    print("\n🧪 Testing simplified MCP agent...")
    
    try:
        # Add src to path
        sys.path.insert(0, 'src')
        
        from mcp.simple_agent import SimpleMCPAnalysisAgent
        
        # Initialize agent
        agent = SimpleMCPAnalysisAgent()
        print("  ✅ Agent initialized")
        
        # Test rate limit
        can_analyze, error_msg = agent.check_rate_limit()
        print(f"  ✅ Rate limit check: {'PASS' if can_analyze else 'FAIL'}")
        
        # Test health knowledge
        knowledge = agent.get_health_knowledge()
        if knowledge.get("success"):
            print("  ✅ Health knowledge access: PASS")
        else:
            print(f"  ❌ Health knowledge access: FAIL")
        
        # Test analysis history
        history = agent.get_analysis_history()
        if history.get("success"):
            print("  ✅ Analysis history access: PASS")
        else:
            print(f"  ❌ Analysis history access: FAIL")
        
        agent.disconnect()
        print("  ✅ Agent test completed successfully!")
        return True
        
    except Exception as e:
        print(f"  ❌ Agent test failed: {e}")
        return False

def start_streamlit():
    """Start the Streamlit application."""
    print("\n🚀 Starting HIA application...")
    
    try:
        # Start Streamlit
        cmd = [sys.executable, '-m', 'streamlit', 'run', 'src/main.py']
        print(f"Running: {' '.join(cmd)}")
        print("\n" + "="*50)
        print("🎉 HIA is starting up!")
        print("📱 Open your browser and go to: http://localhost:8501")
        print("🛑 Press Ctrl+C to stop the application")
        print("="*50 + "\n")
        
        subprocess.run(cmd)
        
    except KeyboardInterrupt:
        print("\n\n🛑 Application stopped by user")
    except Exception as e:
        print(f"\n❌ Failed to start application: {e}")

def main():
    """Main startup function."""
    print("🩺 HIA (Health Insights Agent) Startup")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("src/main.py").exists():
        print("❌ Please run this script from the HIA project root directory")
        print("   The directory should contain 'src/main.py'")
        sys.exit(1)
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Dependency check failed. Please fix the issues above.")
        sys.exit(1)
    
    # Check configuration
    if not check_configuration():
        print("\n❌ Configuration check failed. Please fix the issues above.")
        sys.exit(1)
    
    # Test simple agent
    if not test_simple_agent():
        print("\n⚠️ Agent test failed, but continuing with startup...")
        print("   The application might still work, but some features may not be available.")
    
    # Start the application
    start_streamlit()

if __name__ == "__main__":
    main()
