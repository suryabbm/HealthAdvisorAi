from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from orchestrator import WorkflowOrchestrator
from models import FeedbackResponse
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# Initialize orchestrator
orchestrator = WorkflowOrchestrator()


# Request models
class WorkflowRequest(BaseModel):
    user_id: str
    session_id: str
    query_context: str
    analysis_criteria: List[str]
    tables: Optional[List[str]] = None
    include_feedback: bool = True


class FeedbackSubmission(BaseModel):
    feedback_request_id: str
    feedback: str
    approved: bool
    modifications: Optional[str] = None


class MemoryQueryRequest(BaseModel):
    user_id: str
    session_id: Optional[str] = None
    memory_types: Optional[List[str]] = None
    limit: int = 10


# API Endpoints
@router.post("/workflow/execute")
async def execute_workflow(request: WorkflowRequest):
    """Execute the complete agentic AI workflow"""
    try:
        logger.info(f"Executing workflow for user {request.user_id}")
        
        result = await orchestrator.execute_workflow(
            user_id=request.user_id,
            session_id=request.session_id,
            query_context=request.query_context,
            analysis_criteria=request.analysis_criteria,
            tables=request.tables,
            include_feedback=request.include_feedback
        )
        
        return {
            "status": "success",
            "user_id": request.user_id,
            "session_id": request.session_id,
            "results": {
                "analysis": result.get("analysis_results"),
                "context": result.get("initial_context"),
                "markdown": result.get("markdown_script"),
                "feedback_request": result.get("feedback"),
                "final_context": result.get("final_context")
            }
        }
        
    except Exception as e:
        logger.error(f"Error executing workflow: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/feedback/submit")
async def submit_feedback(submission: FeedbackSubmission):
    """Submit human feedback for a pending request"""
    try:
        logger.info(f"Processing feedback for request {submission.feedback_request_id}")
        
        result = await orchestrator.process_feedback(
            feedback_request_id=submission.feedback_request_id,
            feedback_response={
                "feedback": submission.feedback,
                "approved": submission.approved,
                "modifications": submission.modifications
            }
        )
        
        return {
            "status": "success",
            "feedback_processed": True,
            "result": result
        }
        
    except Exception as e:
        logger.error(f"Error processing feedback: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/memory/query")
async def query_memory(request: MemoryQueryRequest):
    """Query memory records for a user"""
    try:
        logger.info(f"Querying memory for user {request.user_id}")
        
        result = await orchestrator.memory_agent.execute({
            "action": "retrieve",
            "user_id": request.user_id,
            "session_id": request.session_id,
            "memory_types": request.memory_types,
            "limit": request.limit
        })
        
        return {
            "status": "success",
            "user_id": request.user_id,
            "memories": result.get("memories", {}),
            "total_records": result.get("total_records", 0)
        }
        
    except Exception as e:
        logger.error(f"Error querying memory: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/memory/history/{user_id}")
async def get_user_history(user_id: str, limit: int = 5):
    """Get user's workflow history"""
    try:
        logger.info(f"Getting history for user {user_id}")
        
        history = await orchestrator.memory_agent.get_user_history(user_id, limit)
        
        return {
            "status": "success",
            "user_id": user_id,
            "history": history,
            "count": len(history)
        }
        
    except Exception as e:
        logger.error(f"Error getting user history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analysis/custom")
async def custom_analysis(
    user_id: str,
    data: Dict[str, Any],
    criteria: List[str],
    context: str
):
    """Run custom analysis on provided data"""
    try:
        logger.info(f"Running custom analysis for user {user_id}")
        
        result = await orchestrator.analysis_agent.execute({
            "data": data,
            "analysis_criteria": criteria,
            "context": context
        })
        
        return {
            "status": "success",
            "analysis": result
        }
        
    except Exception as e:
        logger.error(f"Error in custom analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/markdown/generate")
async def generate_markdown(
    analysis_results: Dict[str, Any],
    context: str,
    template_type: str = "comprehensive_report",
    user_id: Optional[str] = None
):
    """Generate markdown document from analysis results"""
    try:
        logger.info(f"Generating markdown document")
        
        result = await orchestrator.markdown_generator.execute({
            "analysis_results": analysis_results,
            "context": context,
            "template_type": template_type,
            "user_info": {"user_id": user_id} if user_id else {}
        })
        
        return {
            "status": "success",
            "markdown": result.get("markdown_script"),
            "metadata": result.get("metadata")
        }
        
    except Exception as e:
        logger.error(f"Error generating markdown: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Agentic AI Workflow API",
        "version": "0.1.0"
    }