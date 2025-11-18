"""
Agent-to-Agent communication module using Google's A2A Protocol
"""
from .a2a import A2ACommunicator
from .a2a_protocol import (
    A2AProtocol,
    A2AMessage,
    Task,
    TaskStatus,
    AgentCard,
    Capability,
    TransportProtocol,
    AuthenticationMethod
)
from .agent_cards import (
    get_agent_card,
    AGENT_CARDS,
    create_triage_agent_card,
    create_services_agent_card,
    create_planner_agent_card,
    create_escalation_agent_card,
    create_logger_agent_card
)

__all__ = [
    'A2ACommunicator',
    'A2AProtocol',
    'A2AMessage',
    'Task',
    'TaskStatus',
    'AgentCard',
    'Capability',
    'TransportProtocol',
    'AuthenticationMethod',
    'get_agent_card',
    'AGENT_CARDS',
    'create_triage_agent_card',
    'create_services_agent_card',
    'create_planner_agent_card',
    'create_escalation_agent_card',
    'create_logger_agent_card'
]

