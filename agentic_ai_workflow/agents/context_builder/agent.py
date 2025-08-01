from typing import Dict, Any, Optional
from core import BaseAgent
from config import settings
import logging

logger = logging.getLogger(__name__)


class ContextBuilderAgent(BaseAgent):
    def __init__(self):
        # Use GPT-4 for better context building
        super().__init__(name="Context Builder Agent", model=settings.gpt4_model)
        
    def get_system_prompt(self) -> str:
        with open("agents/context_builder/prompts/system_prompt.txt", "r") as f:
            return f.read()
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build comprehensive context from various inputs
        
        Args:
            input_data: Dict containing:
                - analysis_results: Results from analysis agent
                - user_data: Original user data
                - markdown_script: Optional markdown content
                - feedback: Optional human feedback
                - memory_records: Optional previous memory records
                - context_type: "initial" or "feedback_informed"
        
        Returns:
            Dict containing the built context
        """
        try:
            analysis_results = input_data.get("analysis_results", {})
            user_data = input_data.get("user_data", {})
            markdown_script = input_data.get("markdown_script", None)
            feedback = input_data.get("feedback", None)
            memory_records = input_data.get("memory_records", [])
            context_type = input_data.get("context_type", "initial")
            
            if context_type == "initial":
                context = await self._build_initial_context(
                    analysis_results, user_data
                )
            else:
                context = await self._build_feedback_informed_context(
                    analysis_results, user_data, markdown_script, 
                    feedback, memory_records
                )
            
            return {
                "context": context,
                "context_type": context_type,
                "metadata": {
                    "has_feedback": feedback is not None,
                    "has_markdown": markdown_script is not None,
                    "memory_records_count": len(memory_records)
                }
            }
            
        except Exception as e:
            logger.error(f"Error in ContextBuilderAgent: {str(e)}")
            raise
    
    async def _build_initial_context(self, analysis_results: Dict[str, Any], 
                                   user_data: Dict[str, Any]) -> str:
        """Build initial context from analysis results"""
        prompt = f"""
        Create a comprehensive context summary based on the following analysis results and user data:
        
        ANALYSIS RESULTS:
        Key Findings: {analysis_results.get('key_findings', [])}
        Recommendations: {analysis_results.get('recommendations', [])}
        Confidence Scores: {analysis_results.get('confidence_scores', {})}
        Full Analysis: {analysis_results.get('analysis_results', {})}
        
        USER DATA CONTEXT:
        {user_data}
        
        Please create a rich, detailed summary that:
        1. Highlights the most important findings
        2. Explains the implications of the analysis
        3. Provides clear context for decision-making
        4. Connects different insights to show the bigger picture
        5. Maintains a logical flow of information
        
        The summary should be comprehensive yet clear, suitable for both immediate use and future reference.
        """
        
        messages = [
            {"role": "system", "content": self.get_system_prompt()},
            {"role": "user", "content": prompt}
        ]
        
        return await self.call_llm(messages, temperature=0.5)
    
    async def _build_feedback_informed_context(
        self, 
        analysis_results: Dict[str, Any],
        user_data: Dict[str, Any],
        markdown_script: Optional[str],
        feedback: Optional[str],
        memory_records: list
    ) -> str:
        """Build context that incorporates feedback and previous memory"""
        
        # Extract relevant memory context
        memory_context = self._extract_memory_context(memory_records)
        
        prompt = f"""
        Create an updated, comprehensive context that incorporates all available information:
        
        ORIGINAL ANALYSIS RESULTS:
        {analysis_results}
        
        USER DATA:
        {user_data}
        
        GENERATED MARKDOWN SCRIPT:
        {markdown_script if markdown_script else "No markdown script available"}
        
        HUMAN FEEDBACK:
        {feedback if feedback else "No feedback provided"}
        
        PREVIOUS MEMORY CONTEXT:
        {memory_context}
        
        Please create an integrated context that:
        1. Incorporates the human feedback to refine insights
        2. Adjusts recommendations based on feedback
        3. Includes relevant information from the markdown script
        4. Builds upon previous memory and learnings
        5. Highlights how the feedback has influenced the understanding
        6. Provides an evolved, more accurate picture based on all inputs
        
        The context should show progression and learning from the feedback while maintaining all valuable insights.
        """
        
        messages = [
            {"role": "system", "content": self.get_system_prompt()},
            {"role": "user", "content": prompt}
        ]
        
        return await self.call_llm(messages, temperature=0.5)
    
    def _extract_memory_context(self, memory_records: list) -> str:
        """Extract relevant context from memory records"""
        if not memory_records:
            return "No previous memory records available."
        
        context_parts = []
        for record in memory_records:
            if isinstance(record, dict):
                memory_type = record.get("memory_type", "Unknown")
                content = record.get("content", {})
                context_parts.append(f"{memory_type}: {content}")
        
        return "\n".join(context_parts)