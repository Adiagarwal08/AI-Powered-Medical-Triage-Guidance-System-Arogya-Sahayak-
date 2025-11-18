"""
Decision & Action Planner Agent - CrewAI implementation with RAG
"""
import time
import json
import re
from typing import Dict, Any, List
from crewai import Agent, Task, Crew
import os

from src.arogya_sahayak.models import TriageResult, FacilityList, FinalPlan, AgentLog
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


class PlannerAgent:
    """Agent that combines triage results and facility data to generate actionable plan using CrewAI"""
    
    def __init__(self):
        self.llm = create_llm() 
        self.retriever = MedicalRetriever()

        model_name = settings.llm_model
        provider = settings.llm_provider.lower()
        
        if provider == "openai":
            # OpenAI models: just use the model name
            crewai_model_name = model_name
        elif provider in ["google", "gemini"]:
           
            os.environ["LITELLM_USE_NATIVE"] = "false"
            crewai_model_name = f"gemini/{model_name}" if not model_name.startswith("gemini/") else model_name
        elif provider in ["anthropic", "claude"]:
            # Anthropic models: use "anthropic/model-name" format for LiteLLM
            crewai_model_name = f"anthropic/{model_name}" if not model_name.startswith("anthropic/") else model_name
        else:
            # Default to OpenAI format
            crewai_model_name = model_name

        agent_config = load_agent_config('planner_agent')
        self.agent = create_agent_from_config(agent_config, crewai_model_name)
        
        # Load task configuration from YAML file
        self.task_config = load_task_config('planner_task')
    
    def create_plan(
        self, 
        triage_result: TriageResult, 
        facilities: FacilityList
    ) -> FinalPlan:
        """
        Create actionable plan from triage result and facilities using CrewAI
        
        Args:
            triage_result: Result from Triage Agent
            facilities: Nearby facilities from Services Agent
        
        Returns:
            FinalPlan with actionable guidance
        """
        start_time = time.time()
        
        try:
            # Step 1: Call PubMed tool to get treatment guidelines
            pubmed_context = ""
            try:
                condition_query = f"{triage_result.likely_condition} treatment guidelines"
                pubmed_tool = get_pubmed_tool()
                pubmed_result = pubmed_tool.invoke({"query": condition_query, "max_results": 3})
                if pubmed_result and "No relevant" not in pubmed_result:
                    pubmed_context = f"\n\nExternal Treatment Guidelines (PubMed):\n{pubmed_result}"
            except Exception as e:
                # If PubMed fails, continue without it
                print(f"PubMed tool error (non-critical): {e}")
                pubmed_context = ""
            
            # Step 2: Retrieve first-aid and self-care knowledge using RAG
            condition_query_rag = f"{triage_result.likely_condition} self-care first aid"
            context = self.retriever.retrieve_with_context(condition_query_rag, context_type="first_aid")
            
            # Format facilities for task description
            facilities_text = self._format_facilities(facilities)
            
            # Create CrewAI Task with RAG context and PubMed guidelines embedded
            task_description = f"""Create a comprehensive, actionable medical plan based on the following information:

Triage Assessment:
- Condition: {triage_result.likely_condition}
- Triage Level: {triage_result.triage_level}
- Recommended Action: {triage_result.recommended_action}
- Red Flags: {', '.join(triage_result.red_flags) if triage_result.red_flags else 'None'}
- Confidence: {triage_result.confidence}
- Reasoning: {triage_result.reasoning}

Available Facilities:
{facilities_text}

Medical Knowledge Base Context (First-Aid & Self-Care - RAG):
{context}{pubmed_context}

Create a comprehensive action plan and provide it as a JSON object with the following structure:
{{
    "condition": "identified medical condition",
    "guidance": "detailed guidance and recommendations",
    "self_care_steps": ["step 1", "step 2", "step 3"],
    "follow_up": "follow-up recommendations",
    "emergency_note": "emergency instructions if red flags present, null otherwise"
}}

Important guidelines:
- Combine triage assessment with first-aid knowledge from the context provided above
- Include specific, actionable self-care steps
- Reference available facilities when appropriate
- If red flags are present, include clear emergency instructions
- Provide realistic, achievable recommendations
- Prioritize patient safety"""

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
            result_dict = self._parse_response(result_text, triage_result, facilities)
            
            # Create FinalPlan
            final_plan = FinalPlan(**result_dict)
            
            # Log activity (including external sources)
            duration_ms = (time.time() - start_time) * 1000
            retrieved_docs = [doc.page_content[:100] + "..." for doc in self.retriever.retrieve(condition_query_rag)]
            # Add PubMed source info to logs
            if pubmed_context:
                retrieved_docs.append("External source: PubMed API (NCBI E-utilities) - Treatment Guidelines")
            log_entry = AgentLog(
                agent="PlannerAgent",
                query=f"Triage: {triage_result.likely_condition}",
                retrieved_docs=retrieved_docs,
                output=final_plan.model_dump(),
                timestamp=get_timestamp(),
                duration_ms=duration_ms
            )
            log_to_db(log_entry)
            log_to_json(log_entry)
            
            return final_plan
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            error_msg = str(e)
            
            log_entry = AgentLog(
                agent="PlannerAgent",
                query=f"Triage: {triage_result.likely_condition}",
                output=None,
                timestamp=get_timestamp(),
                duration_ms=duration_ms,
                error=error_msg
            )
            log_to_db(log_entry)
            log_to_json(log_entry)
            
            # Return fallback plan
            return FinalPlan(
                condition=triage_result.likely_condition,
                guidance=triage_result.recommended_action,
                nearest_facilities=[f.model_dump() for f in facilities.nearest_24x7_pharmacies[:3]],
                emergency_note="Please consult a healthcare professional" if triage_result.red_flags else None,
                follow_up="Monitor symptoms and seek medical attention if condition worsens"
            )
    
    def _format_facilities(self, facilities: FacilityList) -> str:
        """Format facilities for prompt"""
        text_parts = []
        
        if facilities.nearest_24x7_pharmacies:
            text_parts.append("24x7 Pharmacies:")
            for pharma in facilities.nearest_24x7_pharmacies:
                text_parts.append(f"  - {pharma.name} ({pharma.distance:.1f} km, {pharma.status})")
        
        if facilities.nearest_clinics:
            text_parts.append("Clinics:")
            for clinic in facilities.nearest_clinics:
                text_parts.append(f"  - {clinic.name} ({clinic.distance:.1f} km, {clinic.status})")
        
        if facilities.nearest_hospitals:
            text_parts.append("Hospitals:")
            for hospital in facilities.nearest_hospitals:
                text_parts.append(f"  - {hospital.name} ({hospital.distance:.1f} km, {hospital.status})")
        
        return "\n".join(text_parts) if text_parts else "No nearby facilities found"
    
    def _parse_response(
        self, 
        response_text: str, 
        triage_result: TriageResult, 
        facilities: FacilityList
    ) -> Dict[str, Any]:
        """Parse LLM response into structured format"""
        import json
        import re
        
        # Try to extract JSON
        json_match = re.search(r'\{[^{}]*\}', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
            try:
                result = json.loads(json_str)
            except json.JSONDecodeError:
                result = {}
        else:
            result = {}
        
        # Ensure required fields
        result.setdefault("condition", triage_result.likely_condition)
        result.setdefault("guidance", triage_result.recommended_action)
        result.setdefault("self_care_steps", [])
        result.setdefault("follow_up", "Monitor symptoms and seek medical attention if condition worsens")
        
        # Add emergency note if red flags present
        if triage_result.red_flags:
            result["emergency_note"] = (
                f"Red flags detected: {', '.join(triage_result.red_flags)}. "
                "If symptoms worsen or you experience any of these, contact emergency services (108) immediately."
            )
        
        # Add facilities (deduplicate by name and distance)
        all_facilities = (
            facilities.nearest_24x7_pharmacies[:3] + 
            facilities.nearest_clinics[:2] + 
            facilities.nearest_hospitals[:2]
        )
        
        # Deduplicate facilities based on name and distance
        seen = set()
        unique_facilities = []
        for facility in all_facilities:
            # Create a unique key from name and distance (rounded to 1 decimal)
            key = (facility.name.lower().strip(), round(facility.distance, 1))
            if key not in seen:
                seen.add(key)
                unique_facilities.append(facility)
        
        result["nearest_facilities"] = [f.model_dump() for f in unique_facilities[:5]]
        
        return result

