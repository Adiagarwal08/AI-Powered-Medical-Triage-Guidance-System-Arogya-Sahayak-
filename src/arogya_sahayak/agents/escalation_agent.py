"""
Emergency Escalation Agent - Google A2A Protocol implementation
"""
import time
from typing import Dict, Any, List
import json

from src.arogya_sahayak.models import TriageResult, EmergencyAlert, AgentLog
from src.arogya_sahayak.utils import get_timestamp, log_to_db, log_to_json


class EmergencyEscalationAgent:
    """Agent that detects red-flag conditions and triggers emergency alerts"""
    
    def __init__(self):
        # Red-flag conditions database
        self.red_flags_db = self._load_red_flags()
    
    def _load_red_flags(self) -> Dict[str, List[str]]:
        """Load red-flag conditions from static database"""
        return {
            "critical": [
                "chest pain",
                "shortness of breath",
                "difficulty breathing",
                "severe chest pain",
                "unconscious",
                "severe bleeding",
                "severe allergic reaction",
                "stroke symptoms",
                "heart attack symptoms",
                "severe head injury",
                "severe abdominal pain",
                "severe burns",
                "poisoning",
                "seizure",
                "severe trauma"
            ],
            "severe": [
                "high fever over 103",
                "fever over 102",
                "severe dehydration",
                "severe pain",
                "persistent vomiting",
                "severe headache",
                "vision loss",
                "hearing loss"
            ]
        }
    
    def check_emergency(self, triage_result: TriageResult) -> EmergencyAlert:
        """
        Check if emergency escalation is needed
        
        Args:
            triage_result: Result from Triage Agent
        
        Returns:
            EmergencyAlert with escalation information
        """
        start_time = time.time()
        
        try:
            # Check triage level
            is_emergency = triage_result.triage_level in ["critical", "severe"]
            
            # Check red flags
            detected_red_flags = []
            symptoms_lower = " ".join([
                triage_result.likely_condition.lower(),
                triage_result.recommended_action.lower()
            ])
            
            for flag in self.red_flags_db.get("critical", []):
                if flag.lower() in symptoms_lower:
                    detected_red_flags.append(flag)
                    is_emergency = True
            
            # Check explicit red flags from triage
            if triage_result.red_flags:
                detected_red_flags.extend(triage_result.red_flags)
                is_emergency = True
            
            # Create alert
            if is_emergency:
                immediate_action = (
                    f"URGENT: {triage_result.likely_condition} detected with red flags: "
                    f"{', '.join(detected_red_flags) if detected_red_flags else 'critical symptoms'}. "
                    "Please contact Emergency Services (Dial 108) immediately. "
                    "Do not delay seeking medical attention."
                )
            else:
                immediate_action = "No immediate emergency detected. Follow the recommended action plan."
            
            alert = EmergencyAlert(
                is_emergency=is_emergency,
                red_flags_detected=detected_red_flags if detected_red_flags else triage_result.red_flags,
                immediate_action=immediate_action,
                emergency_number="108"
            )
            
            # Log activity
            duration_ms = (time.time() - start_time) * 1000
            log_entry = AgentLog(
                agent="EmergencyEscalationAgent",
                query=f"Triage Level: {triage_result.triage_level}",
                output=alert.model_dump(),
                timestamp=get_timestamp(),
                duration_ms=duration_ms
            )
            log_to_db(log_entry)
            log_to_json(log_entry)
            
            return alert
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            error_msg = str(e)
            
            log_entry = AgentLog(
                agent="EmergencyEscalationAgent",
                query=f"Triage Level: {triage_result.triage_level}",
                output=None,
                timestamp=get_timestamp(),
                duration_ms=duration_ms,
                error=error_msg
            )
            log_to_db(log_entry)
            log_to_json(log_entry)
            
            # Return safe default (assume emergency on error)
            return EmergencyAlert(
                is_emergency=True,
                red_flags_detected=["System error - unable to assess"],
                immediate_action="Please contact Emergency Services (Dial 108) immediately for assessment.",
                emergency_number="108"
            )
    
    def should_override_plan(self, alert: EmergencyAlert) -> bool:
        """Determine if emergency alert should override the normal plan"""
        return alert.is_emergency

