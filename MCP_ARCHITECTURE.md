# MCP Architecture for HIA

This document describes the Model Context Protocol (MCP) architecture implemented for the Health Insights Agent (HIA).

## Overview

The HIA project has been restructured to use the Model Context Protocol, which provides a standardized way for AI applications to communicate with external tools and resources. This architecture enables better modularity, scalability, and interoperability.

## Architecture Components

### 1. MCP Server (`src/mcp/server.py`)

The MCP server acts as the central hub that exposes tools and resources to MCP clients. It handles:

- **Tool Management**: Exposes health analysis, PDF processing, and knowledge base tools
- **Resource Management**: Provides access to health knowledge and analysis history
- **Protocol Handling**: Manages MCP communication protocol

#### Available Tools:
- `health_analysis`: Analyzes health reports using AI models
- `pdf_processor`: Extracts text and validates PDF files
- `knowledge_base`: Manages health knowledge and learning patterns

#### Available Resources:
- `health_knowledge`: Comprehensive medical knowledge base
- `analysis_history`: Historical analysis data and patterns

### 2. MCP Client (`src/mcp/client.py`)

The MCP client provides a Python interface for communicating with the MCP server. It includes:

- **Synchronous Wrapper**: `HIAMCPClientSync` for easy integration with Streamlit
- **Async Client**: `HIAMCPClient` for advanced async operations
- **Convenience Methods**: Pre-built methods for common HIA operations

### 3. MCP Tools (`src/mcp/tools.py`)

Individual tool implementations that handle specific functionality:

#### HealthAnalysisTool
- Analyzes health reports using AI models
- Implements rate limiting and validation
- Supports multiple analysis actions

#### PDFProcessorTool
- Extracts text from PDF files
- Validates PDF file format and size
- Handles file processing errors

#### KnowledgeBaseTool
- Updates knowledge base with new analysis data
- Queries knowledge base for relevant information
- Manages learning patterns and context

### 4. MCP Resources (`src/mcp/resources.py`)

Resource implementations that provide data access:

#### HealthKnowledgeResource
- Normal ranges for various health indicators
- Health condition definitions and symptoms
- Interpretation guidelines and critical values

#### AnalysisHistoryResource
- Historical analysis data
- Pattern recognition and statistics
- Learning from previous analyses

### 5. MCP Analysis Agent (`src/agents/mcp_analysis_agent.py`)

The main agent that orchestrates MCP communication:

- **Tool Integration**: Uses MCP tools for analysis and processing
- **Resource Access**: Retrieves knowledge and history from MCP resources
- **Rate Limiting**: Implements analysis limits and timeouts
- **Context Learning**: Builds enhanced prompts using MCP resources

## Configuration

### MCP Configuration (`src/mcp/config.py`)

Centralized configuration for MCP components:

```python
@dataclass
class MCPConfig:
    server_name: str = "hia-health-agent"
    server_version: str = "1.0.0"
    max_tool_execution_time: int = 30
    rate_limit_enabled: bool = True
    max_analyses_per_day: int = 15
    # ... more configuration options
```

### Environment Variables

- `MCP_SERVER_NAME`: Name of the MCP server
- `MCP_SERVER_VERSION`: Version of the MCP server
- `MCP_MAX_TOOL_EXECUTION_TIME`: Maximum time for tool execution
- `MCP_RATE_LIMIT_ENABLED`: Enable/disable rate limiting
- `MCP_MAX_ANALYSES_PER_DAY`: Daily analysis limit

## Usage

### Starting the MCP Server

```bash
python start_mcp_server.py
```

### Using MCP Client in Streamlit

```python
from agents.mcp_analysis_agent import MCPAnalysisAgent

# Initialize MCP agent
mcp_agent = MCPAnalysisAgent()

# Analyze a health report
result = mcp_agent.analyze_report({
    "patient_name": "John Doe",
    "age": "35",
    "gender": "Male",
    "report": "Blood test results..."
}, system_prompt)

# Process a PDF
pdf_result = mcp_agent.process_pdf("path/to/report.pdf")

# Update knowledge base
mcp_agent.update_knowledge_base(analysis_data)
```

### MCP Configuration File

The `mcp_config.json` file defines the MCP server configuration:

```json
{
  "mcpServers": {
    "hia-health-agent": {
      "command": "python",
      "args": ["start_mcp_server.py"],
      "env": {
        "PYTHONPATH": "src"
      }
    }
  }
}
```

## Benefits of MCP Architecture

### 1. Modularity
- Clear separation of concerns
- Independent tool and resource development
- Easy to add new capabilities

### 2. Scalability
- Tools can be distributed across multiple servers
- Resources can be shared across applications
- Horizontal scaling capabilities

### 3. Interoperability
- Standardized protocol for AI tool communication
- Easy integration with other MCP-compatible applications
- Future-proof architecture

### 4. Maintainability
- Centralized configuration
- Clear interfaces between components
- Easier testing and debugging

### 5. Extensibility
- Easy to add new tools and resources
- Plugin-like architecture
- Community contributions

## Migration from Legacy Architecture

The MCP architecture maintains backward compatibility while providing enhanced capabilities:

1. **Legacy AI Service**: Replaced by MCP tools
2. **Analysis Agent**: Enhanced with MCP client integration
3. **Model Manager**: Integrated into MCP tools
4. **Knowledge Base**: Moved to MCP resources

## Future Enhancements

1. **Distributed Tools**: Deploy tools across multiple servers
2. **Resource Caching**: Implement caching for better performance
3. **Tool Composition**: Chain multiple tools together
4. **Real-time Updates**: Live updates to resources and tools
5. **Security**: Enhanced authentication and authorization

## Troubleshooting

### Common Issues

1. **MCP Server Not Starting**: Check Python path and dependencies
2. **Tool Execution Errors**: Verify tool configuration and permissions
3. **Resource Access Issues**: Ensure resource URIs are correct
4. **Rate Limiting**: Check rate limit configuration

### Debug Mode

Enable debug logging by setting the environment variable:
```bash
export MCP_LOG_LEVEL=DEBUG
```

## Contributing

When adding new tools or resources:

1. Implement the base class (`BaseTool` or `BaseResource`)
2. Add configuration to `mcp_config.py`
3. Register in the MCP server
4. Update documentation
5. Add tests

## References

- [Model Context Protocol Documentation](https://modelcontextprotocol.io)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [HIA Project Repository](https://github.com/harshhh28/hia)
