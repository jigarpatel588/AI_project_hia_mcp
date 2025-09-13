"""
MCP Client implementation for HIA.
Provides interface for Streamlit frontend to communicate with MCP server.
"""

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional, Union
from datetime import datetime

try:
    from mcp.client import ClientSession
    from mcp.client.stdio import stdio_client
except ImportError:
    # Fallback for when MCP is not available
    print("MCP client not available, using mock implementations")
    ClientSession = None
    stdio_client = None

logger = logging.getLogger(__name__)

class HIAMCPClient:
    """MCP Client for Health Insights Agent."""
    
    def __init__(self, server_command: List[str] = None):
        self.server_command = server_command or ["python", "-m", "src.mcp.server"]
        self.session: Optional[ClientSession] = None
        self._connected = False
    
    async def connect(self):
        """Connect to MCP server."""
        try:
            self.session = await stdio_client(self.server_command)
            await self.session.initialize()
            self._connected = True
            logger.info("Connected to MCP server")
        except Exception as e:
            logger.error(f"Failed to connect to MCP server: {e}")
            raise
    
    async def disconnect(self):
        """Disconnect from MCP server."""
        if self.session:
            await self.session.close()
            self._connected = False
            logger.info("Disconnected from MCP server")
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call a tool on the MCP server."""
        if not self._connected:
            await self.connect()
        
        try:
            result = await self.session.call_tool(tool_name, arguments)
            
            # Parse the result content
            if result.content and len(result.content) > 0:
                content = result.content[0]
                if hasattr(content, 'text'):
                    return json.loads(content.text)
                else:
                    return {"content": str(content)}
            else:
                return {"error": "No content returned from tool"}
                
        except Exception as e:
            logger.error(f"Error calling tool {tool_name}: {e}")
            return {"error": str(e)}
    
    async def list_tools(self) -> List[Dict[str, Any]]:
        """List available tools."""
        if not self._connected:
            await self.connect()
        
        try:
            result = await self.session.list_tools()
            return [tool.dict() for tool in result.tools]
        except Exception as e:
            logger.error(f"Error listing tools: {e}")
            return []
    
    async def list_resources(self) -> List[Dict[str, Any]]:
        """List available resources."""
        if not self._connected:
            await self.connect()
        
        try:
            result = await self.session.list_resources()
            return [resource.dict() for resource in result.resources]
        except Exception as e:
            logger.error(f"Error listing resources: {e}")
            return []
    
    async def read_resource(self, uri: str) -> Dict[str, Any]:
        """Read a resource."""
        if not self._connected:
            await self.connect()
        
        try:
            result = await self.session.read_resource(uri)
            
            # Parse the result content
            if result.contents and len(result.contents) > 0:
                content = result.contents[0]
                if hasattr(content, 'text'):
                    return {"content": content.text}
                else:
                    return {"content": str(content)}
            else:
                return {"error": "No content returned from resource"}
                
        except Exception as e:
            logger.error(f"Error reading resource {uri}: {e}")
            return {"error": str(e)}
    
    # Convenience methods for specific HIA operations
    
    async def analyze_health_report(self, report_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze a health report using MCP tools."""
        return await self.call_tool("health_analysis", {
            "action": "analyze",
            "data": report_data
        })
    
    async def process_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """Process a PDF file using MCP tools."""
        return await self.call_tool("pdf_processor", {
            "action": "extract_text",
            "file_path": pdf_path
        })
    
    async def update_knowledge_base(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update knowledge base using MCP tools."""
        return await self.call_tool("knowledge_base", {
            "action": "update",
            "data": data
        })
    
    async def get_health_knowledge(self) -> Dict[str, Any]:
        """Get health knowledge from MCP resources."""
        return await self.read_resource("hia://health_knowledge")
    
    async def get_analysis_history(self) -> Dict[str, Any]:
        """Get analysis history from MCP resources."""
        return await self.read_resource("hia://analysis_history")

class HIAMCPClientSync:
    """Synchronous wrapper for HIAMCPClient."""
    
    def __init__(self, server_command: List[str] = None):
        self.client = HIAMCPClient(server_command)
        self._loop = None
    
    def _get_loop(self):
        """Get or create event loop."""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        return loop
    
    def connect(self):
        """Connect to MCP server (synchronous)."""
        loop = self._get_loop()
        return loop.run_until_complete(self.client.connect())
    
    def disconnect(self):
        """Disconnect from MCP server (synchronous)."""
        loop = self._get_loop()
        return loop.run_until_complete(self.client.disconnect())
    
    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call a tool (synchronous)."""
        loop = self._get_loop()
        return loop.run_until_complete(self.client.call_tool(tool_name, arguments))
    
    def analyze_health_report(self, report_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze a health report (synchronous)."""
        return self.call_tool("health_analysis", {
            "action": "analyze",
            "data": report_data
        })
    
    def process_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """Process a PDF file (synchronous)."""
        return self.call_tool("pdf_processor", {
            "action": "extract_text",
            "file_path": pdf_path
        })
    
    def update_knowledge_base(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update knowledge base (synchronous)."""
        return self.call_tool("knowledge_base", {
            "action": "update",
            "data": data
        })
    
    def get_health_knowledge(self) -> Dict[str, Any]:
        """Get health knowledge (synchronous)."""
        loop = self._get_loop()
        return loop.run_until_complete(self.client.get_health_knowledge())
    
    def get_analysis_history(self) -> Dict[str, Any]:
        """Get analysis history (synchronous)."""
        loop = self._get_loop()
        return loop.run_until_complete(self.client.get_analysis_history())
