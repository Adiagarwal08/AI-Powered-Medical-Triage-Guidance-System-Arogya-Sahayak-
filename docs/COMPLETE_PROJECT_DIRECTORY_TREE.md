# 📁 Complete Project Directory Structure

## Arogya Sahayak - Project Directory Tree

```
arogya-sahayak/
│
├── 📄 main.py                          # CLI entry point - Interactive command-line interface
├── 📄 app.py                           # Streamlit web application entry point
├── 📄 setup.py                         # Python package setup configuration
├── 📄 pyproject.toml                   # Python project metadata and build configuration
├── 📄 README.md                        # Main project documentation and quick start guide
├── 📄 QUICK_SWITCH_GUIDE.md            # Guide for switching between LLM providers
├── 📄 WEB_APP_README.md                # Web application specific documentation
├── 📄 requirements.txt                 # Core Python dependencies
├── 📄 requirements-optional.txt        # Optional dependencies for extended features
│
├── 📂 src/                             # Source code root directory
│   └── 📄 __init__.py                  # Package initialization
│   └── 📂 arogya_sahayak/              # Main application package
│       ├── 📄 __init__.py              # Package initialization and exports
│       ├── 📄 orchestrator.py          # Main orchestration pipeline coordinator
│       │
│       ├── 📂 agents/                  # Multi-agent system implementations
│       │   ├── 📄 __init__.py          # Agents package initialization
│       │   ├── 📄 adk_base.py          # Google ADK base agent classes (BaseAgent, LlmAgent, CallbackAgent)
│       │   ├── 📄 triage_agent.py      # CrewAI-based symptom triage agent with RAG integration
│       │   ├── 📄 planner_agent.py     # CrewAI-based action planning agent with RAG
│       │   ├── 📄 services_agent.py    # ADK-based local services agent (OpenStreetMap)
│       │   ├── 📄 escalation_agent.py  # Emergency escalation detection agent (A2A Protocol)
│       │   ├── 📄 logger_agent.py      # ADK-based logging and monitoring agent with callbacks
│       │   ├── 📄 crewai_config_loader.py  # YAML configuration loader for CrewAI agents
│       │   ├── 📄 agent.yaml           # CrewAI agent configuration (roles, goals, backstories)
│       │   └── 📄 task.yaml            # CrewAI task configuration templates
│       │
│       ├── 📂 communication/           # Agent-to-Agent communication protocols
│       │   ├── 📄 __init__.py          # Communication package initialization
│       │   ├── 📄 a2a_protocol.py      # Google A2A Protocol implementation (JSON-RPC, AgentCards, Tasks)
│       │   ├── 📄 a2a.py               # A2A communicator class for agent messaging
│       │   └── 📄 agent_cards.py       # Agent capability metadata (AgentCard definitions)
│       │
│       ├── 📂 config/                  # Configuration management
│       │   ├── 📄 __init__.py          # Config package initialization
│       │   └── 📄 settings.py          # Pydantic Settings for environment variables and configuration
│       │
│       ├── 📂 llm/                     # LLM factory and provider abstraction
│       │   ├── 📄 __init__.py          # LLM package initialization
│       │   └── 📄 llm_factory.py       # Multi-provider LLM factory (OpenAI, Google, Anthropic, HuggingFace)
│       │
│       ├── 📂 maps/                    # Maps and location services
│       │   ├── 📄 __init__.py          # Maps package initialization
│       │   └── 📄 maps_service.py      # OpenStreetMap Nominatim/Overpass API integration (free, no API key)
│       │
│       ├── 📂 models/                  # Pydantic data models
│       │   ├── 📄 __init__.py          # Models package initialization
│       │   └── 📄 pydantic_models.py   # Structured output models (TriageResult, FacilityList, FinalPlan, etc.)
│       │
│       ├── 📂 rag_pipeline/           # Retrieval-Augmented Generation pipeline
│       │   ├── 📄 __init__.py          # RAG package initialization
│       │   ├── 📄 vector_store.py      # Vector database abstraction (Chroma/FAISS)
│       │   ├── 📄 retriever.py         # Medical knowledge retriever with query enhancement
│       │   ├── 📄 setup_knowledge_base.py  # Knowledge base initialization script
│       │   ├── 📄 rag_tool.py          # RAG tool wrapper for LangChain/CrewAI
│       │   └── 📄 utils_rag.py         # RAG utility functions and helpers
│       │
│       ├── 📂 tools/                   # External tools and MCP server
│       │   ├── 📄 mcp_server.py        # MCP (Model Context Protocol) server implementation
│       │   ├── 📄 mcp_tools.py         # MCP tool wrappers for CrewAI integration
│       │   ├── 📄 pubmed_tool.py       # PubMed API tool (NCBI E-utilities - free API)
│       │   ├── 📄 pubmed_tool_mcp.py   # PubMed MCP tool wrapper
│       │   ├── 📄 osm_tool_mcp.py      # OpenStreetMap MCP tool wrapper
│       │   └── 📄 medical_rag_tool.py  # Medical RAG tool integration
│       │
│       └── 📂 utils/                   # Utility functions and helpers
│           ├── 📄 __init__.py          # Utils package initialization
│           ├── 📄 logging.py           # Logging utilities (SQLite, JSON file logging)
│           ├── 📄 callbacks.py         # LangChain callback handlers for monitoring
│           ├── 📄 formatting.py        # Markdown report formatting utilities
│           └── 📄 helpers.py           # General helper functions (timestamps, data directory setup)
│
├── 📂 docs/                            # Project documentation
│   ├── 📄 ARCHITECTURE.md              # System architecture overview
│   ├── 📄 PROJECT_STRUCTURE.md         # Project structure documentation
│   ├── 📄 QUICKSTART.md                # Quick start guide
│   ├── 📄 SETUP_GUIDE.md               # Detailed setup instructions
│   ├── 📄 MCP_IMPLEMENTATION.md        # MCP server implementation details
│   ├── 📄 CREWAI_ADK_IMPLEMENTATION.md # CrewAI and ADK agent implementation guide
│   ├── 📄 YAML_CONFIG_STRUCTURE.md     # YAML configuration file structure
│   ├── 📄 IMPLEMENTATION_SUMMARY.md    # Implementation status summary
│   ├── 📄 LLM_ALTERNATIVES.md          # LLM provider alternatives guide
│   ├── 📄 FREE_MAPS_ALTERNATIVE.md     # Free maps service documentation
│   ├── 📄 setup_gemini.md              # Google Gemini setup guide
│   └── 📄 COMPLETE_PROJECT_DIRECTORY_TREE.md  # This file - complete directory structure
│
├── 📂 tests/                           # Test suite
│   ├── 📄 __init__.py                  # Test package initialization
│   └── 📄 test_basic.py                # Basic functionality tests
│
├── 📂 data/                            # Data directory (generated at runtime)
│   ├── 📄 logs.db                      # SQLite database for structured logging
│   ├── 📄 logs.json                    # JSON log file for human-readable logs
│   └── 📂 vector_db/                   # Vector database storage (Chroma)
│       ├── 📄 chroma.sqlite3           # Chroma database file
│       └── 📂 [uuid]/                  # Chroma collection storage directories
│           ├── 📄 data_level0.bin      # Chroma index data files
│           ├── 📄 header.bin
│           ├── 📄 length.bin
│           └── 📄 link_lists.bin
│
├── 📂 reports/                         # Generated medical reports (Markdown files)
│   ├── 📄 report_Common_cold.md
│   ├── 📄 report_Fever_(likely_viral).md
│   ├── 📄 report_Heart_Attack.md
│   └── 📄 ... (other generated reports)
│
└── 📂 venv/                            # Python virtual environment (not tracked in git)
    └── ... (virtual environment files - excluded from documentation)
```

