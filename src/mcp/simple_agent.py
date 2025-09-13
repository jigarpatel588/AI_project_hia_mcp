"""
Simplified MCP-based Analysis Agent for HIA.
This version works without the full MCP server implementation.
"""

import logging
import os
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta

try:
    from ..agents.model_manager import ModelManager
    from ..mcp.config import get_mcp_config
except ImportError:
    # Fallback for when running as standalone
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    from agents.model_manager import ModelManager
    from mcp.config import get_mcp_config

logger = logging.getLogger(__name__)

class SimpleMCPAnalysisAgent:
    """
    Simplified MCP-based agent that provides the same interface
    without requiring the full MCP server implementation.
    """
    
    def __init__(self):
        self.config = get_mcp_config()
        self.model_manager = ModelManager()
        self._init_state()
        
    def _init_state(self):
        """Initialize analysis-related state variables."""
        self.analysis_count = 0
        self.last_analysis = datetime.now()
        self.analysis_limit = self.config.max_analyses_per_day
        self.models_used = {}
        self.knowledge_base = {}
        
    def check_rate_limit(self) -> tuple[bool, Optional[str]]:
        """Check if user has reached their analysis limit."""
        if not self.config.rate_limit_enabled:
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
        Analyze report data using the model manager directly.
        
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
            # Process data before sending to model
            processed_data = self._preprocess_data(data)
            
            # Enhance prompt with in-context learning
            enhanced_prompt = self._build_enhanced_prompt(system_prompt, processed_data)
            
            # Generate analysis using model manager
            result = self.model_manager.generate_analysis(processed_data, enhanced_prompt)
            
            if result.get("success"):
                # Update analytics and learning systems
                self._update_analytics(result)
                self._update_knowledge_base(processed_data, result.get("content", ""))
            
            return result
            
        except Exception as e:
            logger.error(f"Error in analysis: {e}")
            return {"success": False, "error": str(e)}
    
    def process_pdf(self, pdf_path: str, max_pages: int = 50) -> Dict[str, Any]:
        """Process PDF file using PDF extractor."""
        try:
            try:
                from ..utils.pdf_extractor import extract_text_from_pdf
            except ImportError:
                from utils.pdf_extractor import extract_text_from_pdf
            
            # For file path, we need to create a file-like object
            # This is a simplified version for testing
            import io
            with open(pdf_path, 'rb') as f:
                # Create a file-like object
                file_obj = io.BytesIO(f.read())
                file_obj.name = pdf_path
                
                result = extract_text_from_pdf(file_obj)
                
                if isinstance(result, str) and result.startswith(("File size exceeds", "Invalid file type", "Error validating")):
                    return {"success": False, "error": result}
                
                return {
                    "success": True,
                    "text": result,
                    "pages_processed": 1,  # Simplified
                    "file_size": os.path.getsize(pdf_path) if os.path.exists(pdf_path) else 0
                }
                
        except Exception as e:
            logger.error(f"Error processing PDF: {e}")
            return {"success": False, "error": str(e)}
    
    def update_knowledge_base(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update knowledge base with new data."""
        try:
            if not isinstance(data, dict) or 'report' not in data:
                return {"success": False, "error": "Invalid data format"}
            
            # Extract key health indicators and analysis patterns
            report_text = data["report"].lower()
            analysis = data.get("analysis", "")
            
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
    
    def get_health_knowledge(self) -> Dict[str, Any]:
        """Get health knowledge from built-in knowledge base."""
        try:
            knowledge_data = {
                "normal_ranges": {
                    "hemoglobin": {
                        "male": {"min": 13.8, "max": 17.2, "unit": "g/dL"},
                        "female": {"min": 12.1, "max": 15.1, "unit": "g/dL"}
                    },
                    "glucose": {
                        "fasting": {"min": 70, "max": 100, "unit": "mg/dL"},
                        "random": {"min": 70, "max": 140, "unit": "mg/dL"}
                    },
                    "cholesterol": {
                        "total": {"min": 0, "max": 200, "unit": "mg/dL"},
                        "hdl": {"min": 40, "max": 100, "unit": "mg/dL"},
                        "ldl": {"min": 0, "max": 100, "unit": "mg/dL"}
                    }
                },
                "health_conditions": {
                    "diabetes": {
                        "indicators": ["glucose", "hba1c"],
                        "symptoms": ["excessive thirst", "frequent urination", "fatigue"]
                    },
                    "anemia": {
                        "indicators": ["hemoglobin", "rbc"],
                        "symptoms": ["fatigue", "weakness", "pale skin"]
                    }
                },
                "last_updated": datetime.now().isoformat()
            }
            
            return {"success": True, "content": knowledge_data}
            
        except Exception as e:
            logger.error(f"Error getting health knowledge: {e}")
            return {"success": False, "error": str(e)}
    
    def get_analysis_history(self) -> Dict[str, Any]:
        """Get analysis history."""
        try:
            history_data = {
                "analyses": [],
                "patterns": {},
                "statistics": {
                    "total_analyses": self.analysis_count,
                    "common_conditions": {},
                    "model_usage": self.models_used,
                    "accuracy_metrics": {}
                },
                "last_updated": datetime.now().isoformat()
            }
            
            return {"success": True, "content": history_data}
            
        except Exception as e:
            logger.error(f"Error getting analysis history: {e}")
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
        """Update knowledge base with new analysis results."""
        try:
            if not isinstance(data, dict) or 'report' not in data:
                return
            
            # Use the update_knowledge_base method
            self.update_knowledge_base({
                "report": data.get("report", ""),
                "analysis": analysis,
                "age": data.get("age", ""),
                "gender": data.get("gender", ""),
                "timestamp": datetime.now().isoformat()
            })
            
        except Exception as e:
            logger.error(f"Error updating knowledge base: {e}")
    
    def _build_enhanced_prompt(self, system_prompt: str, data: Dict[str, Any]) -> str:
        """Build an enhanced prompt using in-context learning."""
        enhanced_prompt = system_prompt
        
        try:
            # Get health knowledge context
            health_knowledge = self.get_health_knowledge()
            if health_knowledge.get("success"):
                knowledge_data = health_knowledge.get("content", {})
                kb_context = self._extract_knowledge_context(knowledge_data, data)
                if kb_context:
                    enhanced_prompt += "\n\n## Relevant Health Knowledge\n" + kb_context
            
            # Get analysis history context
            analysis_history = self.get_analysis_history()
            if analysis_history.get("success"):
                history_data = analysis_history.get("content", {})
                history_context = self._extract_history_context(history_data, data)
                if history_context:
                    enhanced_prompt += "\n\n## Relevant Analysis Patterns\n" + history_context
            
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
        """Pre-process data before sending to model."""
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
        """Disconnect method for compatibility."""
        pass
    
    def __del__(self):
        """Cleanup on destruction."""
        try:
            self.disconnect()
        except:
            pass
