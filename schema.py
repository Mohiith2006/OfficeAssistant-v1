from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class OfficeObservation(BaseModel):
    emails: List[Dict[str, str]] = Field(..., description="List of emails with 'id', 'sender', 'subject'")
    calendar_events: List[Dict[str, str]] = Field(..., description="Current meetings with 'start', 'end', 'title'")
    messy_contacts: List[Dict[str, str]] = Field(..., description="Contacts needing cleaning with 'id', 'raw_data'")
    current_step: int = Field(..., description="Current step count in the environment")
    tasks_status: Dict[str, float] = Field(..., description="Completion status of each task between 0.0 and 1.0 (e.g., {'triage': 0.5, 'calendar': 0.0, 'data': 0.0})")

class OfficeAction(BaseModel):
    tool: str = Field(..., description="One of: categorize_email, book_calendar, clean_data, submit")
    params: Dict[str, Any] = Field(..., description="Arguments for the tool. \n- categorize_email: {'email_id': int, 'category': str('Work' | 'Personal' | 'Spam')}\n- book_calendar: {'title': str, 'start': str('HH:MM'), 'end': str('HH:MM')}\n- clean_data: {'contact_id': int, 'clean_name': str, 'clean_email': str}")
