"""
Google A2A (Agent-to-Agent) Protocol Implementation
Based on Google's A2A protocol specification
"""
import json
import uuid
from typing import Dict, Any, List, Optional, Union
from enum import Enum
from datetime import datetime
from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    """Task status enumeration per A2A protocol"""
    PENDING = "pending"
    WORKING = "working"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TransportProtocol(str, Enum):
    """Supported transport protocols"""
    HTTP = "http"
    HTTPS = "https"
    GRPC = "grpc"


class AuthenticationMethod(str, Enum):
    """Authentication methods"""
    API_KEY = "api_key"
    OAUTH2 = "oauth2"
    NONE = "none"


class CapabilityParameter(BaseModel):
    """Parameter definition for a capability"""
    type: str = Field(description="Parameter type (string, number, object, etc.)")
    properties: Optional[Dict[str, Any]] = None
    required: Optional[List[str]] = None
    description: Optional[str] = None


class Capability(BaseModel):
    """Agent capability definition"""
    id: str = Field(description="Unique capability identifier")
    name: str = Field(description="Human-readable capability name")
    description: str = Field(description="Capability description")
    parameters: Optional[CapabilityParameter] = None
    returns: Optional[Dict[str, Any]] = None


class AgentCard(BaseModel):
    """Agent Card - metadata document describing agent capabilities per A2A protocol"""
    name: str = Field(description="Agent name")
    version: str = Field(default="1.0.0", description="Agent version")
    description: str = Field(description="Agent description")
    capabilities: List[Capability] = Field(default_factory=list, description="List of agent capabilities")
    transport: List[TransportProtocol] = Field(default_factory=lambda: [TransportProtocol.HTTP], description="Supported transport protocols")
    authentication: AuthenticationMethod = Field(default=AuthenticationMethod.NONE, description="Authentication method")
    endpoint: Optional[str] = Field(None, description="Agent endpoint URL")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "TriageAgent",
                "version": "1.0.0",
                "description": "Medical symptom triage agent",
                "capabilities": [
                    {
                        "id": "assess_symptoms",
                        "name": "Assess Symptoms",
                        "description": "Assesses patient symptoms and provides triage level"
                    }
                ]
            }
        }


class Task(BaseModel):
    """A2A Task model"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique task identifier")
    capability_id: str = Field(description="Capability to execute")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Task parameters")
    status: TaskStatus = Field(default=TaskStatus.PENDING, description="Task status")
    result: Optional[Any] = Field(None, description="Task result")
    error: Optional[str] = Field(None, description="Error message if failed")
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat(), description="Task creation timestamp")
    updated_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat(), description="Last update timestamp")
    sender_agent: str = Field(description="Agent that created the task")
    receiver_agent: str = Field(description="Agent that should execute the task")
    
    def update_status(self, status: TaskStatus, result: Any = None, error: str = None):
        """Update task status"""
        self.status = status
        self.updated_at = datetime.utcnow().isoformat()
        if result is not None:
            self.result = result
        if error is not None:
            self.error = error
    
    def complete(self, result: Any):
        """Mark task as completed with result"""
        self.update_status(TaskStatus.COMPLETED, result=result)
    
    def fail(self, error: str):
        """Mark task as failed with error"""
        self.update_status(TaskStatus.FAILED, error=error)


class A2AMessage(BaseModel):
    """A2A Protocol Message"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Message ID")
    jsonrpc: str = Field(default="2.0", description="JSON-RPC version")
    method: str = Field(description="JSON-RPC method name")
    params: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Method parameters")
    result: Optional[Any] = Field(None, description="Method result (for responses)")
    error: Optional[Dict[str, Any]] = Field(None, description="Error object (for error responses)")
    sender_agent: str = Field(description="Sending agent identifier")
    receiver_agent: str = Field(description="Receiving agent identifier")
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat(), description="Message timestamp")
    
    @classmethod
    def create_request(cls, method: str, params: Dict[str, Any], sender: str, receiver: str) -> "A2AMessage":
        """Create a JSON-RPC request message"""
        return cls(
            method=method,
            params=params,
            sender_agent=sender,
            receiver_agent=receiver
        )
    
    @classmethod
    def create_response(cls, request: "A2AMessage", result: Any = None, error: Dict[str, Any] = None) -> "A2AMessage":
        """Create a JSON-RPC response message"""
        return cls(
            id=request.id,
            method=request.method,
            result=result,
            error=error,
            sender_agent=request.receiver_agent,
            receiver_agent=request.sender_agent
        )
    
    def to_json(self) -> str:
        """Serialize message to JSON"""
        return self.model_dump_json(exclude_none=True)
    
    @classmethod
    def from_json(cls, json_str: str) -> "A2AMessage":
        """Deserialize message from JSON"""
        return cls(**json.loads(json_str))


class A2AProtocol:
    """Google A2A Protocol implementation"""
    
    # JSON-RPC Methods per A2A specification
    METHOD_SUBMIT_TASK = "a2a.submit_task"
    METHOD_GET_TASK_STATUS = "a2a.get_task_status"
    METHOD_CANCEL_TASK = "a2a.cancel_task"
    METHOD_GET_AGENT_CARD = "a2a.get_agent_card"
    METHOD_SEND_MESSAGE = "a2a.send_message"
    
    @staticmethod
    def create_submit_task_message(sender: str, receiver: str, task: Task) -> A2AMessage:
        """Create a submit_task JSON-RPC message"""
        return A2AMessage.create_request(
            method=A2AProtocol.METHOD_SUBMIT_TASK,
            params={
                "task": task.model_dump()
            },
            sender=sender,
            receiver=receiver
        )
    
    @staticmethod
    def create_get_task_status_message(sender: str, receiver: str, task_id: str) -> A2AMessage:
        """Create a get_task_status JSON-RPC message"""
        return A2AMessage.create_request(
            method=A2AProtocol.METHOD_GET_TASK_STATUS,
            params={"task_id": task_id},
            sender=sender,
            receiver=receiver
        )
    
    @staticmethod
    def create_get_agent_card_message(sender: str, receiver: str) -> A2AMessage:
        """Create a get_agent_card JSON-RPC message"""
        return A2AMessage.create_request(
            method=A2AProtocol.METHOD_GET_AGENT_CARD,
            params={},
            sender=sender,
            receiver=receiver
        )
    
    @staticmethod
    def create_send_message_message(sender: str, receiver: str, content: Any) -> A2AMessage:
        """Create a send_message JSON-RPC message"""
        return A2AMessage.create_request(
            method=A2AProtocol.METHOD_SEND_MESSAGE,
            params={"content": content},
            sender=sender,
            receiver=receiver
        )

