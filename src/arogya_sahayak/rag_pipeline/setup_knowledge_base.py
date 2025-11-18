"""
Setup script to initialize medical knowledge base
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

# Try new import path first (langchain >= 0.1.0)
try:
    from langchain_core.documents import Document
except ImportError:
    # Fallback for older langchain versions
    from langchain.schema import Document
from src.arogya_sahayak.rag_pipeline.vector_store import MedicalVectorStore
from src.arogya_sahayak.config.settings import settings
from src.arogya_sahayak.utils import ensure_data_dir


def create_sample_knowledge_base():
    """Create sample medical knowledge base"""
    
    # Sample medical knowledge documents
    documents = [
        # Triage Knowledge
        Document(
            page_content="""
            Fever and Sore Throat - Triage Guidelines:
            Mild to moderate fever (below 102°F) with sore throat is typically viral in nature.
            Triage Level: Mild to Moderate
            Red Flags: Fever above 103°F, difficulty swallowing, severe pain, rash
            Recommended Action: Rest, hydration, OTC paracetamol (500mg every 6 hours)
            """,
            metadata={"type": "triage", "condition": "fever_sore_throat"}
        ),
        Document(
            page_content="""
            Headache Assessment:
            Tension headaches are common and usually mild. Migraines may be moderate to severe.
            Triage Level: Mild (tension) to Moderate (migraine)
            Red Flags: Sudden severe headache, headache with fever and neck stiffness, vision changes
            Recommended Action: Rest in dark room, hydration, OTC pain relievers
            """,
            metadata={"type": "triage", "condition": "headache"}
        ),
        Document(
            page_content="""
            Chest Pain - CRITICAL:
            Chest pain requires immediate medical attention, especially if accompanied by:
            - Shortness of breath
            - Pain radiating to arm or jaw
            - Nausea or sweating
            - History of heart disease
            Triage Level: CRITICAL
            Red Flags: All chest pain should be considered a red flag
            Recommended Action: IMMEDIATE emergency services (108)
            """,
            metadata={"type": "triage", "condition": "chest_pain", "severity": "critical"}
        ),
        Document(
            page_content="""
            Abdominal Pain Assessment:
            Mild abdominal pain may be due to indigestion or gas. Moderate pain may indicate infection.
            Triage Level: Mild to Moderate
            Red Flags: Severe pain, persistent vomiting, blood in stool, high fever
            Recommended Action: Rest, avoid solid foods, clear liquids only
            """,
            metadata={"type": "triage", "condition": "abdominal_pain"}
        ),
        Document(
            page_content="""
            Cough and Cold Symptoms:
            Common cold symptoms include runny nose, cough, mild fever, body aches.
            Triage Level: Mild
            Red Flags: High fever (>102°F), difficulty breathing, chest pain, persistent cough >2 weeks
            Recommended Action: Rest, hydration, steam inhalation, OTC cold medications
            """,
            metadata={"type": "triage", "condition": "cough_cold"}
        ),
        
        # First Aid & Self-Care Knowledge
        Document(
            page_content="""
            First Aid for Fever:
            1. Take paracetamol (500-1000mg) every 6 hours as needed
            2. Stay well hydrated - drink water, oral rehydration solution
            3. Rest in a cool, well-ventilated room
            4. Use cool compresses on forehead
            5. Monitor temperature every 4 hours
            6. Seek medical attention if fever persists >3 days or exceeds 103°F
            """,
            metadata={"type": "first_aid", "condition": "fever"}
        ),
        Document(
            page_content="""
            Self-Care for Sore Throat:
            1. Gargle with warm salt water (1/2 tsp salt in 1 cup water) 3-4 times daily
            2. Stay hydrated with warm liquids (tea, soup)
            3. Avoid irritants (smoke, spicy foods)
            4. Use throat lozenges or sprays
            5. Rest your voice
            6. If symptoms persist >5 days or worsen, consult doctor
            """,
            metadata={"type": "first_aid", "condition": "sore_throat"}
        ),
        Document(
            page_content="""
            Home Care for Headache:
            1. Rest in a quiet, dark room
            2. Apply cold or warm compress to forehead
            3. Stay hydrated
            4. Take OTC pain reliever (paracetamol or ibuprofen)
            5. Practice relaxation techniques
            6. Avoid triggers (bright lights, loud noises)
            7. Seek medical attention if headache is severe, sudden, or accompanied by other symptoms
            """,
            metadata={"type": "first_aid", "condition": "headache"}
        ),
        Document(
            page_content="""
            Self-Care for Mild Abdominal Pain:
            1. Rest and avoid strenuous activity
            2. Drink clear fluids (water, broth)
            3. Avoid solid foods initially
            4. Apply warm compress to abdomen
            5. Avoid spicy, fatty, or heavy foods
            6. Monitor for worsening symptoms
            7. Seek immediate care if pain becomes severe or persistent
            """,
            metadata={"type": "first_aid", "condition": "abdominal_pain"}
        ),
        Document(
            page_content="""
            Home Treatment for Cough and Cold:
            1. Rest and stay warm
            2. Drink plenty of fluids (warm water, herbal tea)
            3. Use steam inhalation 2-3 times daily
            4. Gargle with salt water for throat irritation
            5. Use OTC cough suppressants or expectorants as needed
            6. Maintain good hygiene to prevent spread
            7. Consult doctor if symptoms persist >10 days or worsen
            """,
            metadata={"type": "first_aid", "condition": "cough_cold"}
        ),
        Document(
            page_content="""
            General Self-Care Principles:
            - Always prioritize rest and hydration
            - Monitor symptoms closely
            - Follow medication instructions carefully
            - Know when to seek professional medical help
            - Keep emergency numbers accessible (108)
            - Maintain a basic first aid kit at home
            """,
            metadata={"type": "first_aid", "condition": "general"}
        ),
    ]
    
    print("Creating medical knowledge base...")
    print(f"Total documents: {len(documents)}")
    
    # Initialize vector store
    vector_store = MedicalVectorStore()
    
    # Add documents
    print("Adding documents to vector store...")
    vector_store.add_documents(documents)
    
    print("SUCCESS: Knowledge base created successfully!")
    print(f"Location: {settings.vector_db_path}")
    
    # Test retrieval
    print("\nTesting retrieval...")
    test_query = "fever and sore throat"
    results = vector_store.similarity_search(test_query, k=2)
    print(f"Query: '{test_query}'")
    print(f"Retrieved {len(results)} documents")
    for i, doc in enumerate(results, 1):
        print(f"\nResult {i}:")
        print(f"  Content: {doc.page_content[:100]}...")
        print(f"  Metadata: {doc.metadata}")


if __name__ == "__main__":
    # Check for LLM/embedding provider configuration
    import os
    llm_provider = os.getenv("LLM_PROVIDER", "openai").lower()
    embedding_provider = os.getenv("EMBEDDING_PROVIDER", "openai").lower()
    
    # Check if we have a valid configuration
    has_openai_key = bool(settings.openai_api_key)
    has_google_key = bool(os.getenv("GOOGLE_API_KEY"))
    has_anthropic_key = bool(os.getenv("ANTHROPIC_API_KEY"))
    
    # For embeddings, we need at least one provider configured
    has_embedding_provider = (
        (embedding_provider == "openai" and has_openai_key) or
        (embedding_provider == "huggingface" and bool(os.getenv("HUGGINGFACE_API_KEY"))) or
        ((embedding_provider == "google" or embedding_provider == "gemini") and has_google_key)
    )
    
    if not has_embedding_provider:
        print("=" * 60)
        print("ERROR: No embedding provider configured!")
        print("=" * 60)
        print()
        print("The setup script needs embeddings to create the vector database.")
        print()
        print("You have several FREE options:")
        print()
        print("OPTION 1: Use Google Gemini (Same as your LLM!) - RECOMMENDED FOR YOU")
        print("  Since you're using Gemini for LLM, use it for embeddings too!")
        print("  Just add to .env:")
        print("     EMBEDDING_PROVIDER=google")
        print("     EMBEDDING_MODEL=models/text-embedding-004")
        print("  (Uses the same GOOGLE_API_KEY you already have)")
        print()
        print("OPTION 2: Use OpenAI (Requires API Key)")
        print("  1. Get API key from: https://platform.openai.com/account/api-keys")
        print("  2. Add to .env:")
        print("     OPENAI_API_KEY=sk-your-key-here")
        print("     EMBEDDING_PROVIDER=openai")
        print()
        print("OPTION 3: Use Hugging Face (Free Tier)")
        print("  1. Get token from: https://huggingface.co/settings/tokens")
        print("  2. Add to .env:")
        print("     HUGGINGFACE_API_KEY=your-token-here")
        print("     EMBEDDING_PROVIDER=huggingface")
        print()
        print("For LLM (optional, can be different from embeddings):")
        print("  LLM_PROVIDER=google  # or anthropic, openai")
        print("  LLM_MODEL=gemini-pro  # or claude-3-haiku, gpt-4o-mini, etc.")
        print()
        print("See QUICK_SWITCH_GUIDE.md for detailed instructions!")
        print()
        print("=" * 60)
        sys.exit(1)
    
    try:
        create_sample_knowledge_base()
    except Exception as e:
        error_msg = str(e)
        if "401" in error_msg or "API key" in error_msg or "invalid_request_error" in error_msg:
            print("=" * 60)
            print("❌ ERROR: Invalid or missing OpenAI API key!")
            print("=" * 60)
            print()
            print("The API key in your .env file is either:")
            print("- Missing or empty")
            print("- Invalid or expired")
            print("- Not properly formatted")
            print()
            print("To fix this:")
            print("1. Check your .env file exists in the project root")
            print("2. Verify the OPENAI_API_KEY is set correctly:")
            print("   OPENAI_API_KEY=sk-...")
            print("3. Make sure there are no extra spaces or quotes")
            print("4. Get a new API key from: https://platform.openai.com/account/api-keys")
            print()
            print("=" * 60)
        elif "429" in error_msg or "quota" in error_msg.lower() or "RateLimitError" in str(type(e).__name__):
            print("=" * 60)
            print("ERROR: OpenAI API Quota Exceeded!")
            print("=" * 60)
            print()
            print("Your OpenAI API key is valid, but your account has exceeded its quota.")
            print()
            print("To fix this:")
            print("1. Check your OpenAI account billing: https://platform.openai.com/account/billing")
            print("2. Add payment method if needed")
            print("3. Check your usage limits and current quota")
            print("4. Wait a bit if you hit rate limits (429 errors)")
            print()
            print("Error details:", str(e))
            print()
            print("=" * 60)
        else:
            print(f"ERROR: Error setting up knowledge base: {e}")
            import traceback
            traceback.print_exc()
        sys.exit(1)

