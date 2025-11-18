"""
Formatting utility functions
"""
from typing import Any, Dict


def format_markdown_report(final_plan: Dict[str, Any]) -> str:
    """Format final plan as markdown report"""
    markdown = f"""### 🩺 Arogya Sahayak Guidance

**Condition:** {final_plan.get('condition', 'Unknown')}

**Recommended Action:**
{final_plan.get('guidance', 'No specific guidance available')}

"""
    
    if final_plan.get('self_care_steps'):
        markdown += "**Self-Care Steps:**\n"
        for step in final_plan['self_care_steps']:
            markdown += f"- {step}\n"
        markdown += "\n"
    
    if final_plan.get('nearest_facilities'):
        markdown += "**Nearby Facilities:**\n\n"
        for facility in final_plan['nearest_facilities']:
            name = facility.get('name', 'Unknown')
            distance = facility.get('distance', 0)
            status = facility.get('status', 'Unknown')
            address = facility.get('address', '')
            phone = facility.get('phone', '')
            map_link = facility.get('map_link', '')
            
            markdown += f"### {name}\n"
            markdown += f"- **Distance:** {distance:.1f} km\n"
            markdown += f"- **Status:** {status}\n"
            
            if address:
                markdown += f"- **📍 Address:** {address}\n"
            
            if phone:
                markdown += f"- **📞 Phone:** {phone}\n"
            
            if map_link:
                markdown += f"- **🗺️ Directions:** [Open on OpenStreetMap]({map_link})\n"
            
            markdown += "\n"
    
    if final_plan.get('emergency_note'):
        markdown += f"**⚠️ Emergency Note:** {final_plan['emergency_note']}\n\n"
    
    if final_plan.get('follow_up'):
        markdown += f"**Follow-up:** {final_plan['follow_up']}\n"
    
    return markdown

