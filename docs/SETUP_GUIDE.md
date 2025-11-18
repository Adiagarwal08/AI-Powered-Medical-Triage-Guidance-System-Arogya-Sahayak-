# 🚀 Complete Setup Guide - Arogya Sahayak

This guide provides step-by-step instructions to run the Arogya Sahayak project from scratch.

## Prerequisites

Before starting, ensure you have:
- **Python 3.9 or higher** installed on your system
- **OpenAI API Key** (required) - Get one from [OpenAI Platform](https://platform.openai.com/api-keys)
- **Location Services**: The project uses **free OpenStreetMap** service that works without any API key or billing!

---

## Step 1: Verify Python Installation

Open your terminal/command prompt and check your Python version:

```bash
python --version
```

or

```bash
python3 --version
```

**Expected output:** Python 3.9.x, 3.10.x, 3.11.x, or higher

If Python is not installed, download it from [python.org](https://www.python.org/downloads/)

---

## Step 2: Navigate to Project Directory

Navigate to the project root directory:

```bash
cd arogya-sahayak
```

or if you're in a different location:

```bash
cd C:\arogya-sahayak
```

---

## Step 3: Create a Virtual Environment (Recommended)

It's best practice to use a virtual environment to isolate project dependencies:

### For Windows (PowerShell):
```bash
python -m venv venv
```

### Activate the virtual environment:

**Windows (PowerShell):**
```bash
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```bash
venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

You should see `(venv)` at the beginning of your command prompt, indicating the virtual environment is active.

---

## Step 4: Install Dependencies

Install all required Python packages from `requirements.txt`:

```bash
pip install -r requirements.txt
```

This will install:
- CrewAI (multi-agent framework)
- LangChain (LLM framework)
- OpenAI (API client)
- FAISS/ChromaDB (vector databases)
- Pydantic (data validation)
- And other dependencies

**Expected output:** You'll see packages being downloaded and installed. This may take a few minutes.

**Note:** If you encounter any errors during installation, make sure:
- You have an active internet connection
- Your Python version is 3.9 or higher
- pip is up to date: `python -m pip install --upgrade pip`

---

## Step 5: Configure Environment Variables

Create a `.env` file in the project root directory to store your API keys.

### Create the .env file:

**Windows (PowerShell):**
```bash
New-Item -Path .env -ItemType File
```

**Windows (Command Prompt):**
```bash
type nul > .env
```

**Linux/Mac:**
```bash
touch .env
```

### Edit the .env file:

Open `.env` in a text editor and add the following:

```env
# Required: OpenAI API Key
OPENAI_API_KEY=sk-your-openai-api-key-here

# Note: Location services use free OpenStreetMap (no API key needed!)

# Optional: LLM Configuration (defaults shown)
LLM_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small
TEMPERATURE=0.3

# Optional: Vector Database Configuration
VECTOR_DB_TYPE=chroma
VECTOR_DB_PATH=./data/vector_db

# Optional: Logging Configuration
LOG_DB_PATH=./data/logs.db
LOG_JSON_PATH=./data/logs.json
```

**Important:**
- Replace `sk-your-openai-api-key-here` with your actual OpenAI API key
- **Location Services**: The system uses the **free OpenStreetMap service** (no API key or billing required!)
- OpenStreetMap works well for finding nearby medical facilities

---

## Step 6: Initialize the Knowledge Base

The project requires a vector database with medical knowledge. Initialize it by running:

```bash
python scripts/setup_knowledge_base.py
```

**Expected output:**
```
Creating medical knowledge base...
Total documents: 11
Adding documents to vector store...
✅ Knowledge base created successfully!
Location: ./data/vector_db

Testing retrieval...
Query: 'fever and sore throat'
Retrieved 2 documents
...
```

This script:
- Creates the vector database directory (`./data/vector_db`)
- Adds sample medical knowledge documents
- Tests the retrieval system

**Note:** If you see any errors, make sure:
- Your `.env` file is properly configured with `OPENAI_API_KEY`
- You have an active internet connection (needed for OpenAI embeddings)

---

## Step 7: Run the Application

Start the main application:

```bash
python main.py
```

**Expected output:**
```
============================================================
🩺 Arogya Sahayak - AI-Powered Medical Triage System
============================================================

Enter your symptoms (or 'quit' to exit):

Symptoms: 
```

---

## Step 8: Using the Application

### Example Usage:

1. **Enter symptoms** when prompted:
   ```
   Symptoms: fever and sore throat
   ```

2. **Enter location** (optional):
   ```
   Location (optional - press Enter to skip):
     Format: lat,lng (e.g., 28.6139,77.2090): 28.6139,77.2090
   ```
   Or just press Enter to skip location.

3. **View the results** - The system will:
   - Analyze your symptoms
   - Provide triage assessment
   - Suggest self-care steps
   - Show nearby medical facilities (if location provided)
   - Detect any emergency conditions

4. **Save report** (optional):
   ```
   Save report to file? (y/n): y
   ```

5. **Exit** the application:
   ```
   Symptoms: quit
   ```

---

## Troubleshooting

### Issue: "OPENAI_API_KEY not set"
**Solution:**
- Make sure you created a `.env` file in the project root
- Verify the file contains: `OPENAI_API_KEY=sk-...`
- Check that there are no extra spaces or quotes around the key
- Restart your terminal after creating/editing `.env`

### Issue: "ModuleNotFoundError" or "No module named 'X'"
**Solution:**
- Make sure you activated your virtual environment
- Reinstall dependencies: `pip install -r requirements.txt`
- Check that you're using the correct Python interpreter

### Issue: "Vector database not found"
**Solution:**
- Run the setup script: `python scripts/setup_knowledge_base.py`
- Make sure the script completed successfully
- Check that `./data/vector_db` directory exists

### Issue: "Permission denied" or "Access denied"
**Solution (Windows):**
- Run PowerShell/Command Prompt as Administrator
- Or check file/folder permissions

### Issue: Installation fails for specific packages
**Solution:**
- Update pip: `python -m pip install --upgrade pip`
- Try installing packages individually to identify the problematic one
- Check Python version compatibility (requires 3.9+)

### Issue: Location services not working
**Solution:**
- The system uses the **free OpenStreetMap service** (no API key needed)
- It works automatically and finds nearby pharmacies, clinics, and hospitals using OpenStreetMap data
- If you encounter issues, check your internet connection and verify location coordinates are valid

---

## Testing the Installation

Run the test suite to verify everything is working:

```bash
pytest tests/
```

---

## Project Structure

```
arogya-sahayak/
├── src/                    # Source code
│   ├── agents/            # Agent implementations
│   ├── rag/               # RAG pipeline and vector store
│   ├── communication/     # Agent-to-agent communication
│   ├── config.py          # Configuration management
│   ├── orchestrator.py    # Main orchestration logic
│   └── ...
├── scripts/               # Setup scripts
│   └── setup_knowledge_base.py
├── tests/                 # Test files
├── data/                  # Vector DB and logs (created after setup)
├── main.py               # Entry point
├── requirements.txt      # Dependencies
└── .env                  # Environment variables (you create this)
```

---

## Quick Reference Commands

```bash
# 1. Activate virtual environment
.\venv\Scripts\Activate.ps1  # Windows PowerShell
venv\Scripts\activate.bat    # Windows CMD
source venv/bin/activate     # Linux/Mac

# 2. Install dependencies
pip install -r requirements.txt

# 3. Setup knowledge base
python scripts/setup_knowledge_base.py

# 4. Run application
python main.py

# 5. Run tests
pytest tests/

# 6. Deactivate virtual environment (when done)
deactivate
```

---

## Important Notes

⚠️ **Medical Disclaimer:**
This is a demonstration system and should **NOT** be used for actual medical diagnosis. Always consult qualified healthcare professionals for medical advice.

---

## Next Steps

After successful setup:
1. Try different symptom queries to test the system
2. Explore the codebase to understand the architecture
3. Customize agents for your specific use case
4. Add more medical knowledge to the vector database
5. Integrate with real healthcare APIs

---

## Getting Help

If you encounter issues not covered in this guide:
1. Check the `README.md` and `QUICKSTART.md` files
2. Review error messages carefully
3. Verify all prerequisites are met
4. Ensure API keys are valid and have sufficient credits

---

**Happy coding! 🩺**

