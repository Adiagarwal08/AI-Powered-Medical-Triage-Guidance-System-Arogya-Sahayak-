# 📁 Arogya Sahayak - Complete Project Structure

## Directory Tree

```
arogya-sahayak/
│
├── 📄 Configuration Files
│   ├── .env                    # Environment variables (not in git)
│   ├── .env.example            # Template for environment variables
│   ├── .gitignore              # Git ignore rules
│   ├── pyproject.toml          # Modern Python project configuration (PEP 621)
│   ├── setup.py                # Package setup script (legacy, still works)
│   ├── requirements.txt        # Core dependencies
│   └── requirements-optional.txt # Optional provider dependencies
│
├── 📄 Documentation
│   ├── README.md               # Main project documentation
│   ├── QUICK_SWITCH_GUIDE.md   # Quick guide for switching LLM providers
│   └── docs/                   # Detailed documentation
│       ├── ARCHITECTURE.md     # System architecture documentation
│       ├── FREE_MAPS_ALTERNATIVE.md  # OpenStreetMap service docs
│       ├── IMPLEMENTATION_SUMMARY.md # Implementation details
│       ├── LLM_ALTERNATIVES.md # LLM provider alternatives guide
│       ├── PROJECT_STRUCTURE.md # This file
│       ├── QUICKSTART.md       # Quick start guide
│       ├── SETUP_GUIDE.md      # Complete setup instructions
│       └── setup_gemini.md     # Google Gemini setup guide
│
├── 🐍 Main Application
│   └── main.py                 # Entry point - CLI interface
│
├── 📦 Source Code (src/)
│   ├── __init__.py
│   │
│   └── arogya_sahayak/         # Main package - all code consolidated here
│       ├── __init__.py
│       ├── orchestrator.py     # Main orchestration pipeline
│       │
│       ├── agents/             # Agent implementations
│       │   ├── __init__.py
│       │   ├── triage_agent.py     # Symptom Triage Agent (CrewAI + RAG)
│       │   ├── services_agent.py   # Local Services Agent (ADK) - OpenStreetMap
│       │   ├── planner_agent.py    # Decision & Action Planner Agent (CrewAI + RAG)
│       │   ├── escalation_agent.py # Emergency Escalation Agent (Google A2A Protocol)
│       │   └── logger_agent.py     # Logger & Monitor Agent (ADK)
│       │
│       ├── config/             # Configuration management
│       │   ├── __init__.py
│       │   └── settings.py     # Pydantic Settings configuration
│       │
│       ├── communication/      # Agent-to-Agent Communication
│       │   ├── __init__.py
│       │   ├── a2a.py          # A2A communicator (Google A2A Protocol)
│       │   ├── a2a_protocol.py # A2A protocol models and JSON-RPC
│       │   └── agent_cards.py  # Agent capability definitions
│       │
│       ├── llm/                # LLM Factory
│       │   ├── __init__.py
│       │   └── llm_factory.py  # Multi-provider LLM factory (OpenAI, Google, Claude, etc.)
│       │
│       ├── maps/               # Maps Services
│       │   ├── __init__.py
│       │   └── maps_service.py # OpenStreetMap service (free, no API key)
│       │
│       ├── models/             # Pydantic Data Models
│       │   ├── __init__.py
│       │   └── pydantic_models.py # All data models (TriageResult, FacilityInfo, etc.)
│       │
│       ├── rag_pipeline/       # RAG (Retrieval-Augmented Generation)
│       │   ├── __init__.py
│       │   ├── vector_store.py      # Vector database implementation (Chroma/FAISS)
│       │   ├── retriever.py         # Medical knowledge retriever
│       │   ├── rag_tool.py          # RAG tool for agents
│       │   ├── utils_rag.py         # RAG utilities (KnowledgeBase, RAGRetriever)
│       │   └── setup_knowledge_base.py # Initialize medical knowledge base
│       │
│       └── utils/              # Utility Functions
│           ├── __init__.py
│           ├── helpers.py      # Helper functions (get_timestamp, ensure_data_dir)
│           ├── logging.py      # Logging utilities (log_to_db, log_to_json)
│           ├── formatting.py   # Formatting utilities (format_markdown_report)
│           └── callbacks.py    # Callback utilities (LoggingCallbackHandler)
│
├── 🧪 Tests
│   └── tests/                  # Test suite
│       ├── __init__.py
│       └── test_basic.py       # Basic tests
│
├── 💾 Data (Generated)
│   └── data/                   # Runtime data (not in git)
│       ├── logs.db             # SQLite log database
│       ├── logs.json           # JSON log file
│       └── vector_db/          # Vector database (Chroma)
│           ├── chroma.sqlite3  # Chroma metadata
│           └── [vector data files]
│
├── 📊 Reports (Generated)
│   └── reports/                # Generated medical reports
│       ├── report_Heart_Attack.md
│       ├── report_Possible_cardiac_event_or_other_serious_condition.md
│       └── report_Possible_food-borne_illness_or_indigestion.md
│
└── 🐍 Virtual Environment (venv/)
    └── [Python virtual environment - not shown in detail]
```

