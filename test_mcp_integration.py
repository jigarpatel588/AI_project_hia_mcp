#!/usr/bin/env python3
"""
Test script to verify MCP integration is working correctly.
"""

import sys
import os
import json
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_mcp_agent():
    """Test the MCP analysis agent."""
    try:
        from agents.mcp_analysis_agent import MCPAnalysisAgent
        
        print("🔄 Initializing MCP Analysis Agent...")
        agent = MCPAnalysisAgent()
        
        print("✅ MCP Analysis Agent initialized successfully!")
        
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
            else:
                print(f"❌ Health knowledge access: FAIL - {knowledge.get('error', 'Unknown error')}")
        except Exception as e:
            print(f"❌ Health knowledge access: FAIL - {e}")
        
        print("\n🔄 Testing analysis history access...")
        try:
            history = agent.get_analysis_history()
            if history.get("success"):
                print("✅ Analysis history access: PASS")
            else:
                print(f"❌ Analysis history access: FAIL - {history.get('error', 'Unknown error')}")
        except Exception as e:
            print(f"❌ Analysis history access: FAIL - {e}")
        
        print("\n🔄 Testing knowledge base update...")
        try:
            update_result = agent.update_knowledge_base({
                "report": sample_data["report"],
                "analysis": "Test analysis result",
                "age": sample_data["age"],
                "gender": sample_data["gender"]
            })
            if update_result.get("success"):
                print("✅ Knowledge base update: PASS")
            else:
                print(f"❌ Knowledge base update: FAIL - {update_result.get('error', 'Unknown error')}")
        except Exception as e:
            print(f"❌ Knowledge base update: FAIL - {e}")
        
        print("\n🎉 MCP Integration Test Complete!")
        print("=" * 50)
        
        # Cleanup
        agent.disconnect()
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("Make sure all dependencies are installed and the MCP server is running.")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Check the MCP server status and configuration.")

def test_mcp_tools():
    """Test individual MCP tools."""
    try:
        from mcp.tools import HealthAnalysisTool, PDFProcessorTool, KnowledgeBaseTool
        from agents.model_manager import ModelManager
        
        print("\n🔄 Testing MCP Tools...")
        
        # Test Health Analysis Tool
        print("  - Testing HealthAnalysisTool...")
        model_manager = ModelManager()
        health_tool = HealthAnalysisTool(model_manager)
        tool_def = health_tool.get_tool_definition()
        print(f"    ✅ HealthAnalysisTool: {tool_def.name}")
        
        # Test PDF Processor Tool
        print("  - Testing PDFProcessorTool...")
        pdf_tool = PDFProcessorTool()
        tool_def = pdf_tool.get_tool_definition()
        print(f"    ✅ PDFProcessorTool: {tool_def.name}")
        
        # Test Knowledge Base Tool
        print("  - Testing KnowledgeBaseTool...")
        kb_tool = KnowledgeBaseTool()
        tool_def = kb_tool.get_tool_definition()
        print(f"    ✅ KnowledgeBaseTool: {tool_def.name}")
        
        print("✅ All MCP Tools initialized successfully!")
        
    except Exception as e:
        print(f"❌ MCP Tools Test Failed: {e}")

def test_mcp_resources():
    """Test MCP resources."""
    try:
        from mcp.resources import HealthKnowledgeResource, AnalysisHistoryResource
        
        print("\n🔄 Testing MCP Resources...")
        
        # Test Health Knowledge Resource
        print("  - Testing HealthKnowledgeResource...")
        health_resource = HealthKnowledgeResource()
        resource_def = health_resource.get_resource_definition()
        print(f"    ✅ HealthKnowledgeResource: {resource_def.name}")
        
        # Test Analysis History Resource
        print("  - Testing AnalysisHistoryResource...")
        history_resource = AnalysisHistoryResource()
        resource_def = history_resource.get_resource_definition()
        print(f"    ✅ AnalysisHistoryResource: {resource_def.name}")
        
        print("✅ All MCP Resources initialized successfully!")
        
    except Exception as e:
        print(f"❌ MCP Resources Test Failed: {e}")

if __name__ == "__main__":
    print("🧪 HIA MCP Integration Test")
    print("=" * 50)
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Test MCP Tools
    test_mcp_tools()
    
    # Test MCP Resources
    test_mcp_resources()
    
    # Test MCP Agent
    test_mcp_agent()
    
    print(f"\nTest completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
