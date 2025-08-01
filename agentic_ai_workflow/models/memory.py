from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum


class MemoryType(str, Enum):
    ANALYSIS = "analysis"
    CONTEXT = "context"
    MARKDOWN = "markdown"
    FEEDBACK = "feedback"
    SUMMARY = "summary"


class MemoryRecord(BaseModel):
    id: Optional[str] = None
    user_id: str
    session_id: str
    memory_type: MemoryType
    content: Dict[str, Any]
    metadata: Optional[Dict[str, Any]] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        use_enum_values = True


class UserContext(BaseModel):
    user_id: str
    session_id: str
    analysis_results: Optional[Dict[str, Any]] = None
    context_summary: Optional[str] = None
    markdown_script: Optional[str] = None
    human_feedback: Optional[str] = None
    final_context: Optional[str] = None
    
    
class FeedbackRequest(BaseModel):
    user_id: str
    session_id: str
    context: str
    suggested_action: Optional[str] = None
    
    
class FeedbackResponse(BaseModel):
    user_id: str
    session_id: str
    feedback: str
    approved: bool
    modifications: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)