---

## 📋 Directory Descriptions

### 🎯 Root Level Files

| File | Purpose |
|------|---------|
| `main.py` | CLI entry point - Interactive command-line interface for symptom input |
| `app.py` | Streamlit web application entry point - Web UI for the system |
| `setup.py` | Python package installation configuration |
| `pyproject.toml` | Modern Python project metadata and build system configuration |
| `README.md` | Main project documentation with features, setup, and usage |
| `requirements.txt` | Core Python dependencies required for the project |
| `requirements-optional.txt` | Optional dependencies for extended functionality |

### 📂 src/arogya_sahayak/

**Main Application Package** - Core functionality of Arogya Sahayak

#### 📂 agents/
Multi-agent system implementations using CrewAI and Google ADK:

- **`adk_base.py`**: Base classes for ADK agents (BaseAgent, LlmAgent, ADKCallbackAgent)
- **`triage_agent.py`**: CrewAI agent for symptom assessment with RAG integration
- **`planner_agent.py`**: CrewAI agent for creating actionable medical plans
- **`services_agent.py`**: ADK agent for finding nearby medical facilities using OpenStreetMap
- **`escalation_agent.py`**: Emergency detection agent using A2A protocol
- **`logger_agent.py`**: ADK agent for system logging and monitoring with callback support
- **`crewai_config_loader.py`**: YAML configuration loader for dynamic agent creation
- **`agent.yaml`**: CrewAI agent configurations (roles, goals, backstories)
- **`task.yaml`**: CrewAI task configuration templates

