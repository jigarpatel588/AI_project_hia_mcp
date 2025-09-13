#!/usr/bin/env python3
"""
Test script for the simplified MCP agent.
"""

import sys
import os
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_simple_agent():
    """Test the simplified MCP analysis agent."""
    try:
        from mcp.simple_agent import SimpleMCPAnalysisAgent
        
        print("🔄 Initializing Simple MCP Analysis Agent...")
        agent = SimpleMCPAnalysisAgent()
        
        print("✅ Simple MCP Analysis Agent initialized successfully!")
        
        # Test rate limit check
        print("\n🔄 Testing rate limit check...")
        can_analyze, error_msg = agent.check_rate_limit()
        print(f"✅ Rate limit check: {'PASS' if can_analyze else 'FAIL'}")
        if error_msg:
            print(f"   Message: {error_msg}")
        
        # Test sample data
        sample_data = {
            "patient_name": "Test Patient",
            "age": "30",
            "gender": "Male",
            "report": "Hemoglobin: 14.5 g/dL, Glucose: 95 mg/dL, Cholesterol: 180 mg/dL"
        }
        
        print("\n🔄 Testing health knowledge access...")
        try:
            knowledge = agent.get_health_knowledge()
            if knowledge.get("success"):
                print("✅ Health knowledge access: PASS")
                print(f"   Knowledge base contains: {len(knowledge.get('content', {}).get('normal_ranges', {}))} health indicators")
            else:
                print(f"❌ Health knowledge access: FAIL - {knowledge.get('error', 'Unknown error')}")
        except Exception as e:
            print(f"❌ Health knowledge access: FAIL - {e}")
        
        print("\n🔄 Testing analysis history access...")
        try:
            history = agent.get_analysis_history()
            if history.get("success"):
                print("✅ Analysis history access: PASS")
                print(f"   Total analyses: {history.get('content', {}).get('statistics', {}).get('total_analyses', 0)}")
            else:
                print(f"❌ Analysis history access: FAIL - {history.get('error', 'Unknown error')}")
        except Exception as e:
            print(f"❌ Analysis history access: FAIL - {e}")
        
        print("\n🔄 Testing knowledge base update...")
        try:
            update_result = agent.update_knowledge_base({
                "report": sample_data["report"],
                "analysis": "Test analysis result with hemoglobin and glucose findings",
                "age": sample_data["age"],
                "gender": sample_data["gender"]
            })
            if update_result.get("success"):
                print("✅ Knowledge base update: PASS")
            else:
                print(f"❌ Knowledge base update: FAIL - {update_result.get('error', 'Unknown error')}")
        except Exception as e:
            print(f"❌ Knowledge base update: FAIL - {e}")
        
        print("\n🔄 Testing PDF processing...")
        try:
            # Test with a dummy file path (this will fail but we can test the method)
            pdf_result = agent.process_pdf("dummy_path.pdf")
            if pdf_result.get("success"):
                print("✅ PDF processing: PASS")
            else:
                print(f"⚠️ PDF processing: Expected failure for dummy file - {pdf_result.get('error', 'Unknown error')}")
        except Exception as e:
            print(f"⚠️ PDF processing: Expected failure for dummy file - {e}")
        
        print("\n🎉 Simple MCP Agent Test Complete!")
        print("=" * 50)
        
        # Cleanup
        agent.disconnect()
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("Make sure all dependencies are installed.")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Check the agent implementation.")

if __name__ == "__main__":
    print("🧪 HIA Simple MCP Agent Test")
    print("=" * 50)
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Test Simple MCP Agent
    test_simple_agent()
    
    print(f"\nTest completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
