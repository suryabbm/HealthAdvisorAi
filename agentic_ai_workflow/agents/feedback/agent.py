from typing import Dict, Any, Optional
from core import BaseAgent
from models import FeedbackRequest, FeedbackResponse
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class FeedbackAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="Feedback Agent")
        self.pending_feedback = {}
        
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle human-in-the-loop feedback process
        
        Args:
            input_data: Dict containing:
                - action: "request" or "process"
                - user_id: User identifier
                - session_id: Session identifier
                - context: Context for feedback (for request)
                - analysis_results: Analysis results (for request)
                - feedback_response: Human feedback (for process)
        
        Returns:
            Dict containing feedback status or processed feedback
        """
        try:
            action = input_data.get("action", "request")
            
            if action == "request":
                return await self._request_feedback(input_data)
            elif action == "process":
                return await self._process_feedback(input_data)
            else:
                raise ValueError(f"Unknown action: {action}")
                
        except Exception as e:
            logger.error(f"Error in FeedbackAgent: {str(e)}")
            raise
    
    async def _request_feedback(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create and store a feedback request"""
        user_id = input_data.get("user_id")
        session_id = input_data.get("session_id")
        context = input_data.get("context", "")
        analysis_results = input_data.get("analysis_results", {})
        
        # Create structured feedback request
        feedback_context = self._create_feedback_context(context, analysis_results)
        
        feedback_request = FeedbackRequest(
            user_id=user_id,
            session_id=session_id,
            context=feedback_context,
            suggested_action=self._extract_suggested_action(analysis_results)
        )
        
        # Store pending feedback request
        request_id = f"{user_id}_{session_id}_{datetime.utcnow().timestamp()}"
        self.pending_feedback[request_id] = feedback_request
        
        return {
            "feedback_request_id": request_id,
            "status": "pending",
            "feedback_request": feedback_request.model_dump(),
            "instructions": "Please review the context and provide feedback on the analysis and recommendations."
        }
    
    async def _process_feedback(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process human feedback response"""
        feedback_request_id = input_data.get("feedback_request_id")
        user_feedback = input_data.get("feedback_response", {})
        
        if feedback_request_id not in self.pending_feedback:
            raise ValueError(f"No pending feedback request found for ID: {feedback_request_id}")
        
        original_request = self.pending_feedback[feedback_request_id]
        
        # Create feedback response
        feedback_response = FeedbackResponse(
            user_id=original_request.user_id,
            session_id=original_request.session_id,
            feedback=user_feedback.get("feedback", ""),
            approved=user_feedback.get("approved", False),
            modifications=user_feedback.get("modifications", None)
        )
        
        # Remove from pending
        del self.pending_feedback[feedback_request_id]
        
        # Process the feedback and generate insights
        processed_feedback = await self._analyze_feedback(
            original_request, feedback_response
        )
        
        return {
            "status": "processed",
            "feedback_response": feedback_response.model_dump(),
            "processed_feedback": processed_feedback,
            "next_steps": self._determine_next_steps(feedback_response)
        }
    
    def _create_feedback_context(self, context: str, analysis_results: Dict[str, Any]) -> str:
        """Create a structured context for feedback request"""
        key_findings = analysis_results.get("key_findings", [])
        recommendations = analysis_results.get("recommendations", [])
        confidence_scores = analysis_results.get("confidence_scores", {})
        
        feedback_context = f"""
## Context Summary
{context}

## Key Findings
{chr(10).join(f"- {finding}" for finding in key_findings)}

## Recommendations
{chr(10).join(f"{i+1}. {rec}" for i, rec in enumerate(recommendations))}

## Confidence Levels
{chr(10).join(f"- {criterion}: {score}" for criterion, score in confidence_scores.items())}

Please review this analysis and provide your feedback:
1. Do you agree with the findings?
2. Are the recommendations appropriate?
3. What modifications or additional considerations should be made?
4. Any specific concerns or areas that need more attention?
"""
        return feedback_context
    
    def _extract_suggested_action(self, analysis_results: Dict[str, Any]) -> Optional[str]:
        """Extract primary suggested action from analysis"""
        recommendations = analysis_results.get("recommendations", [])
        if recommendations:
            return recommendations[0]  # Return the first/primary recommendation
        return None
    
    async def _analyze_feedback(self, 
                               request: FeedbackRequest, 
                               response: FeedbackResponse) -> Dict[str, Any]:
        """Analyze the feedback to extract insights"""
        messages = [
            {"role": "system", "content": "You are analyzing human feedback on an AI-generated analysis. Extract key insights and action items."},
            {"role": "user", "content": f"""
            Original Context:
            {request.context}
            
            Human Feedback:
            Approved: {response.approved}
            Feedback: {response.feedback}
            Modifications: {response.modifications}
            
            Please analyze this feedback and provide:
            1. Key points from the feedback
            2. Specific modifications needed
            3. Areas of agreement/disagreement
            4. Action items based on the feedback
            5. Learning points for future analyses
            """}
        ]
        
        analysis = await self.call_llm(messages, temperature=0.3)
        
        return {
            "feedback_analysis": analysis,
            "approval_status": response.approved,
            "modification_required": response.modifications is not None,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def _determine_next_steps(self, feedback_response: FeedbackResponse) -> list:
        """Determine next steps based on feedback"""
        next_steps = []
        
        if feedback_response.approved:
            next_steps.append("Proceed with implementation of recommendations")
            next_steps.append("Store final context with feedback incorporated")
        else:
            next_steps.append("Re-analyze with feedback considerations")
            next_steps.append("Generate updated recommendations")
        
        if feedback_response.modifications:
            next_steps.append("Apply specified modifications to the analysis")
            next_steps.append("Update context with modification details")
        
        return next_steps