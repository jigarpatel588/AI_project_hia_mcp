"""
Minimal self-contained MCP server for HIA (no legacy imports).
Exposes two tools:
  - health_analysis: calls ModelManager to generate analysis
  - pdf_processor: extracts text from PDF using existing utils
"""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Any, Dict, List

from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    CallToolResult,
    ListToolsResult,
    TextContent,
    Tool,
)

# Local app imports
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from agents.model_manager import ModelManager  # type: ignore
from utils.pdf_extractor import extract_text_from_pdf  # type: ignore


def build_server() -> Server:
    app = Server("hia-mcp")
    model_manager = ModelManager()

    @app.list_tools()
    async def list_tools() -> ListToolsResult:
        tools: List[Tool] = [
            Tool(
                name="health_analysis",
                description="Analyze health reports and provide medical insights",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "action": {"type": "string", "enum": ["analyze"]},
                        "data": {
                            "type": "object",
                            "properties": {
                                "patient_name": {"type": "string"},
                                "age": {"type": "string"},
                                "gender": {"type": "string"},
                                "report": {"type": "string"},
                            },
                        },
                        "system_prompt": {"type": "string"},
                    },
                    "required": ["action", "data"],
                },
            ),
            Tool(
                name="pdf_processor",
                description="Extract text from a PDF file path",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "action": {"type": "string", "enum": ["extract_text"]},
                        "file_path": {"type": "string"},
                    },
                    "required": ["action", "file_path"],
                },
            ),
        ]
        return ListToolsResult(tools=tools)

    @app.call_tool()
    async def call_tool(name: str, arguments: Dict[str, Any]) -> CallToolResult:
        try:
            if name == "health_analysis":
                data = arguments.get("data", {})
                system_prompt = arguments.get("system_prompt", "")
                result = model_manager.generate_analysis(data, system_prompt)
                return CallToolResult(content=[TextContent(type="text", text=json.dumps(result))])

            if name == "pdf_processor":
                file_path = arguments.get("file_path")
                # Read file as binary into a BytesIO so our util can process it
                import io
                with open(file_path, "rb") as f:
                    bio = io.BytesIO(f.read())
                    bio.name = os.path.basename(file_path)
                text_or_err = extract_text_from_pdf(bio)
                if isinstance(text_or_err, str) and "error" in text_or_err.lower():
                    payload = {"success": False, "error": text_or_err}
                else:
                    payload = {"success": True, "text": text_or_err}
                return CallToolResult(content=[TextContent(type="text", text=json.dumps(payload))])

            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({"error": f"unknown tool {name}"}))]
            )
        except Exception as e:  # pragma: no cover
            logging.exception("call_tool failed")
            return CallToolResult(content=[TextContent(type="text", text=json.dumps({"error": str(e)}))])

    return app


async def run_server() -> None:
    server = build_server()
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="hia-mcp",
                server_version="1.0.0",
                capabilities=server.get_capabilities(notification_options=None, experimental_capabilities={}),
            ),
        )


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    asyncio.run(run_server())


if __name__ == "__main__":
    main()


