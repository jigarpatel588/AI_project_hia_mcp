"""
MCP Tools implementation for HIA.
Defines tools that can be called by MCP clients.
"""

import json
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime

try:
    from mcp.types import Tool, TextContent
except ImportError:
    # Fallback for when MCP is not available
    print("MCP types not available, using mock implementations")
    Tool = None
    TextContent = None

try:
    from ..agents.model_manager import ModelManager
    from ..utils.pdf_extractor import PDFExtractor
    from ..utils.validators import validate_report_data
except ImportError:
    # Fallback for when running as standalone
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    from agents.model_manager import ModelManager
    from utils.pdf_extractor import PDFExtractor
    from utils.validators import validate_report_data

logger = logging.getLogger(__name__)

class BaseTool:
    """Base class for MCP tools."""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    def get_tool_definition(self) -> Tool:
        """Get tool definition for MCP."""
        return Tool(
            name=self.name,
            description=self.description,
            inputSchema=self.get_input_schema()
        )
    
    def get_input_schema(self) -> Dict[str, Any]:
        """Get input schema for the tool."""
        return {
            "type": "object",
            "properties": {},
            "required": []
        }
    
    async def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the tool with given arguments."""
        raise NotImplementedError

class HealthAnalysisTool(BaseTool):
    """Tool for health report analysis."""
    
    def __init__(self, model_manager: ModelManager):
        super().__init__(
            name="health_analysis",
            description="Analyze health reports and provide medical insights"
        )
        self.model_manager = model_manager
    
    def get_input_schema(self) -> Dict[str, Any]:
        return {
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
    
    async def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        action = arguments.get("action")
        
        if action == "analyze":
            return await self._analyze_report(arguments)
        elif action == "check_rate_limit":
            return await self._check_rate_limit()
        else:
            return {"error": f"Unknown action: {action}"}
    
    async def _analyze_report(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze a health report."""
        try:
            data = arguments.get("data", {})
            system_prompt = arguments.get("system_prompt", "")
            
            # Validate data
            validation_result = validate_report_data(data)
            if not validation_result["valid"]:
                return {
                    "success": False,
                    "error": f"Invalid data: {validation_result['error']}"
                }
            
            # Generate analysis using model manager
            result = self.model_manager.generate_analysis(data, system_prompt)
            
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing report: {e}")
            return {"success": False, "error": str(e)}
    
    async def _check_rate_limit(self) -> Dict[str, Any]:
        """Check rate limit status."""
        # This would integrate with the existing rate limiting logic
        return {
            "success": True,
            "can_analyze": True,
            "remaining_analyses": 15,
            "reset_time": datetime.now().isoformat()
        }

