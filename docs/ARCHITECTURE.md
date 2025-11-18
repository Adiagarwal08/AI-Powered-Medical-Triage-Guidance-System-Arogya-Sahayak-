# 🏗️ System Architecture

## Overview

Arogya Sahayak is a multi-agent AI system built using CrewAI, ADK (Agent Development Kit), and LangChain. The system provides safe, protocol-based medical triage and guidance through coordinated agent interactions.

## Architecture Diagram

```
User Input (Symptoms)
        │
        ▼
┌─────────────────────────────────────┐
│   Main Orchestrator                 │
│   (Coordinates all agents)           │
└─────────────────────────────────────┘
        │
        ├─────────────────┬─────────────────┐
        │                 │                 │
        ▼                 ▼                 ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ Triage Agent │  │ Services     │  │ Logger Agent │
│ (CrewAI+RAG) │  │ Agent (ADK)  │  │ (ADK)        │
└──────────────┘  └──────────────┘  └──────────────┘
        │                 │                 │
        │                 │                 │
        └─────────┬───────┘                 │
                  │                         │
                  ▼                         │
        ┌─────────────────────┐             │
        │  A2A Communicator   │◄────────────┘
        │  (Google A2A)       │
        └─────────────────────┘
                  │
        ┌─────────┴─────────┐
        │                   │
        ▼                   ▼
┌──────────────┐   ┌──────────────┐
│ Escalation   │   │ Planner      │
│ Agent        │   │ Agent        │
│ (LangChain)  │   │ (CrewAI+RAG) │
└──────────────┘   └──────────────┘
        │                   │
        └─────────┬─────────┘
                  │
                  ▼
        ┌─────────────────────┐
        │  Final Output       │
        │  (Markdown Report)  │
        └─────────────────────┘
```

## Agent Details

### 1. Symptom Triage Agent
- **Framework**: CrewAI
- **Purpose**: Primary symptom assessment
- **Features**:
  - RAG-based medical knowledge retrieval
  - Dynamic symptom questioning
  - Structured output (Pydantic)
- **Output**: `TriageResult` with triage level, condition, red flags

### 2. Local Services Agent
- **Framework**: ADK
- **Purpose**: Find nearby medical facilities
- **Features**:
  - OpenStreetMap integration (free, no API key)
  - Facility search (pharmacies, clinics, hospitals)
  - Distance calculation
- **Output**: `FacilityList` with pharmacies, clinics, hospitals

### 3. Decision & Action Planner Agent
- **Framework**: CrewAI
- **Purpose**: Generate actionable plans
- **Features**:
  - Combines triage + facilities data
  - RAG for first-aid knowledge
  - Markdown report generation
- **Output**: `FinalPlan` with guidance and steps

### 4. Emergency Escalation Agent
- **Framework**: Google A2A Protocol
- **Purpose**: Detect critical conditions
- **Features**:
  - Red-flag detection
  - Emergency override
  - Immediate alerts
- **Output**: `EmergencyAlert` with escalation info

### 5. Logger & Monitor Agent
- **Framework**: ADK
- **Purpose**: System monitoring and logging
- **Features**:
  - Callback hooks (on_start, on_complete, on_error)
  - SQLite + JSON logging
  - Performance tracking
- **Output**: Structured logs

## Data Flow

### 1. Parallel Execution Phase
- Triage Agent and Services Agent run in parallel
- Both use ThreadPoolExecutor for concurrent execution
- Results sent via Google A2A Protocol messages

### 2. Emergency Check Phase
- Escalation Agent analyzes triage result
- If emergency detected, bypasses normal flow
- Returns immediate alert

### 3. Planning Phase
- Planner Agent receives triage + facilities data
- Retrieves first-aid knowledge via RAG
- Generates comprehensive plan

### 4. Output Phase
- Final plan formatted as Markdown
- All activities logged
- Report saved (optional)

## RAG Pipeline

```
User Query
    │
    ▼
Triage Agent
    │
    ▼
Query Enhancement
    │
    ▼
Vector DB Search (Chroma/FAISS)
    │
    ▼
Top-K Retrieval
    │
    ▼
Context Augmentation
    │
    ▼
LLM Reasoning
    │
    ▼
Structured Output
```

## Communication Patterns

### Agent-to-Agent (A2A)
- Uses Google A2A Protocol (JSON-RPC 2.0)
- Agents communicate via structured messages
- Task-based communication with status tracking
- Agent Cards for capability discovery
- Type-safe with Pydantic models

### Callback System
- Logger Agent registers callbacks
- Events: on_agent_start, on_step_complete, on_error, on_final_output
- Enables monitoring and debugging

## Technology Stack

| Component | Technology |
|-----------|-----------|
| Agent Framework | CrewAI, ADK (LangChain-based) |
| LLM | OpenAI GPT-4o-mini |
| Embeddings | OpenAI text-embedding-3-small |
| Vector DB | Chroma (default) or FAISS |
| Location Services | OpenStreetMap (Nominatim/Overpass) |
| Database | SQLite |
| Communication | Google A2A Protocol (JSON-RPC) |
| Validation | Pydantic |
| Logging | SQLite + JSON |

## Key Design Decisions

1. **Parallel Execution**: Triage and Services agents run concurrently for performance
2. **RAG Integration**: Medical knowledge retrieved dynamically for grounded responses
3. **Emergency Override**: Critical conditions bypass normal flow for safety
4. **Structured Output**: All outputs use Pydantic for type safety
5. **Comprehensive Logging**: All activities logged for transparency and debugging

## Security & Safety

- ⚠️ **This is a demonstration system**
- Not intended for actual medical diagnosis
- Always consult qualified healthcare professionals
- Red-flag detection prioritizes safety (errs on side of caution)

## Scalability Considerations

- Vector DB can be scaled with more medical knowledge
- Agents can be distributed across services
- Logging can be moved to centralized system
- API endpoints can be added for web integration

