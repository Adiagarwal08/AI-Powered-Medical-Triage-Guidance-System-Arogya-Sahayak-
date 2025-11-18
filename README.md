# 🩺 Arogya Sahayak - AI-Powered Medical Triage & Guidance System

An intelligent multi-agent system that provides safe, protocol-based symptom assessment and actionable medical guidance using CrewAI, ADK, and LangChain.

## 🎯 Features

- **Safe Triage**: Structured, symptom-based reasoning with RAG
- **Actionable Plans**: Suggests next steps (home care, pharmacy visit, doctor consultation)
- **Geo-located Services**: Finds open medical facilities nearby using real-time data
- **Responsible Escalation**: Immediately advises emergency action for red-flag symptoms
- **Transparent Logging**: Auditable logging of all decisions and reasoning

## 🏗️ Architecture

The system consists of 5 specialized agents:

1. **Symptom Triage Agent** (CrewAI + RAG) - Primary reasoning and symptom assessment
2. **Local Services Agent** (ADK) - Finds nearby open medical facilities
3. **Decision & Action Planner Agent** (CrewAI + RAG) - Generates actionable plans
4. **Emergency Escalation Agent** (Google A2A Protocol) - Detects and handles critical conditions
5. **Logger & Monitor Agent** (ADK) - Ensures transparency and traceability

## 🚀 Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

3. **Initialize knowledge base:**
   ```bash
   python src/arogya_sahayak/rag_pipeline/setup_knowledge_base.py
   ```

4. **Run the system:**
   
   **CLI Version:**
   ```bash
   python main.py
   ```
   
   **Web App (Streamlit):**
   ```bash
   streamlit run app.py
   ```
   The web app will open automatically in your default browser at `http://localhost:8501`

## 📋 Requirements

- Python 3.9+
- OpenAI API Key (or Google Gemini API Key for free tier)
  - **Location Services:** The project uses free OpenStreetMap-based service that works without any API key or billing!
- Streamlit (for web app) - automatically installed with `requirements.txt`

## 🧪 Testing

```bash
pytest tests/
```

## 📝 License

MIT