class PDFProcessorTool(BaseTool):
    """Tool for PDF processing and text extraction."""
    
    def __init__(self):
        super().__init__(
            name="pdf_processor",
            description="Extract text and process PDF files"
        )
        self.pdf_extractor = PDFExtractor()
    
    def get_input_schema(self) -> Dict[str, Any]:
        return {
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
    
    async def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        action = arguments.get("action")
        file_path = arguments.get("file_path")
        max_pages = arguments.get("max_pages", 50)
        
        if action == "extract_text":
            return await self._extract_text(file_path, max_pages)
        elif action == "validate_pdf":
            return await self._validate_pdf(file_path)
        else:
            return {"error": f"Unknown action: {action}"}
    
    async def _extract_text(self, file_path: str, max_pages: int) -> Dict[str, Any]:
        """Extract text from PDF."""
        try:
            result = self.pdf_extractor.extract_text(file_path, max_pages)
            return {
                "success": True,
                "text": result.get("text", ""),
                "pages_processed": result.get("pages_processed", 0),
                "file_size": result.get("file_size", 0)
            }
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            return {"success": False, "error": str(e)}
    
    async def _validate_pdf(self, file_path: str) -> Dict[str, Any]:
        """Validate PDF file."""
        try:
            result = self.pdf_extractor.validate_pdf(file_path)
            return {
                "success": True,
                "valid": result.get("valid", False),
                "file_size": result.get("file_size", 0),
                "pages": result.get("pages", 0)
            }
        except Exception as e:
            logger.error(f"Error validating PDF: {e}")
            return {"success": False, "error": str(e)}

class KnowledgeBaseTool(BaseTool):
    """Tool for knowledge base operations."""
    
    def __init__(self):
        super().__init__(
            name="knowledge_base",
            description="Manage health knowledge base and learning"
        )
        self.knowledge_base = {}
    
    def get_input_schema(self) -> Dict[str, Any]:
        return {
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
    
    async def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        action = arguments.get("action")
        
        if action == "update":
            return await self._update_knowledge_base(arguments.get("data", {}))
        elif action == "query":
            return await self._query_knowledge_base(arguments.get("query", ""))
        elif action == "get_context":
            return await self._get_context(arguments.get("context_type", ""))
        else:
            return {"error": f"Unknown action: {action}"}
    
    async def _update_knowledge_base(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update knowledge base with new data."""
        try:
            # Extract key health indicators and analysis patterns
            if "report" in data and "analysis" in data:
                report_text = data["report"].lower()
                analysis = data["analysis"]
                
                # Extract health indicators
                indicators = [
                    "hemoglobin", "glucose", "cholesterol", "triglycerides",
                    "hdl", "ldl", "wbc", "rbc", "platelet", "creatinine"
                ]
                
                for indicator in indicators:
                    if indicator in report_text and indicator in analysis.lower():
                        if indicator not in self.knowledge_base:
                            self.knowledge_base[indicator] = []
                        
                        # Store analysis snippet
                        lines = analysis.split('\n')
                        relevant_lines = [l for l in lines if indicator in l.lower()]
                        if relevant_lines:
                            self.knowledge_base[indicator].append({
                                "analysis": relevant_lines[0],
                                "timestamp": datetime.now().isoformat(),
                                "patient_profile": f"{data.get('age', 'unknown')}-{data.get('gender', 'unknown')}"
                            })
                            
                            # Limit knowledge base size
                            if len(self.knowledge_base[indicator]) > 10:
                                self.knowledge_base[indicator] = self.knowledge_base[indicator][-10:]
            
            return {"success": True, "updated": True}
            
        except Exception as e:
            logger.error(f"Error updating knowledge base: {e}")
            return {"success": False, "error": str(e)}
    
    async def _query_knowledge_base(self, query: str) -> Dict[str, Any]:
        """Query knowledge base."""
        try:
            query_lower = query.lower()
            results = []
            
            for indicator, entries in self.knowledge_base.items():
                if indicator in query_lower:
                    results.extend(entries)
            
            return {
                "success": True,
                "results": results,
                "count": len(results)
            }
            
        except Exception as e:
            logger.error(f"Error querying knowledge base: {e}")
            return {"success": False, "error": str(e)}
    
    async def _get_context(self, context_type: str) -> Dict[str, Any]:
        """Get context from knowledge base."""
        try:
            if context_type == "health_indicators":
                return {
                    "success": True,
                    "context": list(self.knowledge_base.keys()),
                    "type": "health_indicators"
                }
            elif context_type == "patient_profiles":
                profiles = set()
                for entries in self.knowledge_base.values():
                    for entry in entries:
                        profiles.add(entry.get("patient_profile", ""))
                return {
                    "success": True,
                    "context": list(profiles),
                    "type": "patient_profiles"
                }
            elif context_type == "analysis_patterns":
                patterns = []
                for indicator, entries in self.knowledge_base.items():
                    for entry in entries:
                        patterns.append({
                            "indicator": indicator,
                            "pattern": entry.get("analysis", ""),
                            "profile": entry.get("patient_profile", "")
                        })
                return {
                    "success": True,
                    "context": patterns,
                    "type": "analysis_patterns"
                }
            else:
                return {"success": False, "error": f"Unknown context type: {context_type}"}
                
        except Exception as e:
            logger.error(f"Error getting context: {e}")
            return {"success": False, "error": str(e)}
