"""
HIA MCP integration (conflict-free package name).
This avoids clashing with the external `mcp` library.
"""

from .client import HIAMCPClient, HIAMCPClientSync

__all__ = [
    "HIAMCPClient",
    "HIAMCPClientSync",
]


