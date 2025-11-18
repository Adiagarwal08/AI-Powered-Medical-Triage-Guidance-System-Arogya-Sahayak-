# YAML Configuration Structure for CrewAI Agents

## Overview

CrewAI agents (TriageAgent and PlannerAgent) now load their configurations from unified YAML files, providing better separation of configuration from code.

## File Structure

```
src/arogya_sahayak/agents/
├── triage_agent.py          # Updated to load from YAML
├── planner_agent.py         # Updated to load from YAML
├── agent.yaml               # Unified agent configurations (both agents)
├── task.yaml                # Unified task configurations (both tasks)
└── crewai_config_loader.py  # Helper functions for loading YAML
```

## YAML Files

### Unified Agent Configuration File

#### `agent.yaml`
Contains configurations for both CrewAI agents:

**triage_agent:**
- `role`: Agent's role description
- `goal`: Agent's goal
- `backstory`: Agent's backstory
- `verbose`: Verbose mode flag
- `allow_delegation`: Delegation permission flag

**planner_agent:**
- `role`: Agent's role description
- `goal`: Agent's goal
- `backstory`: Agent's backstory
- `verbose`: Verbose mode flag
- `allow_delegation`: Delegation permission flag

### Unified Task Configuration File

#### `task.yaml`
Contains task templates for both CrewAI agents:

**triage_task:**
- `expected_output`: Expected output format description

**planner_task:**
- `expected_output`: Expected output format description

**Note**: Task descriptions are dynamically generated in Python code (they include RAG context and PubMed results), so only the `expected_output` is in YAML.

## Configuration Loader

### `crewai_config_loader.py`

Provides helper functions:
- `load_agent_config(agent_name)`: Loads agent config from YAML
- `load_task_config(task_name)`: Loads task config from YAML
- `create_agent_from_config(config, llm)`: Creates Agent instance from config
- `create_task_from_config(config, description, agent)`: Creates Task instance from config

## Updated Agent Files

### `triage_agent.py`
**Changes**:
- Added imports from `crewai_config_loader`
- `__init__()` now loads agent config from `agent.yaml` (triage_agent section)
- `assess_symptoms()` creates task from `task.yaml` (triage_task section)

**Before**:
```python
self.agent = Agent(
    role="Medical Triage Specialist",
    goal="...",
    backstory="""...""",
    llm=crewai_model_name,
    verbose=True,
    allow_delegation=False
)
```

**After**:
```python
agent_config = load_agent_config('triage_agent')  # Loads from agent.yaml
self.agent = create_agent_from_config(agent_config, crewai_model_name)
self.task_config = load_task_config('triage_task')  # Loads from task.yaml
```

### `planner_agent.py`
**Changes**:
- Added imports from `crewai_config_loader`
- `__init__()` now loads agent config from `agent.yaml` (planner_agent section)
- `create_plan()` creates task from `task.yaml` (planner_task section)

**Before**:
```python
self.agent = Agent(
    role="Medical Action Planner",
    goal="...",
    backstory="""...""",
    llm=crewai_model_name,
    verbose=True,
    allow_delegation=False
)
```

**After**:
```python
agent_config = load_agent_config('planner_agent')  # Loads from agent.yaml
self.agent = create_agent_from_config(agent_config, crewai_model_name)
self.task_config = load_task_config('planner_task')  # Loads from task.yaml
```

## Benefits

1. **Separation of Concerns**: Configuration separated from code
2. **Easy Updates**: Modify agent behavior without changing Python code
3. **Version Control**: YAML files are easier to track changes
4. **Maintainability**: Clear structure for agent definitions
5. **No Functionality Changes**: All existing functionality preserved

## Usage

The agents work exactly the same as before. The YAML files are loaded automatically during initialization:

```python
from src.arogya_sahayak.agents.triage_agent import TriageAgent

agent = TriageAgent()  # Automatically loads from agent.yaml (triage_agent section)
result = agent.assess_symptoms("fever and headache")
```

## Configuration File Structure

### `agent.yaml` Structure:
```yaml
triage_agent:
  role: "..."
  goal: "..."
  backstory: |
    ...
  verbose: true
  allow_delegation: false

planner_agent:
  role: "..."
  goal: "..."
  backstory: |
    ...
  verbose: true
  allow_delegation: false
```

### `task.yaml` Structure:
```yaml
triage_task:
  expected_output: "..."

planner_task:
  expected_output: "..."
```

## Verification

✅ TriageAgent loads from YAML successfully
✅ PlannerAgent loads from YAML successfully
✅ Orchestrator works with YAML-based agents
✅ No linter errors
✅ All functionality preserved

