"""
MCP-based Analysis Agent for HIA.
Uses Model Context Protocol for communication and tool management.
"""

import logging
from typing import Any, Dict, Optional
from datetime import datetime, timedelta

from hia_mcp.client import HIAMCPClientSync

logger = logging.getLogger(__name__)

class MCPAnalysisAgent:
    """
    MCP-based agent responsible for managing report analysis, rate limiting,
    and implementing in-context learning from previous analyses.
    """
    
    def __init__(self):
        # Inline defaults to avoid importing removed config module
        self._rate_limit_enabled = True
        self._max_analyses_per_day = 15
        self.mcp_client = HIAMCPClientSync()
        self._init_state()
        
    def _init_state(self):
        """Initialize analysis-related state variables."""
        # This would typically be stored in a session or database
        self.analysis_count = 0
        self.last_analysis = datetime.now()
        self.analysis_limit = self._max_analyses_per_day
        self.models_used = {}
        self.knowledge_base = {}
        
    def check_rate_limit(self) -> tuple[bool, Optional[str]]:
        """Check if user has reached their analysis limit."""
        if not self._rate_limit_enabled:
            return True, None
            
        # Calculate time until reset
        time_until_reset = timedelta(days=1) - (datetime.now() - self.last_analysis)
        hours, remainder = divmod(time_until_reset.seconds, 3600)
        minutes, _ = divmod(remainder, 60)
        
        # Reset counter after 24 hours
        if time_until_reset.days < 0:
            self.analysis_count = 0
            self.last_analysis = datetime.now()
            return True, None
        
        # Check if limit reached
        if self.analysis_count >= self.analysis_limit:
            error_msg = f"Daily limit reached. Reset in {hours}h {minutes}m"
            return False, error_msg
        return True, None

    def analyze_report(self, data: Dict[str, Any], system_prompt: str, check_only: bool = False) -> Dict[str, Any]:
        """
        Analyze report data using MCP tools and in-context learning.
        
        Args:
            data: Report data to analyze
            system_prompt: Base system prompt
            check_only: If True, only check rate limit without generating analysis
        """
        can_analyze, error_msg = self.check_rate_limit()
        if not can_analyze:
            return {"success": False, "error": error_msg}
        
        if check_only:
            return {"success": can_analyze, "error": error_msg}
        
        try:
            # Connect to MCP server if not already connected
            if not self.mcp_client.client._connected:
                self.mcp_client.connect()
            
            # Process data before sending to MCP
            processed_data = self._preprocess_data(data)
            
            # Enhance prompt with in-context learning
            enhanced_prompt = self._build_enhanced_prompt(system_prompt, processed_data)
            
            # Use MCP tool for analysis
            result = self.mcp_client.analyze_health_report({
                "data": processed_data,
                "system_prompt": enhanced_prompt
            })
            
            if result.get("success"):
                # Update analytics and learning systems
                self._update_analytics(result)
                self._update_knowledge_base(processed_data, result.get("content", ""))
            
            return result
            
        except Exception as e:
            logger.error(f"Error in MCP analysis: {e}")
            return {"success": False, "error": str(e)}
    
    def process_pdf(self, pdf_path: str, max_pages: int = 50) -> Dict[str, Any]:
        """Process PDF file using MCP tools."""
        try:
            if not self.mcp_client.client._connected:
                self.mcp_client.connect()
            
            result = self.mcp_client.process_pdf(pdf_path)
            return result
            
        except Exception as e:
            logger.error(f"Error processing PDF with MCP: {e}")
            return {"success": False, "error": str(e)}
    
    def update_knowledge_base(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update knowledge base using MCP tools."""
        try:
            if not self.mcp_client.client._connected:
                self.mcp_client.connect()
            
            result = self.mcp_client.update_knowledge_base(data)
            return result
            
        except Exception as e:
            logger.error(f"Error updating knowledge base with MCP: {e}")
            return {"success": False, "error": str(e)}
    
    def get_health_knowledge(self) -> Dict[str, Any]:
        """Get health knowledge from MCP resources."""
        try:
            if not self.mcp_client.client._connected:
                self.mcp_client.connect()
            
            result = self.mcp_client.get_health_knowledge()
            return result
            
        except Exception as e:
            logger.error(f"Error getting health knowledge from MCP: {e}")
            return {"success": False, "error": str(e)}
    
    def get_analysis_history(self) -> Dict[str, Any]:
        """Get analysis history from MCP resources."""
        try:
            if not self.mcp_client.client._connected:
                self.mcp_client.connect()
            
            result = self.mcp_client.get_analysis_history()
            return result
            
        except Exception as e:
            logger.error(f"Error getting analysis history from MCP: {e}")
            return {"success": False, "error": str(e)}
    
    def _update_analytics(self, result: Dict[str, Any]):
        """Update analytics after successful analysis."""
        self.analysis_count += 1
        self.last_analysis = datetime.now()
        
        # Track which models are being used
        model_used = result.get("model_used", "unknown")
        if model_used in self.models_used:
            self.models_used[model_used] += 1
        else:
            self.models_used[model_used] = 1
    
    def _update_knowledge_base(self, data: Dict[str, Any], analysis: str):
        """
        Update knowledge base with new analysis results for in-context learning.
        Uses MCP tools for knowledge base management.
        """
        try:
            if not isinstance(data, dict) or 'report' not in data:
                return
            
            # Use MCP tool to update knowledge base
            self.mcp_client.update_knowledge_base({
                "report": data.get("report", ""),
                "analysis": analysis,
                "age": data.get("age", ""),
                "gender": data.get("gender", ""),
                "timestamp": datetime.now().isoformat()
            })
            
        except Exception as e:
            logger.error(f"Error updating knowledge base: {e}")
    
    def _build_enhanced_prompt(self, system_prompt: str, data: Dict[str, Any]) -> str:
        """
        Build an enhanced prompt using in-context learning from MCP resources.
        """
        enhanced_prompt = system_prompt
        
        try:
            # Get health knowledge context
            health_knowledge = self.get_health_knowledge()
            if health_knowledge.get("success"):
                knowledge_content = health_knowledge.get("content", {})
                if isinstance(knowledge_content, str):
                    import json
                    try:
                        knowledge_data = json.loads(knowledge_content)
                        kb_context = self._extract_knowledge_context(knowledge_data, data)
                        if kb_context:
                            enhanced_prompt += "\n\n## Relevant Health Knowledge\n" + kb_context
                    except json.JSONDecodeError:
                        pass
            
            # Get analysis history context
            analysis_history = self.get_analysis_history()
            if analysis_history.get("success"):
                history_content = analysis_history.get("content", {})
                if isinstance(history_content, str):
                    import json
                    try:
                        history_data = json.loads(history_content)
                        history_context = self._extract_history_context(history_data, data)
                        if history_context:
                            enhanced_prompt += "\n\n## Relevant Analysis Patterns\n" + history_context
                    except json.JSONDecodeError:
                        pass
            
        except Exception as e:
            logger.error(f"Error building enhanced prompt: {e}")
        
        return enhanced_prompt
    
    def _extract_knowledge_context(self, knowledge_data: Dict[str, Any], data: Dict[str, Any]) -> str:
        """Extract relevant context from health knowledge."""
        try:
            report_text = data.get('report', '').lower()
            context_items = []
            
            # Check normal ranges
            normal_ranges = knowledge_data.get("normal_ranges", {})
            for indicator, ranges in normal_ranges.items():
                if indicator in report_text:
                    context_items.append(f"- {indicator}: {ranges}")
            
            # Check health conditions
            health_conditions = knowledge_data.get("health_conditions", {})
            for condition, info in health_conditions.items():
                indicators = info.get("indicators", [])
                for indicator in indicators:
                    if indicator in report_text:
                        context_items.append(f"- {condition}: {info.get('symptoms', [])}")
            
            return "\n".join(context_items[:5]) if context_items else ""
            
        except Exception as e:
            logger.error(f"Error extracting knowledge context: {e}")
            return ""
    
    def _extract_history_context(self, history_data: Dict[str, Any], data: Dict[str, Any]) -> str:
        """Extract relevant context from analysis history."""
        try:
            report_text = data.get('report', '').lower()
            context_items = []
            
            # Check patterns
            patterns = history_data.get("patterns", {})
            for condition, pattern_info in patterns.items():
                if condition.lower() in report_text:
                    count = pattern_info.get("count", 0)
                    context_items.append(f"- {condition}: Found in {count} previous analyses")
            
            return "\n".join(context_items[:3]) if context_items else ""
            
        except Exception as e:
            logger.error(f"Error extracting history context: {e}")
            return ""
    
    def _preprocess_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Pre-process data before sending to MCP tools."""
        if isinstance(data, dict):
            # Extract only necessary information to reduce token usage
            processed = {
                "patient_name": data.get("patient_name", ""),
                "age": data.get("age", ""),
                "gender": data.get("gender", ""),
                "report": data.get("report", "")
            }
            return processed
        return data
    
    def disconnect(self):
        """Disconnect from MCP server."""
        try:
            self.mcp_client.disconnect()
        except Exception as e:
            logger.error(f"Error disconnecting from MCP: {e}")
    
    def __del__(self):
        """Cleanup on destruction."""
        try:
            self.disconnect()
        except:
            pass
