"""
Callback utilities for logging and monitoring agent activities
"""
import json
import os
from datetime import datetime
from typing import Any, Dict, Optional
# Try new import path first (langchain >= 0.1.0)
try:
    from langchain_core.callbacks.base import BaseCallbackHandler
    from langchain_core.agents import AgentAction, AgentFinish
    from langchain_core.outputs import LLMResult
except ImportError:
    # Fallback for older langchain versions
    from langchain.callbacks.base import BaseCallbackHandler
    from langchain.schema import AgentAction, AgentFinish, LLMResult
import sqlite3


class LoggingCallbackHandler(BaseCallbackHandler):
    """Custom callback handler for comprehensive logging"""
    
    def __init__(self, log_file: str = "logs/arogya_sahayak.log", db_path: str = "logs/arogya_sahayak.db"):
        super().__init__()
        self.log_file = log_file
        self.db_path = db_path
        self.current_agent = None
        self.current_step = None
        self.logs = []
        
        # Create logs directory
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        
        # Initialize SQLite database
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database for structured logging"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS agent_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                agent_name TEXT,
                step_name TEXT,
                event_type TEXT,
                data TEXT,
                error TEXT
            )
        """)
        conn.commit()
        conn.close()
    
    def on_agent_start(self, agent_name: str, **kwargs):
        """Called when an agent starts"""
        self.current_agent = agent_name
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": agent_name,
            "event": "agent_start",
            "data": kwargs
        }
        self._write_log(log_entry)
    
    def on_step_start(self, step_name: str, **kwargs):
        """Called when a step starts"""
        self.current_step = step_name
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": self.current_agent,
            "step": step_name,
            "event": "step_start",
            "data": kwargs
        }
        self._write_log(log_entry)
    
    def on_step_complete(self, step_name: str, output: Any, **kwargs):
        """Called when a step completes"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": self.current_agent,
            "step": step_name,
            "event": "step_complete",
            "output": str(output),
            "data": kwargs
        }
        self._write_log(log_entry)
    
    def on_llm_start(self, serialized: Dict[str, Any], prompts: list, **kwargs):
        """Called when LLM starts"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": self.current_agent,
            "event": "llm_start",
            "prompts_count": len(prompts),
            "data": kwargs
        }
        self._write_log(log_entry)
    
    def on_llm_end(self, response: LLMResult, **kwargs):
        """Called when LLM ends"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": self.current_agent,
            "event": "llm_end",
            "generations_count": len(response.generations),
            "data": kwargs
        }
        self._write_log(log_entry)
    
    def on_agent_action(self, action: AgentAction, **kwargs):
        """Called when agent takes an action"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": self.current_agent,
            "event": "agent_action",
            "tool": action.tool,
            "tool_input": action.tool_input,
            "log": action.log,
            "data": kwargs
        }
        self._write_log(log_entry)
    
    def on_agent_finish(self, finish: AgentFinish, **kwargs):
        """Called when agent finishes"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": self.current_agent,
            "event": "agent_finish",
            "output": finish.return_values,
            "log": finish.log,
            "data": kwargs
        }
        self._write_log(log_entry)
    
    def on_error(self, error: Exception, **kwargs):
        """Called when an error occurs"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": self.current_agent,
            "step": self.current_step,
            "event": "error",
            "error": str(error),
            "error_type": type(error).__name__,
            "data": kwargs
        }
        self._write_log(log_entry)
    
    def on_final_output(self, output: Any, **kwargs):
        """Called when final output is generated"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": self.current_agent,
            "event": "final_output",
            "output": str(output),
            "data": kwargs
        }
        self._write_log(log_entry)
    
    def _write_log(self, log_entry: Dict[str, Any]):
        """Write log entry to both file and database"""
        # Write to JSON log file
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
        
        # Write to SQLite database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO agent_logs (timestamp, agent_name, step_name, event_type, data, error)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            log_entry.get("timestamp"),
            log_entry.get("agent"),
            log_entry.get("step"),
            log_entry.get("event"),
            json.dumps(log_entry.get("data", {})),
            log_entry.get("error")
        ))
        conn.commit()
        conn.close()
        
        # Store in memory for quick access
        self.logs.append(log_entry)
    
    def get_logs_by_agent(self, agent_name: str) -> list:
        """Retrieve logs for a specific agent"""
        return [log for log in self.logs if log.get("agent") == agent_name]
    
    def get_recent_logs(self, limit: int = 10) -> list:
        """Get most recent logs"""
        return self.logs[-limit:] if len(self.logs) > limit else self.logs

