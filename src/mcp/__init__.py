"""
Model Context Protocol (MCP) implementation for HIA.
This module provides the core MCP server and client functionality.
"""

# Import only the simple agent to avoid circular imports
from .simple_agent import SimpleMCPAnalysisAgent

__all__ = [
    'SimpleMCPAnalysisAgent'
]
