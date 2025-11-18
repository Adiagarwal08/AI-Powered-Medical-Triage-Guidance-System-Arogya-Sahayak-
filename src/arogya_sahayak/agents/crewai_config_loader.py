"""
Helper module for loading CrewAI agent and task configurations from YAML files
"""
import yaml
from pathlib import Path
from typing import Dict, Any
from crewai import Agent, Task


def load_all_agent_configs() -> Dict[str, Dict[str, Any]]:
    """
    Load all agent configurations from agent.yaml file
    
    Returns:
        Dictionary mapping agent names to their configurations
    """
    config_path = Path(__file__).parent / "agent.yaml"
    
    if not config_path.exists():
        raise FileNotFoundError(f"Agent config file not found: {config_path}")
    
    with open(config_path, 'r', encoding='utf-8') as f:
        all_configs = yaml.safe_load(f)
    
    return all_configs


def load_agent_config(agent_name: str) -> Dict[str, Any]:
    """
    Load specific agent configuration from agent.yaml file
    
    Args:
        agent_name: Name of the agent (e.g., 'triage_agent', 'planner_agent')
    
    Returns:
        Dictionary with agent configuration
    """
    all_configs = load_all_agent_configs()
    
    if agent_name not in all_configs:
        raise KeyError(f"Agent '{agent_name}' not found in agent.yaml. Available agents: {list(all_configs.keys())}")
    
    return all_configs[agent_name]


def load_all_task_configs() -> Dict[str, Dict[str, Any]]:
    """
    Load all task configurations from task.yaml file
    
    Returns:
        Dictionary mapping task names to their configurations
    """
    config_path = Path(__file__).parent / "task.yaml"
    
    if not config_path.exists():
        raise FileNotFoundError(f"Task config file not found: {config_path}")
    
    with open(config_path, 'r', encoding='utf-8') as f:
        all_configs = yaml.safe_load(f)
    
    return all_configs


def load_task_config(task_name: str) -> Dict[str, Any]:
    """
    Load specific task configuration from task.yaml file
    
    Args:
        task_name: Name of the task (e.g., 'triage_task', 'planner_task')
    
    Returns:
        Dictionary with task configuration
    """
    all_configs = load_all_task_configs()
    
    if task_name not in all_configs:
        raise KeyError(f"Task '{task_name}' not found in task.yaml. Available tasks: {list(all_configs.keys())}")
    
    return all_configs[task_name]


def create_agent_from_config(config: Dict[str, Any], llm: str) -> Agent:
    """
    Create a CrewAI Agent from configuration dictionary
    
    Args:
        config: Agent configuration dictionary
        llm: LLM model name to use
    
    Returns:
        CrewAI Agent instance
    """
    return Agent(
        role=config.get('role'),
        goal=config.get('goal'),
        backstory=config.get('backstory'),
        llm=llm,
        verbose=config.get('verbose', True),
        allow_delegation=config.get('allow_delegation', False)
    )


def create_task_from_config(config: Dict[str, Any], description: str, agent: Agent) -> Task:
    """
    Create a CrewAI Task from configuration dictionary
    
    Args:
        config: Task configuration dictionary
        description: Task description (dynamically generated)
        agent: Agent instance to assign to the task
    
    Returns:
        CrewAI Task instance
    """
    return Task(
        description=description,
        agent=agent,
        expected_output=config.get('expected_output')
    )

