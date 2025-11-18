"""
Google ADK (Agent Development Kit) Base Implementation
Using official Google ADK package - no LangChain dependencies
"""
from typing import Dict, Any, Optional, List, Callable
from abc import ABC, abstractmethod
from pydantic import ConfigDict
from google.adk.agents import BaseAgent, LlmAgent


class ADKAgent(BaseAgent):
    """Base class for ADK-style agents using Google ADK"""
    
    model_config = ConfigDict(extra="allow")  # Allow extra fields for custom attributes
    """
    Base class for ADK-style agents using Google ADK
    Extends Google's BaseAgent for non-LLM agents
    
    Google ADK BaseAgent accepts:
    - name: str
    - description: str
    - parent_agent: Optional[BaseAgent]
    - sub_agents: Optional[List[BaseAgent]]
    - before_agent_callback: Optional[Callable]
    - after_agent_callback: Optional[Callable]
    """
    
    def __init__(
        self,
        name: str,
        description: str,
        parent_agent: Optional[BaseAgent] = None,
        sub_agents: Optional[List[BaseAgent]] = None,
        before_agent_callback: Optional[Callable] = None,
        after_agent_callback: Optional[Callable] = None
    ):
        """
        Initialize ADK Agent using Google ADK BaseAgent
        
        Args:
            name: Agent name
            description: Agent description
            parent_agent: Optional parent agent
            sub_agents: Optional list of sub-agents
            before_agent_callback: Optional callback before agent execution
            after_agent_callback: Optional callback after agent execution
        """
        super().__init__(
            name=name,
            description=description,
            parent_agent=parent_agent,
            sub_agents=sub_agents or [],
            before_agent_callback=before_agent_callback,
            after_agent_callback=after_agent_callback
        )
    
    @abstractmethod
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's main task
        
        Args:
            input_data: Input data for the agent
        
        Returns:
            Agent output as dictionary
        """
        pass


class ADKLlmAgent(LlmAgent):
    """
    ADK Agent with LLM support using Google ADK LlmAgent
    For agents that need LLM capabilities
    """
    
    model_config = ConfigDict(extra="allow")  # Allow extra fields for custom attributes
    
    def __init__(
        self,
        name: str,
        description: str,
        model: str = "gemini-2.5-flash",
        instruction: Optional[str] = None,
        tools: Optional[List[Any]] = None,
        parent_agent: Optional[BaseAgent] = None,
        sub_agents: Optional[List[BaseAgent]] = None,
        before_agent_callback: Optional[Callable] = None,
        after_agent_callback: Optional[Callable] = None
    ):
        """
        Initialize ADK LLM Agent using Google ADK LlmAgent
        
        Args:
            name: Agent name
            description: Agent description
            model: LLM model name (default: gemini-2.5-flash)
            instruction: System instruction for the agent
            tools: List of tools for the agent
            parent_agent: Optional parent agent
            sub_agents: Optional list of sub-agents
            before_agent_callback: Optional callback before agent execution
            after_agent_callback: Optional callback after agent execution
        """
        if instruction is None:
            instruction = f"You are {name}. {description}"
        
        super().__init__(
            name=name,
            description=description,
            model=model,
            instruction=instruction,
            tools=tools or [],
            parent_agent=parent_agent,
            sub_agents=sub_agents or [],
            before_agent_callback=before_agent_callback,
            after_agent_callback=after_agent_callback
        )
    
    @abstractmethod
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's main task
        
        Args:
            input_data: Input data for the agent
        
        Returns:
            Agent output as dictionary
        """
        pass


class ADKCallbackAgent(ADKAgent):
    """
    ADK Agent with callback support for monitoring and logging
    Extends ADKAgent to add callback functionality
    """
    
    model_config = ConfigDict(extra="allow")  # Allow extra fields for custom attributes
    
    def __init__(
        self,
        name: str,
        description: str,
        callbacks: Optional[Dict[str, List[Callable]]] = None,
        parent_agent: Optional[BaseAgent] = None,
        sub_agents: Optional[List[BaseAgent]] = None,
        before_agent_callback: Optional[Callable] = None,
        after_agent_callback: Optional[Callable] = None
    ):
        """
        Initialize ADK Callback Agent
        
        Args:
            name: Agent name
            description: Agent description
            callbacks: Dictionary of event names to callback functions
            parent_agent: Optional parent agent
            sub_agents: Optional list of sub-agents
            before_agent_callback: Optional callback before agent execution
            after_agent_callback: Optional callback after agent execution
        """
        super().__init__(
            name=name,
            description=description,
            parent_agent=parent_agent,
            sub_agents=sub_agents or [],
            before_agent_callback=before_agent_callback,
            after_agent_callback=after_agent_callback
        )
        # Use object.__setattr__ to bypass Pydantic validation for custom attributes
        object.__setattr__(self, 'callbacks', callbacks or {})
    
    def register_callback(self, event: str, callback: Callable):
        """Register a callback for an event"""
        if event not in self.callbacks:
            self.callbacks[event] = []
        self.callbacks[event].append(callback)
    
    def _trigger_callbacks(self, event: str, *args, **kwargs):
        """Trigger callbacks for an event"""
        if event in self.callbacks:
            for callback in self.callbacks[event]:
                try:
                    callback(*args, **kwargs)
                except Exception as e:
                    print(f"Error in callback {event}: {e}")
