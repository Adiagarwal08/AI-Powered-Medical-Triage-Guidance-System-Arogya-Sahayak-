"""
Pydantic models for structured outputs
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class TriageLevel(str, Enum):
    """Triage severity levels"""
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class TriageResult(BaseModel):
    """Structured output from Symptom Triage Agent"""
    triage_level: TriageLevel = Field(description="Severity level of the condition")
    likely_condition: str = Field(description="Most likely medical condition")
    recommended_action: str = Field(description="Immediate recommended action")
    red_flags: List[str] = Field(default_factory=list, description="Critical warning signs detected")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence score (0-1)")
    reasoning: str = Field(description="Brief explanation of the assessment")
    
    class Config:
        json_schema_extra = {
            "example": {
                "triage_level": "moderate",
                "likely_condition": "viral fever",
                "recommended_action": "rest, hydration, OTC paracetamol",
                "red_flags": ["fever > 102°F"],
                "confidence": 0.75,
                "reasoning": "Symptoms suggest viral infection. Monitor temperature closely."
            }
        }


class RedFlag(BaseModel):
    """Emergency red flag condition"""
    symptom: str = Field(description="The red flag symptom")
    severity: str = Field(description="Severity level")
    immediate_action: str = Field(description="What to do immediately")
    
    class Config:
        json_schema_extra = {
            "example": {
                "symptom": "Chest pain with shortness of breath",
                "severity": "critical",
                "immediate_action": "Call emergency services (108) immediately"
            }
        }


class FacilityInfo(BaseModel):
    """Information about a medical facility"""
    name: str
    distance: float = Field(description="Distance in kilometers")
    status: str = Field(description="'open' or 'closed'")
    address: Optional[str] = None
    phone: Optional[str] = None
    rating: Optional[float] = None
    map_link: Optional[str] = Field(None, description="OpenStreetMap directions URL")


class FacilityList(BaseModel):
    """List of nearby medical facilities"""
    nearest_24x7_pharmacies: List[FacilityInfo] = Field(default_factory=list)
    nearest_clinics: List[FacilityInfo] = Field(default_factory=list)
    nearest_hospitals: List[FacilityInfo] = Field(default_factory=list)
    location: Optional[Dict[str, float]] = Field(default=None, description="User's location (lat, lng)")


class Facility(BaseModel):
    """Medical facility information (alternative to FacilityInfo)"""
    name: str = Field(description="Facility name")
    distance: float = Field(description="Distance in kilometers")
    status: str = Field(description="Open/Closed status")
    address: Optional[str] = Field(None, description="Facility address")
    phone: Optional[str] = Field(None, description="Contact number")
    type: str = Field(description="Type: pharmacy, clinic, hospital")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Apollo Pharmacy",
                "distance": 1.2,
                "status": "open",
                "address": "123 Main Street",
                "phone": "+91-1234567890",
                "type": "pharmacy"
            }
        }


class FinalPlan(BaseModel):
    """Final actionable plan from Planner Agent"""
    condition: str = Field(description="Identified medical condition")
    guidance: str = Field(description="Detailed guidance and recommendations")
    nearest_facilities: List[FacilityInfo] = Field(default_factory=list, description="Nearby medical facilities")
    emergency_note: Optional[str] = Field(None, description="Emergency instructions if applicable")
    follow_up: Optional[str] = Field(None, description="Follow-up recommendations")
    self_care_steps: List[str] = Field(default_factory=list, description="List of self-care steps")
    
    class Config:
        json_schema_extra = {
            "example": {
                "condition": "Mild fever and throat pain",
                "guidance": "Take paracetamol (500mg), stay hydrated, rest, monitor temperature",
                "nearest_facilities": [
                    {
                        "name": "Apollo Pharmacy",
                        "distance": 1.2,
                        "status": "open",
                        "type": "pharmacy"
                    }
                ],
                "emergency_note": "If fever exceeds 103°F or breathing difficulty, call 108",
                "follow_up": "Monitor for 48 hours. Consult doctor if symptoms worsen."
            }
        }


class EmergencyAlert(BaseModel):
    """Emergency escalation alert"""
    is_emergency: bool = Field(description="Whether this is a critical emergency")
    red_flags_detected: List[str] = Field(default_factory=list)
    immediate_action: str = Field(description="Immediate action required")
    emergency_number: str = Field(default="108", description="Emergency contact number")


class AgentLog(BaseModel):
    """Log entry for agent activities"""
    agent: str = Field(description="Agent name")
    query: Optional[str] = None
    retrieved_docs: List[str] = Field(default_factory=list)
    output: Any = Field(description="Agent output")
    timestamp: str = Field(description="ISO format timestamp")
    duration_ms: Optional[float] = None
    error: Optional[str] = None

