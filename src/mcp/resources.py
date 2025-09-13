"""
MCP Resources implementation for HIA.
Defines resources that can be accessed by MCP clients.
"""

import json
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime

try:
    from mcp.types import Resource, TextContent
except ImportError:
    # Fallback for when MCP is not available
    print("MCP types not available, using mock implementations")
    Resource = None
    TextContent = None

logger = logging.getLogger(__name__)

class BaseResource:
    """Base class for MCP resources."""
    
    def __init__(self, name: str, description: str, uri: str):
        self.name = name
        self.description = description
        self.uri = uri
    
    def get_resource_definition(self) -> Resource:
        """Get resource definition for MCP."""
        return Resource(
            uri=self.uri,
            name=self.name,
            description=self.description,
            mimeType="application/json"
        )
    
    async def get_content(self) -> List[TextContent]:
        """Get resource content."""
        raise NotImplementedError

class HealthKnowledgeResource(BaseResource):
    """Resource for health knowledge and medical information."""
    
    def __init__(self):
        super().__init__(
            name="Health Knowledge",
            description="Comprehensive health knowledge base with medical information and guidelines",
            uri="hia://health_knowledge"
        )
        self.knowledge_data = self._initialize_knowledge_base()
    
    def _initialize_knowledge_base(self) -> Dict[str, Any]:
        """Initialize the health knowledge base."""
        return {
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
                },
                "wbc": {
                    "normal": {"min": 4500, "max": 11000, "unit": "cells/μL"}
                },
                "rbc": {
                    "male": {"min": 4.7, "max": 6.1, "unit": "million cells/μL"},
                    "female": {"min": 4.2, "max": 5.4, "unit": "million cells/μL"}
                },
                "platelet": {
                    "normal": {"min": 150000, "max": 450000, "unit": "platelets/μL"}
                },
                "creatinine": {
                    "male": {"min": 0.7, "max": 1.3, "unit": "mg/dL"},
                    "female": {"min": 0.6, "max": 1.1, "unit": "mg/dL"}
                }
            },
            "health_conditions": {
                "diabetes": {
                    "indicators": ["glucose", "hba1c"],
                    "symptoms": ["excessive thirst", "frequent urination", "fatigue"],
                    "risk_factors": ["family history", "obesity", "sedentary lifestyle"]
                },
                "anemia": {
                    "indicators": ["hemoglobin", "rbc", "hematocrit"],
                    "symptoms": ["fatigue", "weakness", "pale skin"],
                    "risk_factors": ["iron deficiency", "chronic disease", "blood loss"]
                },
                "hyperlipidemia": {
                    "indicators": ["cholesterol", "triglycerides", "hdl", "ldl"],
                    "symptoms": ["often asymptomatic"],
                    "risk_factors": ["diet", "genetics", "diabetes", "obesity"]
                }
            },
            "interpretation_guidelines": {
                "critical_values": {
                    "glucose": {"high": 400, "low": 50},
                    "hemoglobin": {"high": 20, "low": 7},
                    "wbc": {"high": 30000, "low": 2000}
                },
                "trend_analysis": {
                    "improving": "Values moving toward normal range",
                    "worsening": "Values moving away from normal range",
                    "stable": "Values remaining consistent"
                }
            },
            "last_updated": datetime.now().isoformat()
        }
    
    async def get_content(self) -> List[TextContent]:
        """Get health knowledge content."""
        try:
            content = json.dumps(self.knowledge_data, indent=2)
            return [TextContent(type="text", text=content)]
        except Exception as e:
            logger.error(f"Error getting health knowledge content: {e}")
            return [TextContent(type="text", text=f"Error: {str(e)}")]

