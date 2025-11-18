"""
Main orchestration pipeline for Arogya Sahayak
"""
import time
from typing import Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

from src.arogya_sahayak.agents.triage_agent import TriageAgent
from src.arogya_sahayak.agents.services_agent import LocalServicesAgent
from src.arogya_sahayak.agents.planner_agent import PlannerAgent
from src.arogya_sahayak.agents.escalation_agent import EmergencyEscalationAgent
from src.arogya_sahayak.agents.logger_agent import LoggerAgent
from src.arogya_sahayak.communication.a2a import A2ACommunicator
from src.arogya_sahayak.models import TriageResult, FacilityList, FinalPlan, EmergencyAlert
from src.arogya_sahayak.utils import format_markdown_report, get_timestamp


class ArogyaSahayakOrchestrator:
    """Main orchestrator for the medical triage system"""
    
    def __init__(self):
        self.triage_agent = TriageAgent()
        self.services_agent = LocalServicesAgent()
        self.planner_agent = PlannerAgent()
        self.escalation_agent = EmergencyEscalationAgent()
        self.logger_agent = LoggerAgent()
        self.communicator = A2ACommunicator()
        
        # Register logger callbacks
        self._setup_logging()
    
    def _setup_logging(self):
        """Setup logging callbacks"""
        def log_agent_start(agent_name: str, context: Dict[str, Any] = None):
            print(f"[LOG] Agent {agent_name} started")
        
        def log_step_complete(step_name: str, output: Any, agent_name: str = None):
            print(f"[LOG] Step {step_name} completed by {agent_name}")
        
        def log_error(error_msg: str, agent_name: str = None, context: Dict[str, Any] = None):
            print(f"[ERROR] {agent_name}: {error_msg}")
        
        self.logger_agent.register_callback("on_agent_start", log_agent_start)
        self.logger_agent.register_callback("on_step_complete", log_step_complete)
        self.logger_agent.register_callback("on_error", log_error)
    
    def process_query(
        self, 
        symptoms: str, 
        location: Optional[Dict[str, float]] = None,
        user_responses: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Main processing pipeline
        
        Args:
            symptoms: User's symptom description
            location: Optional location dict with 'lat' and 'lng'
            user_responses: Optional additional responses to questions
        
        Returns:
            Dict with final guidance and all intermediate results
        """
        start_time = time.time()
        self.communicator.clear_state()
        
        try:
            # Step 1: Parallel execution - Triage Agent and Services Agent
            self.logger_agent.on_agent_start("TriageAgent", {"query": symptoms})
            self.logger_agent.on_agent_start("LocalServicesAgent", {"query": "Find facilities"})
            
            # Run triage and services in parallel
            with ThreadPoolExecutor(max_workers=2) as executor:
                triage_future = executor.submit(
                    self.triage_agent.assess_symptoms, 
                    symptoms, 
                    user_responses
                )
                
                # Use mock location if not provided
                if not location:
                    location = {"lat": 28.6139, "lng": 77.2090}  # Default: Delhi
                
                services_future = executor.submit(
                    self.services_agent.find_nearby_facilities,
                    location
                )
                
                # Wait for both to complete
                triage_result = triage_future.result()
                facilities = services_future.result()
            
            self.logger_agent.on_step_complete("triage_assessment", triage_result.model_dump(), "TriageAgent")
            self.logger_agent.on_step_complete("facility_search", facilities.model_dump(), "LocalServicesAgent")
            
            # Step 2: Send data via A2A
            self.communicator.send_triage_result(triage_result)
            self.communicator.send_facility_list(facilities)
            
            # Step 3: Emergency Escalation Check
            self.logger_agent.on_agent_start("EmergencyEscalationAgent", {"triage_level": triage_result.triage_level})
            emergency_alert = self.escalation_agent.check_emergency(triage_result)
            self.logger_agent.on_step_complete("emergency_check", emergency_alert.model_dump(), "EmergencyEscalationAgent")
            
            # Step 4: If emergency, return immediately
            if emergency_alert.is_emergency:
                self.communicator.send_emergency_alert(emergency_alert)
                
                result = {
                    "is_emergency": True,
                    "emergency_alert": emergency_alert.model_dump(),
                    "triage_result": triage_result.model_dump(),
                    "markdown_report": f"# 🚨 EMERGENCY ALERT\n\n{emergency_alert.immediate_action}\n\n**Red Flags Detected:** {', '.join(emergency_alert.red_flags_detected)}\n\n**Emergency Number:** {emergency_alert.emergency_number}"
                }
                
                duration_ms = (time.time() - start_time) * 1000
                self.logger_agent.on_final_output(result, {"total_duration_ms": duration_ms})
                
                return result
            
            # Step 5: Planner Agent creates actionable plan
            self.logger_agent.on_agent_start("PlannerAgent", {"condition": triage_result.likely_condition})
            final_plan = self.planner_agent.create_plan(triage_result, facilities)
            self.logger_agent.on_step_complete("plan_creation", final_plan.model_dump(), "PlannerAgent")
            
            # Step 6: Format final output
            markdown_report = format_markdown_report(final_plan.model_dump())
            
            result = {
                "is_emergency": False,
                "triage_result": triage_result.model_dump(),
                "facilities": facilities.model_dump(),
                "final_plan": final_plan.model_dump(),
                "emergency_alert": emergency_alert.model_dump(),
                "markdown_report": markdown_report
            }
            
            duration_ms = (time.time() - start_time) * 1000
            self.logger_agent.on_final_output(result, {"total_duration_ms": duration_ms})
            
            return result
            
        except Exception as e:
            error_msg = str(e)
            self.logger_agent.on_error(error_msg, "Orchestrator", {"symptoms": symptoms})
            
            return {
                "error": error_msg,
                "is_emergency": True,
                "emergency_alert": {
                    "is_emergency": True,
                    "immediate_action": "System error occurred. Please contact emergency services (108) if you have urgent symptoms.",
                    "emergency_number": "108"
                }
            }

