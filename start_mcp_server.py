#!/usr/bin/env python3
"""
Startup script for HIA MCP Server.
This script starts the Model Context Protocol server for the Health Insights Agent.
"""

import asyncio
import logging
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.hia_mcp.server_main import main

if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("Starting HIA MCP Server...")
    print("Server will be available via stdio for MCP clients")
    
    try:
        main()
    except KeyboardInterrupt:
        print("\nShutting down MCP Server...")
    except Exception as e:
        print(f"Error starting MCP Server: {e}")
        sys.exit(1)