class AnalysisHistoryResource(BaseResource):
    """Resource for analysis history and patterns."""
    
    def __init__(self):
        super().__init__(
            name="Analysis History",
            description="Historical analysis data and patterns for learning",
            uri="hia://analysis_history"
        )
        self.history_data = {
            "analyses": [],
            "patterns": {},
            "statistics": {
                "total_analyses": 0,
                "common_conditions": {},
                "model_usage": {},
                "accuracy_metrics": {}
            },
            "last_updated": datetime.now().isoformat()
        }
    
    async def get_content(self) -> List[TextContent]:
        """Get analysis history content."""
        try:
            content = json.dumps(self.history_data, indent=2)
            return [TextContent(type="text", text=content)]
        except Exception as e:
            logger.error(f"Error getting analysis history content: {e}")
            return [TextContent(type="text", text=f"Error: {str(e)}")]
    
    def add_analysis(self, analysis_data: Dict[str, Any]):
        """Add new analysis to history."""
        try:
            analysis_entry = {
                "id": len(self.history_data["analyses"]) + 1,
                "timestamp": datetime.now().isoformat(),
                "patient_profile": f"{analysis_data.get('age', 'unknown')}-{analysis_data.get('gender', 'unknown')}",
                "indicators_analyzed": analysis_data.get('indicators', []),
                "conditions_identified": analysis_data.get('conditions', []),
                "model_used": analysis_data.get('model_used', 'unknown'),
                "confidence_score": analysis_data.get('confidence', 0.0)
            }
            
            self.history_data["analyses"].append(analysis_entry)
            self.history_data["statistics"]["total_analyses"] += 1
            
            # Update patterns
            self._update_patterns(analysis_entry)
            
            # Update statistics
            self._update_statistics(analysis_entry)
            
            self.history_data["last_updated"] = datetime.now().isoformat()
            
        except Exception as e:
            logger.error(f"Error adding analysis to history: {e}")
    
    def _update_patterns(self, analysis_entry: Dict[str, Any]):
        """Update analysis patterns."""
        try:
            conditions = analysis_entry.get("conditions_identified", [])
            profile = analysis_entry.get("patient_profile", "")
            
            for condition in conditions:
                if condition not in self.history_data["patterns"]:
                    self.history_data["patterns"][condition] = {
                        "count": 0,
                        "profiles": set(),
                        "indicators": set()
                    }
                
                self.history_data["patterns"][condition]["count"] += 1
                self.history_data["patterns"][condition]["profiles"].add(profile)
                
                # Convert sets to lists for JSON serialization
                self.history_data["patterns"][condition]["profiles"] = list(
                    self.history_data["patterns"][condition]["profiles"]
                )
                
        except Exception as e:
            logger.error(f"Error updating patterns: {e}")
    
    def _update_statistics(self, analysis_entry: Dict[str, Any]):
        """Update analysis statistics."""
        try:
            # Update common conditions
            conditions = analysis_entry.get("conditions_identified", [])
            for condition in conditions:
                if condition not in self.history_data["statistics"]["common_conditions"]:
                    self.history_data["statistics"]["common_conditions"][condition] = 0
                self.history_data["statistics"]["common_conditions"][condition] += 1
            
            # Update model usage
            model_used = analysis_entry.get("model_used", "unknown")
            if model_used not in self.history_data["statistics"]["model_usage"]:
                self.history_data["statistics"]["model_usage"][model_used] = 0
            self.history_data["statistics"]["model_usage"][model_used] += 1
            
        except Exception as e:
            logger.error(f"Error updating statistics: {e}")

class UserSessionResource(BaseResource):
    """Resource for user session data."""
    
    def __init__(self, session_data: Dict[str, Any]):
        super().__init__(
            name="User Session",
            description="Current user session information and state",
            uri=f"hia://user_session/{session_data.get('id', 'unknown')}"
        )
        self.session_data = session_data
    
    async def get_content(self) -> List[TextContent]:
        """Get user session content."""
        try:
            content = json.dumps(self.session_data, indent=2)
            return [TextContent(type="text", text=content)]
        except Exception as e:
            logger.error(f"Error getting user session content: {e}")
            return [TextContent(type="text", text=f"Error: {str(e)}")]
