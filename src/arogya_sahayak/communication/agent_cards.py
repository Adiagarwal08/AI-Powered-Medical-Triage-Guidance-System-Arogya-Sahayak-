"""
Agent Cards for Arogya Sahayak agents following Google A2A protocol
"""
from src.arogya_sahayak.communication.a2a_protocol import (
    AgentCard, Capability, CapabilityParameter, TransportProtocol, AuthenticationMethod
)


def create_triage_agent_card() -> AgentCard:
    """Create AgentCard for TriageAgent"""
    return AgentCard(
        name="TriageAgent",
        version="1.0.0",
        description="Medical symptom triage agent that assesses patient symptoms and provides triage level assessment",
        capabilities=[
            Capability(
                id="assess_symptoms",
                name="Assess Symptoms",
                description="Assesses patient symptoms and provides structured triage result with severity level",
                parameters=CapabilityParameter(
                    type="object",
                    properties={
                        "symptoms": {
                            "type": "string",
                            "description": "Patient symptom description"
                        },
                        "user_responses": {
                            "type": "object",
                            "description": "Additional responses to follow-up questions"
                        }
                    },
                    required=["symptoms"]
                ),
                returns={
                    "type": "object",
                    "properties": {
                        "triage_level": {"type": "string"},
                        "likely_condition": {"type": "string"},
                        "recommended_action": {"type": "string"},
                        "red_flags": {"type": "array"},
                        "confidence": {"type": "number"},
                        "reasoning": {"type": "string"}
                    }
                }
            )
        ],
        transport=[TransportProtocol.HTTP],
        authentication=AuthenticationMethod.NONE,
        metadata={
            "framework": "CrewAI",
            "uses_rag": True,
            "domain": "medical_triage"
        }
    )


def create_services_agent_card() -> AgentCard:
    """Create AgentCard for LocalServicesAgent"""
    return AgentCard(
        name="LocalServicesAgent",
        version="1.0.0",
        description="Local services agent that finds nearby medical facilities (pharmacies, clinics, hospitals)",
        capabilities=[
            Capability(
                id="find_nearby_facilities",
                name="Find Nearby Facilities",
                description="Finds nearby medical facilities based on location",
                parameters=CapabilityParameter(
                    type="object",
                    properties={
                        "location": {
                            "type": "object",
                            "properties": {
                                "lat": {"type": "number"},
                                "lng": {"type": "number"}
                            },
                            "required": ["lat", "lng"]
                        },
                        "radius": {
                            "type": "number",
                            "description": "Search radius in meters",
                            "default": 5000
                        }
                    },
                    required=["location"]
                ),
                returns={
                    "type": "object",
                    "properties": {
                        "nearest_24x7_pharmacies": {"type": "array"},
                        "nearest_clinics": {"type": "array"},
                        "nearest_hospitals": {"type": "array"},
                        "location": {"type": "object"}
                    }
                }
            )
        ],
        transport=[TransportProtocol.HTTP],
        authentication=AuthenticationMethod.NONE,
        metadata={
            "framework": "ADK",
            "maps_service": "OpenStreetMap",
            "domain": "location_services"
        }
    )


def create_planner_agent_card() -> AgentCard:
    """Create AgentCard for PlannerAgent"""
    return AgentCard(
        name="PlannerAgent",
        version="1.0.0",
        description="Decision and action planner agent that creates comprehensive medical action plans",
        capabilities=[
            Capability(
                id="create_plan",
                name="Create Action Plan",
                description="Creates a comprehensive actionable plan from triage results and facility data",
                parameters=CapabilityParameter(
                    type="object",
                    properties={
                        "triage_result": {
                            "type": "object",
                            "description": "Triage result from TriageAgent"
                        },
                        "facilities": {
                            "type": "object",
                            "description": "Facility list from LocalServicesAgent"
                        }
                    },
                    required=["triage_result", "facilities"]
                ),
                returns={
                    "type": "object",
                    "properties": {
                        "condition": {"type": "string"},
                        "guidance": {"type": "string"},
                        "nearest_facilities": {"type": "array"},
                        "emergency_note": {"type": "string"},
                        "follow_up": {"type": "string"},
                        "self_care_steps": {"type": "array"}
                    }
                }
            )
        ],
        transport=[TransportProtocol.HTTP],
        authentication=AuthenticationMethod.NONE,
        metadata={
            "framework": "CrewAI",
            "uses_rag": True,
            "domain": "medical_planning"
        }
    )


def create_escalation_agent_card() -> AgentCard:
    """Create AgentCard for EmergencyEscalationAgent"""
    return AgentCard(
        name="EmergencyEscalationAgent",
        version="1.0.0",
        description="Emergency escalation agent that detects critical conditions and triggers emergency alerts",
        capabilities=[
            Capability(
                id="check_emergency",
                name="Check Emergency",
                description="Checks if emergency escalation is needed based on triage result",
                parameters=CapabilityParameter(
                    type="object",
                    properties={
                        "triage_result": {
                            "type": "object",
                            "description": "Triage result from TriageAgent"
                        }
                    },
                    required=["triage_result"]
                ),
                returns={
                    "type": "object",
                    "properties": {
                        "is_emergency": {"type": "boolean"},
                        "red_flags_detected": {"type": "array"},
                        "immediate_action": {"type": "string"},
                        "emergency_number": {"type": "string"}
                    }
                }
            )
        ],
        transport=[TransportProtocol.HTTP],
        authentication=AuthenticationMethod.NONE,
        metadata={
            "framework": "LangChain",
            "domain": "emergency_management"
        }
    )


def create_logger_agent_card() -> AgentCard:
    """Create AgentCard for LoggerAgent"""
    return AgentCard(
        name="LoggerAgent",
        version="1.0.0",
        description="Logger and monitor agent that tracks system activities and performance",
        capabilities=[
            Capability(
                id="log_activity",
                name="Log Activity",
                description="Logs agent activity with structured data",
                parameters=CapabilityParameter(
                    type="object",
                    properties={
                        "agent": {"type": "string"},
                        "query": {"type": "string"},
                        "output": {"type": "object"},
                        "timestamp": {"type": "string"},
                        "duration_ms": {"type": "number"},
                        "error": {"type": "string"}
                    },
                    required=["agent"]
                ),
                returns={
                    "type": "object",
                    "properties": {
                        "success": {"type": "boolean"},
                        "log_id": {"type": "string"}
                    }
                }
            )
        ],
        transport=[TransportProtocol.HTTP],
        authentication=AuthenticationMethod.NONE,
        metadata={
            "framework": "ADK",
            "domain": "logging_monitoring"
        }
    )


# Registry of all agent cards
AGENT_CARDS = {
    "TriageAgent": create_triage_agent_card(),
    "LocalServicesAgent": create_services_agent_card(),
    "PlannerAgent": create_planner_agent_card(),
    "EmergencyEscalationAgent": create_escalation_agent_card(),
    "LoggerAgent": create_logger_agent_card()
}


def get_agent_card(agent_name: str) -> AgentCard:
    """Get agent card by name"""
    return AGENT_CARDS.get(agent_name)

