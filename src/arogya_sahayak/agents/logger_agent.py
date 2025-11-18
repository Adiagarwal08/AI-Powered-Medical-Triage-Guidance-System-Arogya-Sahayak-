"""
Logger & Monitor Agent - Google ADK implementation with callbacks
"""
from typing import Dict, Any, Callable, Optional, List
from datetime import datetime
import time

from src.arogya_sahayak.utils import get_timestamp, log_to_db, log_to_json
from src.arogya_sahayak.models import AgentLog
from src.arogya_sahayak.agents.adk_base import ADKCallbackAgent


class LoggerAgent(ADKCallbackAgent):
    """ADK Agent for monitoring and logging all system activities with callback support"""
    
    def __init__(self):
        # Initialize Google ADK Callback Agent (no LLM needed)
        callbacks = {
            "on_agent_start": [],
            "on_step_complete": [],
            "on_error": [],
            "on_final_output": []
        }
        
        super().__init__(
            name="LoggerAgent",
            description="Agent specialized in monitoring, logging, and tracking all system activities including external medical sources (PubMed API, OpenStreetMap API) with comprehensive callback support",
            callbacks=callbacks
        )
        
        self.start_times: Dict[str, float] = {}
    
    def register_callback(self, event: str, callback: Callable):
        """Register a callback for a specific event (overrides ADK base method)"""
        # Ensure the event exists in callbacks
        if event not in self.callbacks:
            self.callbacks[event] = []
        super().register_callback(event, callback)
    
    def on_agent_start(self, agent_name: str, context: Dict[str, Any] = None):
        """Callback when an agent starts"""
        self.start_times[agent_name] = time.time()
        
        log_entry = AgentLog(
            agent=agent_name,
            query=context.get("query") if context else None,
            output={"status": "started", "context": context},
            timestamp=get_timestamp()
        )
        
        # Use ADK callback system
        self._trigger_callbacks("on_agent_start", agent_name, context)
    
    def on_step_complete(self, step_name: str, output: Any, agent_name: str = None, external_sources: List[str] = None):
        """Callback when a step completes"""
        duration_ms = None
        if agent_name and agent_name in self.start_times:
            duration_ms = (time.time() - self.start_times[agent_name]) * 1000
            del self.start_times[agent_name]
        
        # Track external sources if provided
        retrieved_docs = []
        if external_sources:
            retrieved_docs.extend(external_sources)
        
        log_entry = AgentLog(
            agent=agent_name or "System",
            output=output,
            retrieved_docs=retrieved_docs,  # Always use list, never None
            timestamp=get_timestamp(),
            duration_ms=duration_ms
        )
        
        log_to_db(log_entry)
        log_to_json(log_entry)
        
        # Use ADK callback system
        self._trigger_callbacks("on_step_complete", step_name, output, agent_name)
    
    def log_external_source(self, source_name: str, query: str, result: Any, agent_name: str = None):
        """Log external medical source usage (e.g., PubMed, OpenStreetMap)"""
        external_source_info = f"External source: {source_name} - Query: {query}"
        log_entry = AgentLog(
            agent=agent_name or "System",
            query=query,
            retrieved_docs=[external_source_info],
            output={"source": source_name, "result_summary": str(result)[:200] if result else None},
            timestamp=get_timestamp()
        )
        
        log_to_db(log_entry)
        log_to_json(log_entry)
        
        return {"status": "logged", "source": source_name, "agent": agent_name}
    
    def on_error(self, error_msg: str, agent_name: str = None, context: Dict[str, Any] = None):
        """Callback when an error occurs"""
        log_entry = AgentLog(
            agent=agent_name or "System",
            query=context.get("query") if context else None,
            output=None,
            timestamp=get_timestamp(),
            error=error_msg
        )
        
        log_to_db(log_entry)
        log_to_json(log_entry)
        
        # Use ADK callback system
        self._trigger_callbacks("on_error", error_msg, agent_name, context)
    
    def on_final_output(self, output: Any, metadata: Dict[str, Any] = None):
        """Callback when final output is generated"""
        log_entry = AgentLog(
            agent="System",
            output=output,
            timestamp=get_timestamp(),
            duration_ms=metadata.get("total_duration_ms") if metadata else None
        )
        
        log_to_db(log_entry)
        log_to_json(log_entry)
        
        # Use ADK callback system
        self._trigger_callbacks("on_final_output", output, metadata)
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's main task (ADK pattern)
        
        Args:
            input_data: Logging data with 'event', 'agent', 'data' keys
        
        Returns:
            Logging result as dictionary
        """
        event = input_data.get("event", "log")
        agent_name = input_data.get("agent", "System")
        data = input_data.get("data", {})
        
        if event == "agent_start":
            self.on_agent_start(agent_name, data)
        elif event == "step_complete":
            self.on_step_complete(data.get("step_name", ""), data.get("output"), agent_name)
        elif event == "error":
            self.on_error(data.get("error_msg", ""), agent_name, data)
        elif event == "final_output":
            self.on_final_output(data.get("output"), data.get("metadata"))
        
        return {"status": "logged", "event": event, "agent": agent_name}
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary of all logged activities"""
        # This would query the database for summary statistics
        return {
            "total_logs": "Query from database",
            "agents_used": "Query from database",
            "average_duration": "Query from database"
        }

