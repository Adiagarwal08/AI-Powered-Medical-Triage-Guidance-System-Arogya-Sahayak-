"""
Logging utility functions
"""
import json
import sqlite3
from pathlib import Path
from src.arogya_sahayak.models import AgentLog
from src.arogya_sahayak.config.settings import settings
from .helpers import ensure_data_dir


def init_log_db():
    """Initialize SQLite database for logging"""
    ensure_data_dir()
    conn = sqlite3.connect(settings.log_db_path)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agent_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent TEXT NOT NULL,
            query TEXT,
            retrieved_docs TEXT,
            output TEXT,
            timestamp TEXT NOT NULL,
            duration_ms REAL,
            error TEXT
        )
    """)
    
    conn.commit()
    conn.close()


def log_to_db(log_entry: AgentLog):
    """Log agent activity to SQLite database"""
    init_log_db()
    conn = sqlite3.connect(settings.log_db_path)
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO agent_logs (agent, query, retrieved_docs, output, timestamp, duration_ms, error)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        log_entry.agent,
        log_entry.query,
        json.dumps(log_entry.retrieved_docs),
        json.dumps(log_entry.output) if isinstance(log_entry.output, (dict, list)) else str(log_entry.output),
        log_entry.timestamp,
        log_entry.duration_ms,
        log_entry.error
    ))
    
    conn.commit()
    conn.close()


def log_to_json(log_entry: AgentLog):
    """Log agent activity to JSON file"""
    ensure_data_dir()
    log_file = Path(settings.log_json_path)
    
    logs = []
    if log_file.exists():
        with open(log_file, 'r', encoding='utf-8') as f:
            try:
                logs = json.load(f)
            except json.JSONDecodeError:
                logs = []
    
    log_dict = log_entry.model_dump()
    logs.append(log_dict)
    
    with open(log_file, 'w', encoding='utf-8') as f:
        json.dump(logs, f, indent=2, ensure_ascii=False)