#### 📂 communication/
Agent-to-Agent communication using Google A2A Protocol:

- **`a2a_protocol.py`**: A2A protocol implementation (JSON-RPC messages, AgentCards, Tasks)
- **`a2a.py`**: A2ACommunicator class for agent messaging and task management
- **`agent_cards.py`**: Agent capability metadata definitions (AgentCard objects)

#### 📂 config/
Configuration management:

- **`settings.py`**: Pydantic Settings for environment variables (API keys, LLM providers, paths)

#### 📂 llm/
LLM provider abstraction:

- **`llm_factory.py`**: Factory pattern for creating LLMs from multiple providers (OpenAI, Google, Anthropic, HuggingFace)

#### 📂 maps/
Location and mapping services:

- **`maps_service.py`**: OpenStreetMap integration (Nominatim/Overpass APIs) - Free, no API key required

#### 📂 models/
Data models using Pydantic:

- **`pydantic_models.py`**: Structured output models (TriageResult, FacilityList, FinalPlan, EmergencyAlert, AgentLog)

#### 📂 rag_pipeline/
Retrieval-Augmented Generation pipeline:

- **`vector_store.py`**: Vector database abstraction (supports Chroma and FAISS)
- **`retriever.py`**: Medical knowledge retriever with query enhancement
- **`setup_knowledge_base.py`**: Script to initialize medical knowledge base
- **`rag_tool.py`**: RAG tool wrapper for LangChain/CrewAI integration
- **`utils_rag.py`**: RAG utility functions

#### 📂 tools/
External tools and MCP server:

- **`mcp_server.py`**: Model Context Protocol server exposing PubMed and OpenStreetMap tools
- **`mcp_tools.py`**: MCP tool wrappers for CrewAI agent integration
- **`pubmed_tool.py`**: PubMed API integration (NCBI E-utilities - free API)
- **`pubmed_tool_mcp.py`**: PubMed MCP tool wrapper
- **`osm_tool_mcp.py`**: OpenStreetMap MCP tool wrapper
- **`medical_rag_tool.py`**: Medical RAG tool integration

#### 📂 utils/
Utility functions:

- **`logging.py`**: Logging utilities (SQLite database + JSON file logging)
- **`callbacks.py`**: LangChain callback handlers for monitoring agent activities
- **`formatting.py`**: Markdown report formatting utilities
- **`helpers.py`**: General helper functions (timestamps, directory setup)

#### 📄 orchestrator.py
Main orchestration pipeline - Coordinates all agents and manages the workflow

---

### 📂 docs/
Project documentation:

- **`ARCHITECTURE.md`**: System architecture overview
- **`PROJECT_STRUCTURE.md`**: Detailed project structure documentation
- **`QUICKSTART.md`**: Quick start guide for new users
- **`SETUP_GUIDE.md`**: Detailed setup instructions
- **`MCP_IMPLEMENTATION.md`**: MCP server implementation details
- **`CREWAI_ADK_IMPLEMENTATION.md`**: CrewAI and ADK agent implementation guide
- **`YAML_CONFIG_STRUCTURE.md`**: YAML configuration file structure
- **`IMPLEMENTATION_SUMMARY.md`**: Implementation status and summary
- **`LLM_ALTERNATIVES.md`**: Guide for switching LLM providers
- **`FREE_MAPS_ALTERNATIVE.md`**: Documentation for free maps service
- **`setup_gemini.md`**: Google Gemini specific setup guide

