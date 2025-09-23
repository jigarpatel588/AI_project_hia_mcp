"""
HIA-specific MCP client wrapper in a conflict-free namespace.
"""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional

try:
    from mcp.client import ClientSession
    from mcp.client.stdio import stdio_client
except Exception:  # pragma: no cover
    ClientSession = None  # type: ignore
    stdio_client = None  # type: ignore

logger = logging.getLogger(__name__)


class HIAMCPClient:
    def __init__(self, server_command: Optional[List[str]] = None) -> None:
        # Launch via start_mcp_server.py to ensure sys.path is correct
        self.server_command = server_command or ["python", "start_mcp_server.py"]
        self.session: Optional[ClientSession] = None
        self._connected = False

    async def connect(self) -> None:
        if stdio_client is None:
            raise RuntimeError("mcp client not available; ensure 'mcp' is installed")
        self.session = await stdio_client(self.server_command)
        await self.session.initialize()
        self._connected = True

    async def disconnect(self) -> None:
        if self.session:
            await self.session.close()
        self._connected = False

    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        if not self._connected:
            await self.connect()
        assert self.session is not None
        result = await self.session.call_tool(tool_name, arguments)
        if result.content:
            content = result.content[0]
            if hasattr(content, "text"):
                try:
                    return json.loads(content.text)
                except Exception:
                    return {"content": content.text}
        return {"error": "no content"}

    async def list_tools(self) -> List[Dict[str, Any]]:
        if not self._connected:
            await self.connect()
        assert self.session is not None
        result = await self.session.list_tools()
        return [t.dict() for t in result.tools]

    async def read_resource(self, uri: str) -> Dict[str, Any]:
        if not self._connected:
            await self.connect()
        assert self.session is not None
        result = await self.session.read_resource(uri)
        if result.contents:
            c = result.contents[0]
            if hasattr(c, "text"):
                return {"content": c.text}
        return {"error": "no content"}


class HIAMCPClientSync:
    def __init__(self, server_command: Optional[List[str]] = None) -> None:
        self.client = HIAMCPClient(server_command)

    def _loop(self) -> asyncio.AbstractEventLoop:
        try:
            return asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop

    def connect(self) -> None:
        self._loop().run_until_complete(self.client.connect())

    def disconnect(self) -> None:
        self._loop().run_until_complete(self.client.disconnect())

    def call_tool(self, tool: str, args: Dict[str, Any]) -> Dict[str, Any]:
        return self._loop().run_until_complete(self.client.call_tool(tool, args))

    def analyze_health_report(self, report: Dict[str, Any]) -> Dict[str, Any]:
        return self.call_tool("health_analysis", {"action": "analyze", "data": report})

    def process_pdf(self, path: str) -> Dict[str, Any]:
        return self.call_tool("pdf_processor", {"action": "extract_text", "file_path": path})


