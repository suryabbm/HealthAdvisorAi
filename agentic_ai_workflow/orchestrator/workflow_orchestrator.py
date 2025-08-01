from typing import Dict, Any, Optional
from agents.data_fetcher import DataFetcherAgent
from agents.analysis import AnalysisAgent
from agents.context_builder import ContextBuilderAgent
from agents.memory import MemoryAgent
from agents.markdown_generator import MarkdownGeneratorAgent
from agents.feedback import FeedbackAgent
from models import MemoryType
import logging
import asyncio

logger = logging.getLogger(__name__)


class WorkflowOrchestrator:
    def __init__(self):
        self.data_fetcher = DataFetcherAgent()
        self.analysis_agent = AnalysisAgent()
        self.context_builder = ContextBuilderAgent()
        self.memory_agent = MemoryAgent()
        self.markdown_generator = MarkdownGeneratorAgent()
        self.feedback_agent = FeedbackAgent()
        
    async def execute_workflow(
        self,
        user_id: str,
        session_id: str,
        query_context: str,
        analysis_criteria: list,
        tables: list = None,
        include_feedback: bool = True
    ) -> Dict[str, Any]:
        """
        Execute the complete agentic workflow
        
        Args:
            user_id: User identifier
            session_id: Session identifier
            query_context: Context for the query
            analysis_criteria: List of criteria for analysis
            tables: Supabase tables to query
            include_feedback: Whether to include human feedback step
        
        Returns:
            Dict containing workflow results
        """
        try:
            logger.info(f"Starting workflow for user {user_id}, session {session_id}")
            
            # Step 1: Fetch data from Supabase
            fetch_result = await self._fetch_data(
                user_id, tables or ["user_data"], query_context
            )
            
            # Step 2: Analyze data based on criteria
            analysis_result = await self._analyze_data(
                fetch_result["structured_data"], 
                analysis_criteria,
                query_context
            )
            
            # Store analysis in memory
            await self._store_memory(
                user_id, session_id, MemoryType.ANALYSIS, analysis_result
            )
            
            # Step 3: Build initial context
            context_result = await self._build_context(
                analysis_result, fetch_result, "initial"
            )
            
            # Store context in memory
            await self._store_memory(
                user_id, session_id, MemoryType.CONTEXT, context_result
            )
            
            # Step 4: Generate markdown script
            markdown_result = await self._generate_markdown(
                analysis_result, context_result["context"], user_id
            )
            
            # Store markdown in memory
            await self._store_memory(
                user_id, session_id, MemoryType.MARKDOWN, markdown_result
            )
            
            # Step 5: Human feedback (if enabled)
            feedback_result = None
            final_context = context_result["context"]
            
            if include_feedback:
                feedback_result = await self._request_feedback(
                    user_id, session_id, context_result["context"], analysis_result
                )
                
                # Wait for feedback processing (in real implementation, this would be async)
                logger.info("Waiting for human feedback...")
                
                # For MVP, we'll simulate feedback being provided
                # In production, this would be handled through API endpoints
                if feedback_result["status"] == "pending":
                    # Store feedback request in memory
                    await self._store_memory(
                        user_id, session_id, MemoryType.FEEDBACK, feedback_result
                    )
            
            # Step 6: Build final context with feedback
            if feedback_result and feedback_result.get("processed_feedback"):
                # Retrieve memory records for context building
                memory_records = await self._retrieve_memory(
                    user_id, session_id, [MemoryType.ANALYSIS, MemoryType.CONTEXT, MemoryType.FEEDBACK]
                )
                
                final_context_result = await self._build_feedback_context(
                    analysis_result,
                    fetch_result,
                    markdown_result["markdown_script"],
                    feedback_result,
                    memory_records
                )
                
                final_context = final_context_result["context"]
                
                # Store final context in memory
                await self._store_memory(
                    user_id, session_id, MemoryType.SUMMARY, final_context_result
                )
            
            # Step 7: Store complete workflow state
            workflow_state = {
                "user_id": user_id,
                "session_id": session_id,
                "data_fetched": fetch_result,
                "analysis_results": analysis_result,
                "initial_context": context_result["context"],
                "markdown_script": markdown_result["markdown_script"],
                "feedback": feedback_result,
                "final_context": final_context,
                "workflow_complete": True
            }
            
            await self.memory_agent.store_workflow_state(
                user_id, session_id, workflow_state
            )
            
            logger.info(f"Workflow completed for user {user_id}, session {session_id}")
            
            return workflow_state
            
        except Exception as e:
            logger.error(f"Error in workflow execution: {str(e)}")
            raise
    
    async def _fetch_data(self, user_id: str, tables: list, query_context: str) -> Dict[str, Any]:
        """Fetch data using data fetcher agent"""
        return await self.data_fetcher.execute({
            "user_id": user_id,
            "tables": tables,
            "query_context": query_context
        })
    
    async def _analyze_data(self, data: Any, criteria: list, context: str) -> Dict[str, Any]:
        """Analyze data using analysis agent"""
        return await self.analysis_agent.execute({
            "data": data,
            "analysis_criteria": criteria,
            "context": context
        })
    
    async def _build_context(self, analysis: Dict[str, Any], data: Dict[str, Any], 
                           context_type: str) -> Dict[str, Any]:
        """Build context using context builder agent"""
        return await self.context_builder.execute({
            "analysis_results": analysis,
            "user_data": data,
            "context_type": context_type
        })
    
    async def _generate_markdown(self, analysis: Dict[str, Any], context: str, 
                               user_id: str) -> Dict[str, Any]:
        """Generate markdown using markdown generator agent"""
        return await self.markdown_generator.execute({
            "analysis_results": analysis,
            "context": context,
            "template_type": "comprehensive_report",
            "user_info": {"user_id": user_id}
        })
    
    async def _request_feedback(self, user_id: str, session_id: str, 
                              context: str, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Request feedback using feedback agent"""
        return await self.feedback_agent.execute({
            "action": "request",
            "user_id": user_id,
            "session_id": session_id,
            "context": context,
            "analysis_results": analysis
        })
    
    async def _build_feedback_context(
        self,
        analysis: Dict[str, Any],
        data: Dict[str, Any],
        markdown: str,
        feedback: Dict[str, Any],
        memory_records: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Build context incorporating feedback"""
        return await self.context_builder.execute({
            "analysis_results": analysis,
            "user_data": data,
            "markdown_script": markdown,
            "feedback": feedback.get("processed_feedback"),
            "memory_records": memory_records.get("raw_records", []),
            "context_type": "feedback_informed"
        })
    
    async def _store_memory(self, user_id: str, session_id: str, 
                          memory_type: MemoryType, content: Any) -> Dict[str, Any]:
        """Store data in memory"""
        return await self.memory_agent.execute({
            "action": "store",
            "user_id": user_id,
            "session_id": session_id,
            "memory_type": memory_type,
            "content": content
        })
    
    async def _retrieve_memory(self, user_id: str, session_id: str, 
                             memory_types: list) -> Dict[str, Any]:
        """Retrieve memory records"""
        return await self.memory_agent.execute({
            "action": "retrieve",
            "user_id": user_id,
            "session_id": session_id,
            "memory_types": memory_types
        })
    
    async def process_feedback(
        self,
        feedback_request_id: str,
        feedback_response: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process human feedback response"""
        return await self.feedback_agent.execute({
            "action": "process",
            "feedback_request_id": feedback_request_id,
            "feedback_response": feedback_response
        })