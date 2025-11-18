"""
Basic tests for the system
"""
import pytest
from src.arogya_sahayak.models import TriageResult, FacilityList, FinalPlan
from src.arogya_sahayak.config.settings import settings


def test_triage_result_model():
    """Test TriageResult Pydantic model"""
    result = TriageResult(
        triage_level="moderate",
        likely_condition="viral fever",
        recommended_action="rest and hydration",
        red_flags=[],
        confidence=0.7,
        reasoning="Symptoms suggest viral infection"
    )
    
    assert result.triage_level == "moderate"
    assert result.likely_condition == "viral fever"
    assert len(result.red_flags) == 0


def test_facility_list_model():
    """Test FacilityList Pydantic model"""
    from src.arogya_sahayak.models import FacilityInfo
    
    facilities = FacilityList(
        nearest_24x7_pharmacies=[
            FacilityInfo(
                name="Test Pharmacy",
                distance=1.2,
                status="open"
            )
        ]
    )
    
    assert len(facilities.nearest_24x7_pharmacies) == 1
    assert facilities.nearest_24x7_pharmacies[0].name == "Test Pharmacy"


def test_final_plan_model():
    """Test FinalPlan Pydantic model"""
    plan = FinalPlan(
        condition="viral fever",
        guidance="Rest and stay hydrated",
        self_care_steps=["Take paracetamol", "Drink water"],
        follow_up="Monitor for 48 hours"
    )
    
    assert plan.condition == "viral fever"
    assert len(plan.self_care_steps) == 2


def test_config():
    """Test configuration loading"""
    assert hasattr(settings, 'openai_api_key')
    assert hasattr(settings, 'vector_db_type')
    assert settings.vector_db_type in ['chroma', 'faiss']

