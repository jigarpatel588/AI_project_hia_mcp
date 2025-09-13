"""
MCP Configuration for HIA.
Defines configuration settings for MCP server and client.
"""

import os
from typing import Dict, Any, List
from dataclasses import dataclass

@dataclass
class MCPConfig:
    """Configuration for MCP server and client."""
    
    # Server configuration
    server_name: str = "hia-health-agent"
    server_version: str = "1.0.0"
    server_description: str = "Health Insights Agent MCP Server"
    
    # Client configuration
    client_name: str = "hia-streamlit-client"
    client_version: str = "1.0.0"
    
    # Tool configuration
    tools_enabled: List[str] = None
    max_tool_execution_time: int = 30  # seconds
    
    # Resource configuration
    resources_enabled: List[str] = None
    max_resource_size: int = 1024 * 1024  # 1MB
    
    # Rate limiting
    rate_limit_enabled: bool = True
    max_requests_per_minute: int = 60
    max_analyses_per_day: int = 15
    
    # Logging
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    def __post_init__(self):
        if self.tools_enabled is None:
            self.tools_enabled = [
                "health_analysis",
                "pdf_processor", 
                "knowledge_base"
            ]
        
        if self.resources_enabled is None:
            self.resources_enabled = [
                "health_knowledge",
                "analysis_history"
            ]

def get_mcp_config() -> MCPConfig:
    """Get MCP configuration from environment variables or defaults."""
    return MCPConfig(
        server_name=os.getenv("MCP_SERVER_NAME", "hia-health-agent"),
        server_version=os.getenv("MCP_SERVER_VERSION", "1.0.0"),
        server_description=os.getenv("MCP_SERVER_DESCRIPTION", "Health Insights Agent MCP Server"),
        client_name=os.getenv("MCP_CLIENT_NAME", "hia-streamlit-client"),
        client_version=os.getenv("MCP_CLIENT_VERSION", "1.0.0"),
        max_tool_execution_time=int(os.getenv("MCP_MAX_TOOL_EXECUTION_TIME", "30")),
        max_resource_size=int(os.getenv("MCP_MAX_RESOURCE_SIZE", str(1024 * 1024))),
        rate_limit_enabled=os.getenv("MCP_RATE_LIMIT_ENABLED", "true").lower() == "true",
        max_requests_per_minute=int(os.getenv("MCP_MAX_REQUESTS_PER_MINUTE", "60")),
        max_analyses_per_day=int(os.getenv("MCP_MAX_ANALYSES_PER_DAY", "15")),
        log_level=os.getenv("MCP_LOG_LEVEL", "INFO"),
        log_format=os.getenv("MCP_LOG_FORMAT", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    )

# MCP Tool definitions
MCP_TOOLS = {
    "health_analysis": {
        "name": "health_analysis",
        "description": "Analyze health reports and provide medical insights",
        "input_schema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["analyze", "check_rate_limit"],
                    "description": "Action to perform"
                },
                "data": {
                    "type": "object",
                    "description": "Report data to analyze",
                    "properties": {
                        "patient_name": {"type": "string"},
                        "age": {"type": "string"},
                        "gender": {"type": "string"},
                        "report": {"type": "string"}
                    }
                },
                "system_prompt": {
                    "type": "string",
                    "description": "System prompt for analysis"
                }
            },
            "required": ["action"]
        }
    },
    "pdf_processor": {
        "name": "pdf_processor",
        "description": "Extract text and process PDF files",
        "input_schema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["extract_text", "validate_pdf"],
                    "description": "Action to perform"
                },
                "file_path": {
                    "type": "string",
                    "description": "Path to PDF file"
                },
                "max_pages": {
                    "type": "integer",
                    "description": "Maximum pages to process",
                    "default": 50
                }
            },
            "required": ["action", "file_path"]
        }
    },
    "knowledge_base": {
        "name": "knowledge_base",
        "description": "Manage health knowledge base and learning",
        "input_schema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["update", "query", "get_context"],
                    "description": "Action to perform"
                },
                "data": {
                    "type": "object",
                    "description": "Data for knowledge base operation"
                },
                "query": {
                    "type": "string",
                    "description": "Query for knowledge base"
                },
                "context_type": {
                    "type": "string",
                    "enum": ["health_indicators", "patient_profiles", "analysis_patterns"],
                    "description": "Type of context to retrieve"
                }
            },
            "required": ["action"]
        }
    }
}

# MCP Resource definitions
MCP_RESOURCES = {
    "health_knowledge": {
        "uri": "hia://health_knowledge",
        "name": "Health Knowledge",
        "description": "Comprehensive health knowledge base with medical information and guidelines",
        "mime_type": "application/json"
    },
    "analysis_history": {
        "uri": "hia://analysis_history",
        "name": "Analysis History",
        "description": "Historical analysis data and patterns for learning",
        "mime_type": "application/json"
    }
}

def get_tool_definition(tool_name: str) -> Dict[str, Any]:
    """Get tool definition by name."""
    return MCP_TOOLS.get(tool_name, {})

def get_resource_definition(resource_name: str) -> Dict[str, Any]:
    """Get resource definition by name."""
    return MCP_RESOURCES.get(resource_name, {})

def get_all_tools() -> List[Dict[str, Any]]:
    """Get all tool definitions."""
    return list(MCP_TOOLS.values())

def get_all_resources() -> List[Dict[str, Any]]:
    """Get all resource definitions."""
    return list(MCP_RESOURCES.values())
