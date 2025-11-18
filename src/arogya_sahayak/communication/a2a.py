"""
Agent-to-Agent (A2A) communication using Google's A2A Protocol
"""
from typing import Dict, Any, Optional, List
from collections import defaultdict

from src.arogya_sahayak.models import TriageResult, FacilityList, FinalPlan, EmergencyAlert
from src.arogya_sahayak.communication.a2a_protocol import (
    A2AProtocol, A2AMessage, Task, TaskStatus, AgentCard
)
from src.arogya_sahayak.communication.agent_cards import get_agent_card


class A2ACommunicator:
    """
    Google A2A Protocol compliant communicator for agent-to-agent communication.
    Implements JSON-RPC based messaging and task management per A2A specification.
    """
    
    def __init__(self):
        # Task registry: task_id -> Task
        self.tasks: Dict[str, Task] = {}
        
        # Message queue: receiver_agent -> List[A2AMessage]
        self.message_queues: Dict[str, List[A2AMessage]] = defaultdict(list)
        
        # Agent cards registry
        self.agent_cards: Dict[str, AgentCard] = {}
        
        # Initialize agent cards
        self._initialize_agent_cards()
    
    def _initialize_agent_cards(self):
        """Initialize agent cards for all agents"""
        agent_names = ["TriageAgent", "LocalServicesAgent", "PlannerAgent", 
                      "EmergencyEscalationAgent", "LoggerAgent"]
        for agent_name in agent_names:
            card = get_agent_card(agent_name)
            if card:
                self.agent_cards[agent_name] = card
    
    def get_agent_card(self, agent_name: str) -> Optional[AgentCard]:
        """Get agent card for an agent"""
        return self.agent_cards.get(agent_name)
    
    def submit_task(self, sender: str, receiver: str, capability_id: str, 
                   parameters: Dict[str, Any]) -> Task:
        """
        Submit a task to another agent using A2A protocol
        
        Args:
            sender: Sending agent name
            receiver: Receiving agent name
            capability_id: Capability to execute
            parameters: Task parameters
        
        Returns:
            Created Task object
        """
        task = Task(
            capability_id=capability_id,
            parameters=parameters,
            sender_agent=sender,
            receiver_agent=receiver,
            status=TaskStatus.PENDING
        )
        
        self.tasks[task.id] = task
        
        # Create and send A2A message
        message = A2AProtocol.create_submit_task_message(sender, receiver, task)
        self.message_queues[receiver].append(message)
        
        return task
    
    def get_task_status(self, task_id: str) -> Optional[Task]:
        """Get task status by task ID"""
        return self.tasks.get(task_id)
    
    def update_task(self, task_id: str, status: TaskStatus, result: Any = None, 
                   error: str = None) -> bool:
        """Update task status"""
        task = self.tasks.get(task_id)
        if not task:
            return False
        
        task.update_status(status, result=result, error=error)
        return True
    
    def send_message(self, sender: str, receiver: str, content: Any) -> A2AMessage:
        """
        Send a message to another agent using A2A protocol
        
        Args:
            sender: Sending agent name
            receiver: Receiving agent name
            content: Message content
        
        Returns:
            Created A2AMessage
        """
        message = A2AProtocol.create_send_message_message(sender, receiver, content)
        self.message_queues[receiver].append(message)
        return message
    
    def receive_messages(self, agent_name: str) -> List[A2AMessage]:
        """Receive all pending messages for an agent"""
        messages = self.message_queues.get(agent_name, [])
        self.message_queues[agent_name] = []  # Clear queue after reading
        return messages
    
    # Convenience methods for backward compatibility and ease of use
    
    def send_triage_result(self, triage_result: TriageResult, target_agent: str = "PlannerAgent"):
        """Send triage result to another agent using A2A protocol"""
        return self.send_message(
            sender="TriageAgent",
            receiver=target_agent,
            content={
                "type": "triage_result",
                "data": triage_result.model_dump()
            }
        )
    
    def send_facility_list(self, facilities: FacilityList, target_agent: str = "PlannerAgent"):
        """Send facility list to another agent using A2A protocol"""
        return self.send_message(
            sender="LocalServicesAgent",
            receiver=target_agent,
            content={
                "type": "facility_list",
                "data": facilities.model_dump()
            }
        )
    
    def send_emergency_alert(self, alert: EmergencyAlert, target_agent: str = "PlannerAgent"):
        """Send emergency alert to another agent using A2A protocol"""
        return self.send_message(
            sender="EmergencyEscalationAgent",
            receiver=target_agent,
            content={
                "type": "emergency_alert",
                "data": alert.model_dump()
            }
        )
    
    def get_triage_result(self, receiving_agent: str = "PlannerAgent") -> Optional[Dict[str, Any]]:
        """Get triage result from messages sent to receiving agent"""
        # Check pending messages without clearing the queue
        pending = self.message_queues.get(receiving_agent, [])
        for msg in pending:
            if isinstance(msg.params.get("content"), dict):
                content = msg.params["content"]
                if content.get("type") == "triage_result":
                    return content.get("data")
        return None
    
    def get_facility_list(self, receiving_agent: str = "PlannerAgent") -> Optional[Dict[str, Any]]:
        """Get facility list from messages sent to receiving agent"""
        # Check pending messages without clearing the queue
        pending = self.message_queues.get(receiving_agent, [])
        for msg in pending:
            if isinstance(msg.params.get("content"), dict):
                content = msg.params["content"]
                if content.get("type") == "facility_list":
                    return content.get("data")
        return None
    
    def get_emergency_alert(self, receiving_agent: str = "PlannerAgent") -> Optional[Dict[str, Any]]:
        """Get emergency alert from messages sent to receiving agent"""
        # Check pending messages without clearing the queue
        pending = self.message_queues.get(receiving_agent, [])
        for msg in pending:
            if isinstance(msg.params.get("content"), dict):
                content = msg.params["content"]
                if content.get("type") == "emergency_alert":
                    return content.get("data")
        return None
    
    def clear_state(self):
        """Clear all tasks and messages"""
        self.tasks.clear()
        self.message_queues.clear()
    
    def get_state(self) -> Dict[str, Any]:
        """Get current state (for debugging)"""
        return {
            "tasks": {task_id: task.model_dump() for task_id, task in self.tasks.items()},
            "message_queues": {
                agent: [msg.model_dump() for msg in messages]
                for agent, messages in self.message_queues.items()
            },
            "agent_cards": {
                name: card.model_dump() for name, card in self.agent_cards.items()
            }
        }

