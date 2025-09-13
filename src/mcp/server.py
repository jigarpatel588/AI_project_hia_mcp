"""
MCP Server implementation for HIA.
Handles tool and resource management for health analysis.
"""

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional, Union
from datetime import datetime

try:
    from mcp.server import Server
    from mcp.server.models import InitializationOptions
    from mcp.server.stdio import stdio_server
    from mcp.types import (
        CallToolRequest,
        CallToolResult,
        ListResourcesRequest,
        ListResourcesResult,
        ListToolsRequest,
        ListToolsResult,
        ReadResourceRequest,
        ReadResourceResult,
        Resource,
        Tool,
        TextContent,
        ImageContent,
        EmbeddedResource
    )
except ImportError:
    # Fallback for when MCP is not available
    print("MCP not available, using mock implementations")
    Server = None
    InitializationOptions = None
    stdio_server = None
    CallToolRequest = None
    CallToolResult = None
    ListResourcesRequest = None
    ListResourcesResult = None
    ListToolsRequest = None
    ListToolsResult = None
    ReadResourceRequest = None
    ReadResourceResult = None
    Resource = None
    Tool = None
    TextContent = None
    ImageContent = None
    EmbeddedResource = None

try:
    from .tools import HealthAnalysisTool, PDFProcessorTool, KnowledgeBaseTool
    from .resources import HealthKnowledgeResource, AnalysisHistoryResource
    from ..agents.model_manager import ModelManager
    from ..auth.session_manager import SessionManager
except ImportError:
    # Fallback for when running as standalone
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    from tools import HealthAnalysisTool, PDFProcessorTool, KnowledgeBaseTool
    from resources import HealthKnowledgeResource, AnalysisHistoryResource
    from agents.model_manager import ModelManager
    from auth.session_manager import SessionManager

logger = logging.getLogger(__name__)

class HIAMCPServer:
    """MCP Server for Health Insights Agent."""
    
    def __init__(self):
        self.server = Server("hia-health-agent")
        self.model_manager = ModelManager()
        self.session_manager = SessionManager()
        
        # Initialize tools
        self.tools = {
            "health_analysis": HealthAnalysisTool(self.model_manager),
            "pdf_processor": PDFProcessorTool(),
            "knowledge_base": KnowledgeBaseTool()
        }
        
        # Initialize resources
        self.resources = {
            "health_knowledge": HealthKnowledgeResource(),
            "analysis_history": AnalysisHistoryResource()
        }
        
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Setup MCP server handlers."""
        
        @self.server.list_tools()
        async def handle_list_tools() -> ListToolsResult:
            """List available tools."""
            tools = []
            for tool_id, tool in self.tools.items():
                tools.append(tool.get_tool_definition())
            return ListToolsResult(tools=tools)
        
        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> CallToolResult:
            """Handle tool calls."""
            if name not in self.tools:
                return CallToolResult(
                    content=[TextContent(type="text", text=f"Tool '{name}' not found")],
                    isError=True
                )
            
            try:
                result = await self.tools[name].execute(arguments)
                return CallToolResult(
                    content=[TextContent(type="text", text=json.dumps(result, indent=2))]
                )
            except Exception as e:
                logger.error(f"Error executing tool {name}: {e}")
                return CallToolResult(
                    content=[TextContent(type="text", text=f"Error: {str(e)}")],
                    isError=True
                )
        
        @self.server.list_resources()
        async def handle_list_resources() -> ListResourcesResult:
            """List available resources."""
            resources = []
            for resource_id, resource in self.resources.items():
                resources.append(resource.get_resource_definition())
            return ListResourcesResult(resources=resources)
        
        @self.server.read_resource()
        async def handle_read_resource(uri: str) -> ReadResourceResult:
            """Read resource content."""
            # Extract resource ID from URI
            resource_id = uri.split("://")[-1] if "://" in uri else uri
            
            if resource_id not in self.resources:
                return ReadResourceResult(
                    contents=[TextContent(type="text", text=f"Resource '{resource_id}' not found")],
                    isError=True
                )
            
            try:
                content = await self.resources[resource_id].get_content()
                return ReadResourceResult(contents=content)
            except Exception as e:
                logger.error(f"Error reading resource {resource_id}: {e}")
                return ReadResourceResult(
                    contents=[TextContent(type="text", text=f"Error: {str(e)}")],
                    isError=True
                )
    
    async def run(self):
        """Run the MCP server."""
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="hia-health-agent",
                    server_version="1.0.0",
                    capabilities=self.server.get_capabilities(
                        notification_options=None,
                        experimental_capabilities={}
                    )
                )
            )

def main():
    """Main entry point for MCP server."""
    logging.basicConfig(level=logging.INFO)
    server = HIAMCPServer()
    asyncio.run(server.run())

if __name__ == "__main__":
    main()
