# 🚀 Quick Start Guide

## Prerequisites

- Python 3.9 or higher
- OpenAI API key (or Google Gemini API key for free tier)
- **Location Services**: The project uses **free OpenStreetMap** service (no API key needed)!

## Installation Steps

### 1. Install Dependencies

```bash
cd arogya-sahayak
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your API keys
# Required: OPENAI_API_KEY
# Note: Location services use free OpenStreetMap (no API key needed)
```

### 3. Initialize Knowledge Base

```bash
python src/arogya_sahayak/rag_pipeline/setup_knowledge_base.py
```

This will create the vector database with sample medical knowledge.

### 4. Run the System

```bash
python main.py
```

## Usage Example

```
Enter your symptoms (or 'quit' to exit):

Symptoms: fever and sore throat

Location (optional - press Enter to skip):
  Format: lat,lng (e.g., 28.6139,77.2090): 

🔍 Processing your query...
------------------------------------------------------------

📋 Medical Guidance Report
============================================================
### 🩺 Arogya Sahayak Guidance

**Condition:** viral fever

**Recommended Action:**
Rest, hydration, OTC paracetamol (500mg every 6 hours)

**Self-Care Steps:**
- Take paracetamol (500-1000mg) every 6 hours as needed
- Stay well hydrated - drink water, oral rehydration solution
- Rest in a cool, well-ventilated room

**Nearby Facilities:**
| Name | Distance | Status |
|------|----------|--------|
| Apollo Pharmacy | 1.2 km | open |
| MedPlus | 2.1 km | open |

------------------------------------------------------------
```

## Project Structure

```
arogya-sahayak/
├── src/
│   ├── agents/          # All agent implementations
│   ├── rag/             # RAG pipeline and vector store
│   ├── communication/   # A2A communication
│   ├── models.py        # Pydantic models
│   ├── config.py        # Configuration
│   ├── utils.py         # Utility functions
│   └── orchestrator.py  # Main orchestration
├── scripts/             # Setup scripts
├── tests/               # Test files
├── data/                # Vector DB and logs
├── main.py              # Entry point
└── requirements.txt     # Dependencies
```

## Testing

```bash
pytest tests/
```

## Troubleshooting

### Issue: "OPENAI_API_KEY not set"
- Make sure you've created `.env` file with your OpenAI API key
- Format: `OPENAI_API_KEY=sk-...`

### Issue: Vector database not found
- Run `python scripts/setup_knowledge_base.py` to initialize

### Issue: Location services not working
- The system uses the **free OpenStreetMap service** (no API key needed)
- It works automatically and finds real nearby medical facilities
- The service uses OpenStreetMap data and works well for most use cases

## Next Steps

1. Add more medical knowledge to the vector database
2. Customize agents for your specific use case
3. Integrate with real healthcare APIs
4. Deploy as a web service

## Important Notes

⚠️ **This is a demonstration system and should NOT be used for actual medical diagnosis.**

Always consult qualified healthcare professionals for medical advice.

