"""
Symptom Triage Agent - CrewAI implementation with RAG
"""
import time
import json
import re
from typing import Dict, Any, List, Optional
from crewai import Agent, Task, Crew
import os

from src.arogya_sahayak.models import TriageResult, AgentLog, TriageLevel
from src.arogya_sahayak.rag_pipeline.retriever import MedicalRetriever
from src.arogya_sahayak.config.settings import settings
from src.arogya_sahayak.utils import get_timestamp, log_to_db, log_to_json
from src.arogya_sahayak.llm import create_llm
from src.arogya_sahayak.tools.mcp_tools import get_pubmed_tool
from src.arogya_sahayak.agents.crewai_config_loader import (
    load_agent_config,
    load_task_config,
    create_agent_from_config,
    create_task_from_config
)



class TriageAgent:
    """Primary reasoning agent for symptom assessment using CrewAI"""
    
    def __init__(self):
        self.llm = create_llm() 
        self.retriever = MedicalRetriever()
        
        
        model_name = settings.llm_model
        provider = settings.llm_provider.lower()
        
        
        if provider == "openai":
            
            crewai_model_name = model_name
        elif provider in ["google", "gemini"]:
            
            os.environ["LITELLM_USE_NATIVE"] = "false"
            crewai_model_name = f"gemini/{model_name}" if not model_name.startswith("gemini/") else model_name
        elif provider in ["anthropic", "claude"]:
           
            crewai_model_name = f"anthropic/{model_name}" if not model_name.startswith("anthropic/") else model_name
        else:
            
            crewai_model_name = model_name
        
        
        agent_config = load_agent_config('triage_agent')
        self.agent = create_agent_from_config(agent_config, crewai_model_name)
        
        # Load task configuration from YAML file (template)
        self.task_config = load_task_config('triage_task')
    
    def assess_symptoms(self, symptoms: str, user_responses: Dict[str, Any] = None) -> TriageResult:
        """
        Assess symptoms and return structured triage result using CrewAI
        
        Args:
            symptoms: Initial symptom description
            user_responses: Additional responses to follow-up questions
        """
        start_time = time.time()
        
        try:
            # Call PubMed tool to get external medical references
            pubmed_context = ""
            try:
                pubmed_tool = get_pubmed_tool()
                pubmed_result = pubmed_tool.invoke({"query": symptoms, "max_results": 3})
                if pubmed_result and "No relevant" not in pubmed_result:
                    pubmed_context = f"\n\nExternal Medical References (PubMed):\n{pubmed_result}"
            except Exception as e:
                # If PubMed fails, continue without it
                print(f"PubMed tool error (non-critical): {e}")
                pubmed_context = ""
            
            # Step 2: Retrieve relevant medical knowledge using RAG
            context = self.retriever.retrieve_with_context(symptoms, context_type="triage")
            
            # Format user responses
            user_responses_str = ""
            if user_responses:
                user_responses_str = "\nAdditional Information:\n"
                for key, value in user_responses.items():
                    user_responses_str += f"- {key}: {value}\n"
            
            # Create CrewAI Task with RAG context and PubMed references embedded
            task_description = f"""Assess the following symptoms and provide a structured triage result.

Symptoms: {symptoms}
{user_responses_str}

Medical Knowledge Base Context (RAG):
{context}{pubmed_context}

Provide your assessment as a JSON object with the following structure:
{{
    "triage_level": "mild" | "moderate" | "severe" | "critical",
    "likely_condition": "most likely medical condition",
    "recommended_action": "immediate recommended action",
    "red_flags": ["list", "of", "red", "flags", "if", "any"],
    "confidence": 0.0-1.0,
    "reasoning": "brief explanation of your assessment"
}}

Important guidelines:
- Be conservative and err on the side of caution
- If any red flags are present, mark triage_level as "critical"
- Use the medical knowledge provided in the context above to inform your assessment
- Consider the severity and urgency of the symptoms
- Provide clear, actionable recommendations"""

            # Create task from YAML config with dynamic description
            task = create_task_from_config(
                self.task_config,
                description=task_description,
                agent=self.agent
            )
            
            # Create Crew and execute
            crew = Crew(
                agents=[self.agent],
                tasks=[task],
                verbose=True,
                process="sequential"
            )
            
            # Execute the crew
            result = crew.kickoff()
            
            # Parse the result
            result_text = str(result)
            
            # Try to extract JSON from response
            json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', result_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                try:
                    result_dict = json.loads(json_str)
                except json.JSONDecodeError:
                    # Fallback: create result from text
                    result_dict = self._parse_text_response(result_text)
            else:
                result_dict = self._parse_text_response(result_text)
            
            # Ensure triage_level is valid enum value
            if "triage_level" in result_dict:
                triage_level_str = result_dict["triage_level"].lower()
                # Map to enum values
                if triage_level_str in ["low", "mild"]:
                    result_dict["triage_level"] = TriageLevel.LOW
                elif triage_level_str == "moderate":
                    result_dict["triage_level"] = TriageLevel.MODERATE
                elif triage_level_str == "high" or triage_level_str == "severe":
                    result_dict["triage_level"] = TriageLevel.HIGH
                elif triage_level_str == "critical":
                    result_dict["triage_level"] = TriageLevel.CRITICAL
                else:
                    result_dict["triage_level"] = TriageLevel.MODERATE
            
            # Create TriageResult
            triage_result = TriageResult(**result_dict)
            
            # Log the activity
            duration_ms = (time.time() - start_time) * 1000
            retrieved_docs = [doc.page_content[:100] + "..." for doc in self.retriever.retrieve(symptoms)]
            # Add PubMed source info to logs
            if pubmed_context:
                retrieved_docs.append("External source: PubMed API (NCBI E-utilities)")
            log_entry = AgentLog(
                agent="TriageAgent",
                query=symptoms,
                retrieved_docs=retrieved_docs,
                output=triage_result.model_dump(),
                timestamp=get_timestamp(),
                duration_ms=duration_ms
            )
            log_to_db(log_entry)
            log_to_json(log_entry)
            
            return triage_result
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            error_msg = str(e)
            
            log_entry = AgentLog(
                agent="TriageAgent",
                query=symptoms,
                output=None,
                timestamp=get_timestamp(),
                duration_ms=duration_ms,
                error=error_msg
            )
            log_to_db(log_entry)
            log_to_json(log_entry)
            
            # Return safe default
            return TriageResult(
                triage_level="critical",
                likely_condition="Unknown - Error in assessment",
                recommended_action="Please consult a healthcare professional immediately",
                red_flags=["System error occurred"],
                confidence=0.0,
                reasoning=f"Error during assessment: {error_msg}"
            )
    
    def _parse_text_response(self, text: str) -> Dict[str, Any]:
        """Parse text response into structured format"""
        # Simple parsing fallback
        result = {
            "triage_level": "moderate",
            "likely_condition": "Unknown",
            "recommended_action": "Consult healthcare provider",
            "red_flags": [],
            "confidence": 0.5,
            "reasoning": text[:200]
        }
        
        # Try to extract triage level
        text_lower = text.lower()
        if "critical" in text_lower or "emergency" in text_lower:
            result["triage_level"] = "critical"
        elif "severe" in text_lower:
            result["triage_level"] = "severe"
        elif "mild" in text_lower:
            result["triage_level"] = "mild"
        
        return result

