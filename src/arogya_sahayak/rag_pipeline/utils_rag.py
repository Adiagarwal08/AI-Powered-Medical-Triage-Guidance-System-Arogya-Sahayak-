"""
RAG (Retrieval-Augmented Generation) utilities for medical knowledge retrieval
"""
import os
from typing import List, Dict, Any
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS, Chroma
from langchain_community.document_loaders import CSVLoader, JSONLoader
try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except ImportError:
    try:
        from langchain.text_splitter import RecursiveCharacterTextSplitter
    except ImportError:
        from langchain_core.text_splitter import RecursiveCharacterTextSplitter
# Try new import path first (langchain >= 0.1.0)
try:
    from langchain_core.documents import Document
except ImportError:
    # Fallback for older langchain versions
    from langchain.schema import Document
import pandas as pd
import json


class KnowledgeBase:
    """Manages medical knowledge base documents"""
    
    def __init__(self, kb_dir: str = "knowledge_base"):
        self.kb_dir = kb_dir
        self.symptom_kb_path = os.path.join(kb_dir, "symptom_triage_kb.csv")
        self.first_aid_kb_path = os.path.join(kb_dir, "first_aid_kb.json")
        
    def create_sample_kb(self):
        """Create sample knowledge base files if they don't exist"""
        os.makedirs(self.kb_dir, exist_ok=True)
        
        # Create symptom triage KB
        if not os.path.exists(self.symptom_kb_path):
            symptom_data = {
                "symptoms": [
                    "fever, sore throat, fatigue",
                    "fever, cough, body ache",
                    "chest pain, shortness of breath",
                    "headache, nausea, dizziness",
                    "abdominal pain, vomiting",
                    "rash, itching, swelling"
                ],
                "condition": [
                    "viral fever/pharyngitis",
                    "flu/respiratory infection",
                    "possible cardiac issue",
                    "migraine/vertigo",
                    "gastroenteritis",
                    "allergic reaction"
                ],
                "severity": [
                    "moderate",
                    "moderate",
                    "critical",
                    "moderate",
                    "moderate",
                    "high"
                ],
                "recommended_action": [
                    "rest, hydration, OTC paracetamol, monitor temperature",
                    "rest, fluids, OTC fever reducer, consult if persists >3 days",
                    "EMERGENCY: seek immediate medical attention",
                    "rest in dark room, hydration, OTC pain reliever",
                    "clear fluids, avoid solid food, rest",
                    "identify allergen, antihistamine if mild, emergency if severe"
                ],
                "red_flags": [
                    "fever > 102°F, difficulty swallowing",
                    "fever > 103°F, difficulty breathing",
                    "chest pain, shortness of breath, sweating",
                    "severe headache with vision changes",
                    "severe pain, blood in vomit",
                    "swelling of face/throat, difficulty breathing"
                ]
            }
            pd.DataFrame(symptom_data).to_csv(self.symptom_kb_path, index=False)
        
        # Create first aid KB
        if not os.path.exists(self.first_aid_kb_path):
            first_aid_data = {
                "conditions": [
                    {
                        "condition": "fever",
                        "self_care": "Take paracetamol (500-1000mg every 4-6 hours), stay hydrated, rest, cool compress",
                        "when_to_seek_help": "Fever > 103°F, persists >3 days, severe headache, rash"
                    },
                    {
                        "condition": "sore throat",
                        "self_care": "Gargle with warm salt water, stay hydrated, rest voice, OTC throat lozenges",
                        "when_to_seek_help": "Difficulty swallowing, breathing problems, persists >1 week"
                    },
                    {
                        "condition": "cough",
                        "self_care": "Stay hydrated, honey and warm water, avoid irritants, rest",
                        "when_to_seek_help": "Persistent cough >2 weeks, blood in sputum, difficulty breathing"
                    }
                ]
            }
            with open(self.first_aid_kb_path, 'w') as f:
                json.dump(first_aid_data, f, indent=2)
    
    def load_documents(self) -> List[Document]:
        """Load all knowledge base documents"""
        documents = []
        
        # Load symptom triage KB
        if os.path.exists(self.symptom_kb_path):
            df = pd.read_csv(self.symptom_kb_path)
            for _, row in df.iterrows():
                doc_text = f"""
                Symptoms: {row['symptoms']}
                Condition: {row['condition']}
                Severity: {row['severity']}
                Recommended Action: {row['recommended_action']}
                Red Flags: {row['red_flags']}
                """
                documents.append(Document(
                    page_content=doc_text.strip(),
                    metadata={"source": "symptom_triage_kb", "type": "triage"}
                ))
        
        # Load first aid KB
        if os.path.exists(self.first_aid_kb_path):
            with open(self.first_aid_kb_path, 'r') as f:
                first_aid_data = json.load(f)
                for item in first_aid_data.get("conditions", []):
                    doc_text = f"""
                    Condition: {item['condition']}
                    Self Care: {item['self_care']}
                    When to Seek Help: {item['when_to_seek_help']}
                    """
                    documents.append(Document(
                        page_content=doc_text.strip(),
                        metadata={"source": "first_aid_kb", "type": "first_aid"}
                    ))
        
        return documents


class RAGRetriever:
    """RAG retriever for medical knowledge"""
    
    def __init__(self, kb_dir: str = "knowledge_base", vector_db_type: str = "faiss"):
        self.kb_dir = kb_dir
        self.vector_db_type = vector_db_type
        self.embeddings = OpenAIEmbeddings()
        self.vectorstore = None
        self.knowledge_base = KnowledgeBase(kb_dir)
        
    def initialize(self):
        """Initialize the vector store with knowledge base"""
        # Create sample KB if needed
        self.knowledge_base.create_sample_kb()
        
        # Load documents
        documents = self.knowledge_base.load_documents()
        
        if not documents:
            raise ValueError("No documents found in knowledge base")
        
        # Split documents
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        splits = text_splitter.split_documents(documents)
        
        # Create vector store
        if self.vector_db_type == "faiss":
            self.vectorstore = FAISS.from_documents(splits, self.embeddings)
            # Save to disk
            os.makedirs("vectorstore", exist_ok=True)
            self.vectorstore.save_local("vectorstore/faiss_index")
        else:
            self.vectorstore = Chroma.from_documents(
                splits,
                self.embeddings,
                persist_directory="vectorstore/chroma_db"
            )
    
    def retrieve(self, query: str, k: int = 3) -> List[Document]:
        """Retrieve relevant documents for a query"""
        if self.vectorstore is None:
            self.initialize()
        
        return self.vectorstore.similarity_search(query, k=k)
    
    def retrieve_with_scores(self, query: str, k: int = 3) -> List[tuple]:
        """Retrieve documents with similarity scores"""
        if self.vectorstore is None:
            self.initialize()
        
        return self.vectorstore.similarity_search_with_score(query, k=k)
    
    def format_context(self, documents: List[Document]) -> str:
        """Format retrieved documents as context string"""
        context_parts = []
        for i, doc in enumerate(documents, 1):
            context_parts.append(f"[Source {i}]\n{doc.page_content}\n")
        return "\n".join(context_parts)

