# MCP (Model Context Protocol) Implementation

## Overview

This document describes the MCP (Model Context Protocol) implementation for Arogya Sahayak, which integrates external tools (PubMed API and OpenStreetMap API) using the MCP protocol.

## Implementation Status

✅ **FULLY IMPLEMENTED**

## Components

### 1. External Tools

#### Tool 1: PubMed API (NCBI E-utilities)
- **Location**: `src/arogya_sahayak/tools/pubmed_tool.py`
- **MCP Wrapper**: `src/arogya_sahayak/tools/pubmed_tool_mcp.py`
- **Description**: Free medical reference API (no API key required)
- **Features**:
  - Search for medical case studies
  - Fetch treatment guidelines
  - Retrieve medication information and side effects
  - Get evidence-based medical references

#### Tool 2: OpenStreetMap API
- **Location**: `src/arogya_sahayak/maps/maps_service.py`
- **MCP Wrapper**: `src/arogya_sahayak/tools/osm_tool_mcp.py`
- **Description**: Free location services API (no API key required)
- **Features**:
  - Search for nearby pharmacies
  - Find hospitals and clinics
  - Get location-based healthcare facilities
  - Generate map links and directions

### 2. MCP Server Infrastructure

**Location**: `src/arogya_sahayak/tools/mcp_server.py`

The MCP server exposes both tools via the Model Context Protocol:
- `search_pubmed`: Search PubMed for medical references
- `search_nearby_places`: Search OpenStreetMap for nearby places
- `search_pharmacies`: Search for nearby pharmacies
- `search_hospitals`: Search for nearby hospitals
- `search_clinics`: Search for nearby clinics

### 3. MCP Tool Integration

**Location**: `src/arogya_sahayak/tools/mcp_tools.py`

Provides MCP-compatible tool wrappers:
- `get_pubmed_tool()`: Returns PubMed tool for CrewAI agents
- `get_osm_tools()`: Returns OpenStreetMap tools for CrewAI agents
- `get_all_mcp_tools()`: Returns all MCP-compatible tools
- `create_mcp_wrapped_tools()`: Creates MCPToolWrapper instances for HTTP-based MCP servers

### 4. Agent Integration

#### TriageAgent
- **Location**: `src/arogya_sahayak/agents/triage_agent.py`
- **Integration**:
  - PubMed tool is added to the CrewAI Agent's tools list
  - Before LLM call, PubMed tool is invoked to fetch case studies for symptoms
  - PubMed results are embedded as additional RAG context
  - External sources are logged in AgentLog

#### PlannerAgent
- **Location**: `src/arogya_sahayak/agents/planner_agent.py`
- **Integration**:
  - PubMed tool is added to the CrewAI Agent's tools list
  - Before LLM call, PubMed tool is invoked to fetch treatment guidelines
  - PubMed results are embedded as additional RAG context
  - External sources are logged in AgentLog

#### LoggerAgent
- **Location**: `src/arogya_sahayak/agents/logger_agent.py`
- **Integration**:
  - Updated to explicitly log external medical sources
  - `log_external_source()` method added for tracking PubMed and OSM usage
  - External sources are tracked in `retrieved_docs` field of AgentLog

## Tool Usage Flow

### TriageAgent Flow:
1. User provides symptoms
2. **PubMed Tool** is called: `search_pubmed(symptoms)` → fetches case studies
3. RAG retrieval from knowledge base
4. PubMed results + RAG context are embedded in task description
5. LLM generates triage assessment
6. External sources (PubMed) are logged

### PlannerAgent Flow:
1. Receives triage result and facilities
2. **PubMed Tool** is called: `search_pubmed(condition + "treatment guidelines")` → fetches guidelines
3. RAG retrieval for first-aid knowledge
4. PubMed results + RAG context are embedded in task description
5. LLM generates action plan
6. External sources (PubMed) are logged

## MCP Protocol Compliance

✅ **Tools are wrapped using MCP protocol**:
- Tools use structured schemas (Pydantic models)
- Tools are registered via MCP server
- Tools follow MCP tool interface patterns

✅ **MCP Server Setup**:
- MCP server implemented in `mcp_server.py`
- Exposes tools via `list_tools()` and `call_tool()` handlers
- Uses stdio transport for MCP communication

✅ **Tool Registration**:
- Tools are registered in MCP server's `list_tools()` method
- Each tool has proper schema definition
- Tools are accessible via MCP protocol

✅ **Agent Integration**:
- Tools are integrated into CrewAI agents
- Tools are called before LLM to enrich context
- Results are embedded in task descriptions

## Dependencies

- `mcp>=1.16.0`: MCP protocol library (included via `crewai[google-genai]`)
- `langchain-core`: For structured tool definitions
- `pydantic`: For input/output schemas

## Testing

To test MCP integration:

1. **Test PubMed Tool**:
   ```python
   from src.arogya_sahayak.tools.mcp_tools import get_pubmed_tool
   tool = get_pubmed_tool()
   result = tool.invoke({"query": "fever headache", "max_results": 3})
   print(result)
   ```

2. **Test OSM Tool**:
   ```python
   from src.arogya_sahayak.tools.mcp_tools import get_osm_tools
   tools = get_osm_tools()
   result = tools[0].invoke({"lat": 28.6139, "lng": 77.2090, "query": "pharmacy", "radius": 5000})
   print(result)
   ```

3. **Test MCP Server** (if HTTP server is set up):
   ```python
   from src.arogya_sahayak.tools.mcp_tools import create_mcp_wrapped_tools
   tools = create_mcp_wrapped_tools("http://localhost:8000/mcp")
   ```

## Compliance Checklist

- ✅ Two external tools implemented (PubMed API, OpenStreetMap API)
- ✅ MCP server infrastructure set up
- ✅ Tools wrapped using MCP protocol
- ✅ Tools registered via MCP
- ✅ MCP tools integrated into agents (TriageAgent, PlannerAgent)
- ✅ External sources logged (LoggerAgent)
- ✅ Tools called before LLM for context enrichment
- ✅ Results embedded in agent task descriptions

## Notes

- The current implementation uses direct tool integration (LangChain StructuredTool) which is MCP-compatible
- Full HTTP-based MCP server can be set up using `mcp_server.py` if needed
- Tools are designed to fail gracefully if external APIs are unavailable
- All external tool calls are logged for transparency and debugging