## File Descriptions

### Configuration Files

| File | Purpose |
|------|---------|
| `.env` | Environment variables (API keys, config) - **Not in git** |
| `.env.example` | Template showing required environment variables |
| `.gitignore` | Files/directories to exclude from version control |
| `pyproject.toml` | Modern Python project configuration (PEP 621) |
| `setup.py` | Package setup script (legacy, still functional) |
| `requirements.txt` | Core Python dependencies |
| `requirements-optional.txt` | Optional LLM provider dependencies |

### Core Application Files

| File | Purpose |
|------|---------|
| `main.py` | Main entry point - CLI interface for the application |

### Source Code (`src/arogya_sahayak/`)

All source code is now consolidated under `src/arogya_sahayak/` for better organization and package structure.

#### Root Level
- `orchestrator.py` - Main orchestration pipeline coordinating all agents

#### Agents (`src/arogya_sahayak/agents/`)
- `triage_agent.py` - Symptom assessment using CrewAI + RAG
- `services_agent.py` - Finds nearby medical facilities using OpenStreetMap
- `planner_agent.py` - Generates actionable medical plans using CrewAI + RAG
- `escalation_agent.py` - Detects and handles emergency conditions (Google A2A Protocol)
- `logger_agent.py` - Logging and monitoring agent (ADK)

#### Configuration (`src/arogya_sahayak/config/`)
- `settings.py` - Configuration management using Pydantic Settings

#### Communication (`src/arogya_sahayak/communication/`)
- `a2a.py` - Agent-to-Agent communication using Google A2A Protocol
- `a2a_protocol.py` - A2A protocol models (Task, Message, AgentCard)
- `agent_cards.py` - Agent capability definitions

#### LLM (`src/arogya_sahayak/llm/`)
- `llm_factory.py` - Factory for creating LLM instances (OpenAI, Google, Claude, HuggingFace)

#### Maps (`src/arogya_sahayak/maps/`)
- `maps_service.py` - OpenStreetMap service for location services (free, no API key)

#### Models (`src/arogya_sahayak/models/`)
- `pydantic_models.py` - All Pydantic data models:
  - `TriageLevel` - Enum for triage severity levels
  - `TriageResult` - Structured output from Symptom Triage Agent
  - `RedFlag` - Emergency red flag condition
  - `FacilityInfo` - Information about a medical facility
  - `Facility` - Alternative facility model
  - `FacilityList` - List of nearby medical facilities
  - `FinalPlan` - Final actionable plan from Planner Agent
  - `EmergencyAlert` - Emergency escalation alert
  - `AgentLog` - Log entry for agent activities