---

### 📂 tests/
Test suite:

- **`test_basic.py`**: Basic functionality tests

---

### 📂 data/
Runtime data directory (auto-generated):

- **`logs.db`**: SQLite database for structured agent activity logs
- **`logs.json`**: JSON log file for human-readable logs
- **`vector_db/`**: Vector database storage directory (Chroma)
  - Contains vector embeddings and indexes for RAG retrieval

---

### 📂 reports/
Generated medical reports:

- Contains Markdown files with generated medical guidance reports
- Files are automatically created when users save reports
- Naming format: `report_[condition_name].md`

---

## 🔑 Key File Locations

### Entry Points
- **CLI**: `main.py`
- **Web App**: `app.py`
- **Orchestrator**: `src/arogya_sahayak/orchestrator.py`

### Agent Implementations
- **CrewAI Agents**: `src/arogya_sahayak/agents/triage_agent.py`, `planner_agent.py`
- **ADK Agents**: `src/arogya_sahayak/agents/services_agent.py`, `logger_agent.py`
- **A2A Agent**: `src/arogya_sahayak/agents/escalation_agent.py`

### Configuration
- **Settings**: `src/arogya_sahayak/config/settings.py`
- **CrewAI Config**: `src/arogya_sahayak/agents/agent.yaml`, `task.yaml`

### Communication
- **A2A Protocol**: `src/arogya_sahayak/communication/a2a_protocol.py`
- **A2A Communicator**: `src/arogya_sahayak/communication/a2a.py`
- **Agent Cards**: `src/arogya_sahayak/communication/agent_cards.py`

### Tools & Services
- **MCP Server**: `src/arogya_sahayak/tools/mcp_server.py`
- **MCP Tools**: `src/arogya_sahayak/tools/mcp_tools.py`
- **PubMed Tool**: `src/arogya_sahayak/tools/pubmed_tool.py`
- **Maps Service**: `src/arogya_sahayak/maps/maps_service.py`

### RAG Pipeline
- **Vector Store**: `src/arogya_sahayak/rag_pipeline/vector_store.py`
- **Retriever**: `src/arogya_sahayak/rag_pipeline/retriever.py`
- **Setup Script**: `src/arogya_sahayak/rag_pipeline/setup_knowledge_base.py`

### Models
- **Pydantic Models**: `src/arogya_sahayak/models/pydantic_models.py`

### Logging & Callbacks
- **Logging Utils**: `src/arogya_sahayak/utils/logging.py`
- **Callbacks**: `src/arogya_sahayak/utils/callbacks.py`

---

## 📊 File Statistics

- **Total Python Files**: ~30 source files
- **Total Documentation Files**: ~11 markdown files
- **Configuration Files**: 3 YAML files, 1 TOML file
- **Agent Implementations**: 6 agents (2 CrewAI, 2 ADK, 1 A2A, 1 Logger)
- **Tools**: 6 tool implementations
- **Data Models**: 7 Pydantic models

---

## 🗂️ Package Structure Summary

```
arogya_sahayak/
├── agents/        (6 agents + config)
├── communication/ (3 files - A2A protocol)
├── config/        (1 file - settings)
├── llm/           (1 file - factory)
├── maps/          (1 file - OSM service)
├── models/        (1 file - Pydantic models)
├── rag_pipeline/  (5 files - RAG implementation)
├── tools/         (6 files - MCP + external tools)
├── utils/         (4 files - utilities)
└── orchestrator.py (1 file - main coordinator)
```

---

## 📝 Notes

1. **Virtual Environment**: The `venv/` directory is typically excluded from version control and documentation
2. **Generated Files**: Files in `data/` and `reports/` are auto-generated at runtime
3. **Cache Files**: `__pycache__/` directories are auto-generated Python bytecode caches
4. **Configuration**: All configuration is done via environment variables and YAML files
5. **Entry Points**: Two entry points - CLI (`main.py`) and Web App (`app.py`)

---

*Last Updated: Project completion date*
*Documentation Version: 1.0*