#### RAG Pipeline (`src/arogya_sahayak/rag_pipeline/`)
- `vector_store.py` - Vector database implementation (Chroma/FAISS)
- `retriever.py` - Medical knowledge retrieval system
- `rag_tool.py` - RAG tool for agents (LangChain tool)
- `utils_rag.py` - RAG utilities (KnowledgeBase, RAGRetriever classes)
- `setup_knowledge_base.py` - Script to initialize the medical knowledge base vector database

#### Utils (`src/arogya_sahayak/utils/`)
- `helpers.py` - Helper functions (`get_timestamp`, `ensure_data_dir`)
- `logging.py` - Logging utilities (`log_to_db`, `log_to_json`, `init_log_db`)
- `formatting.py` - Formatting utilities (`format_markdown_report`)
- `callbacks.py` - Callback utilities (`LoggingCallbackHandler`)

### Tests

| File | Purpose |
|------|---------|
| `tests/test_basic.py` | Basic test suite |

### Data & Reports

| Directory | Purpose |
|-----------|---------|
| `data/` | Runtime data (logs, vector database) - **Not in git** |
| `reports/` | Generated medical reports (markdown files) |

## Key Directories Explained

### `src/arogya_sahayak/` - Main Package
All source code is consolidated under this package for better organization:
- **agents/**: All agent implementations
- **config/**: Configuration management
- **communication/**: Inter-agent communication
- **llm/**: LLM provider abstraction
- **maps/**: Location services
- **models/**: Pydantic data models
- **rag_pipeline/**: RAG pipeline for medical knowledge
- **utils/**: Utility functions organized by purpose

### `docs/` - Documentation
All markdown documentation files organized here for better structure.

### `data/` - Runtime Data
Generated at runtime:
- `logs.db` - SQLite database for structured logging
- `logs.json` - JSON log file
- `vector_db/` - Vector database for medical knowledge

### `reports/` - Generated Reports
Medical guidance reports saved by users.

## Important Notes

1. **`.env` file**: Contains sensitive API keys - **NEVER commit to git**
2. **`data/` directory**: Contains runtime data - **Not in git** (see `.gitignore`)
3. **`venv/` directory**: Virtual environment - **Not in git**
4. **`__pycache__/` directories**: Python bytecode cache - **Not in git** (auto-generated)
5. **Package structure**: All code is now under `src/arogya_sahayak/` for better organization

## Package Structure

The project can be installed as a package:
```bash
pip install -e .
```

This makes all modules importable:
- `from src.arogya_sahayak.agents import TriageAgent`
- `from src.arogya_sahayak.llm import create_llm`
- `from src.arogya_sahayak.config.settings import settings`
- `from src.arogya_sahayak.orchestrator import ArogyaSahayakOrchestrator`

## Entry Points

- **CLI**: `python main.py` or `arogya-sahayak` (if installed)
- **Setup Script**: `python -m src.arogya_sahayak.rag_pipeline.setup_knowledge_base` or `python src/arogya_sahayak/rag_pipeline/setup_knowledge_base.py`

## Import Examples

```python
# Agents
from src.arogya_sahayak.agents.triage_agent import TriageAgent
from src.arogya_sahayak.agents.services_agent import LocalServicesAgent

# Configuration
from src.arogya_sahayak.config.settings import settings

# Models
from src.arogya_sahayak.models import TriageResult, FinalPlan, EmergencyAlert

# Utils
from src.arogya_sahayak.utils import get_timestamp, log_to_db, format_markdown_report

# RAG Pipeline
from src.arogya_sahayak.rag_pipeline.retriever import MedicalRetriever
from src.arogya_sahayak.rag_pipeline.vector_store import MedicalVectorStore

# LLM
from src.arogya_sahayak.llm import create_llm, create_embeddings

# Maps
from src.arogya_sahayak.maps.maps_service import MapsService

# Communication
from src.arogya_sahayak.communication.a2a import A2ACommunicator

# Orchestrator
from src.arogya_sahayak.orchestrator import ArogyaSahayakOrchestrator
```
