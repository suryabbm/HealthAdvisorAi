from typing import Dict, Any, Optional
from core import BaseAgent
from config import settings
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class MarkdownGeneratorAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="Markdown Generator Agent")
        
    def get_system_prompt(self) -> str:
        with open("agents/markdown_generator/prompts/system_prompt.txt", "r") as f:
            return f.read()
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate formatted markdown script from analysis and context
        
        Args:
            input_data: Dict containing:
                - analysis_results: Analysis results from analysis agent
                - context: Context from context builder
                - template_type: Type of markdown template to use
                - user_info: User information for personalization
                - additional_sections: Optional additional sections to include
        
        Returns:
            Dict containing generated markdown script
        """
        try:
            analysis_results = input_data.get("analysis_results", {})
            context = input_data.get("context", "")
            template_type = input_data.get("template_type", "comprehensive_report")
            user_info = input_data.get("user_info", {})
            additional_sections = input_data.get("additional_sections", [])
            
            # Generate markdown based on template type
            if template_type == "comprehensive_report":
                markdown = await self._generate_comprehensive_report(
                    analysis_results, context, user_info, additional_sections
                )
            elif template_type == "executive_summary":
                markdown = await self._generate_executive_summary(
                    analysis_results, context, user_info
                )
            elif template_type == "action_plan":
                markdown = await self._generate_action_plan(
                    analysis_results, context, user_info
                )
            else:
                markdown = await self._generate_custom_markdown(
                    analysis_results, context, template_type, user_info
                )
            
            return {
                "markdown_script": markdown,
                "template_type": template_type,
                "metadata": {
                    "generated_at": datetime.utcnow().isoformat(),
                    "word_count": len(markdown.split()),
                    "sections": self._extract_sections(markdown)
                }
            }
            
        except Exception as e:
            logger.error(f"Error in MarkdownGeneratorAgent: {str(e)}")
            raise
    
    async def _generate_comprehensive_report(
        self, 
        analysis_results: Dict[str, Any],
        context: str,
        user_info: Dict[str, Any],
        additional_sections: list
    ) -> str:
        """Generate a comprehensive report in markdown format"""
        
        prompt = f"""
        Generate a comprehensive markdown report based on the following information:
        
        ANALYSIS RESULTS:
        {analysis_results}
        
        CONTEXT SUMMARY:
        {context}
        
        USER INFORMATION:
        {user_info}
        
        ADDITIONAL SECTIONS REQUIRED:
        {additional_sections}
        
        Please create a well-structured markdown document that includes:
        
        1. Title page with metadata
        2. Table of Contents
        3. Executive Summary
        4. Detailed Analysis
           - Key Findings (with subsections)
           - Data Insights
           - Patterns and Trends
        5. Recommendations
           - Priority Actions
           - Long-term Strategies
        6. Risk Assessment (if applicable)
        7. Appendices (if needed)
        
        Use the following markdown features:
        - # for main headings
        - ## for subheadings
        - ### for sub-subheadings
        - **bold** for emphasis
        - - or * for bullet points
        - 1. for numbered lists
        - | tables | where | appropriate |
        - > blockquotes for important notes
        - ```code blocks``` for technical content
        
        Ensure the document is professional, clear, and actionable.
        """
        
        messages = [
            {"role": "system", "content": self.get_system_prompt()},
            {"role": "user", "content": prompt}
        ]
        
        return await self.call_llm(messages, temperature=0.3)
    
    async def _generate_executive_summary(
        self,
        analysis_results: Dict[str, Any],
        context: str,
        user_info: Dict[str, Any]
    ) -> str:
        """Generate an executive summary in markdown format"""
        
        prompt = f"""
        Generate a concise executive summary in markdown format:
        
        ANALYSIS RESULTS:
        {analysis_results}
        
        CONTEXT:
        {context}
        
        USER INFO:
        {user_info}
        
        Create a 1-2 page executive summary that includes:
        
        # Executive Summary
        
        ## Overview
        Brief context and purpose
        
        ## Key Findings
        - Top 3-5 most important findings
        - Use bullet points
        
        ## Critical Insights
        Most important patterns or trends
        
        ## Recommended Actions
        1. Immediate actions (numbered list)
        2. Short-term recommendations
        3. Long-term considerations
        
        ## Conclusion
        Brief wrap-up and next steps
        
        Keep it concise, impactful, and focused on decision-making.
        """
        
        messages = [
            {"role": "system", "content": self.get_system_prompt()},
            {"role": "user", "content": prompt}
        ]
        
        return await self.call_llm(messages, temperature=0.3)
    
    async def _generate_action_plan(
        self,
        analysis_results: Dict[str, Any],
        context: str,
        user_info: Dict[str, Any]
    ) -> str:
        """Generate an action plan in markdown format"""
        
        prompt = f"""
        Generate a detailed action plan in markdown format:
        
        ANALYSIS RESULTS:
        {analysis_results}
        
        CONTEXT:
        {context}
        
        USER INFO:
        {user_info}
        
        Create an actionable plan with:
        
        # Action Plan
        
        ## Objectives
        Clear goals based on the analysis
        
        ## Timeline
        | Phase | Duration | Key Activities |
        |-------|----------|----------------|
        | Phase 1 | X weeks | Activities... |
        
        ## Immediate Actions (Next 7 Days)
        - [ ] Action item 1
        - [ ] Action item 2
        
        ## Short-term Goals (1-3 Months)
        ### Goal 1
        - Steps
        - Resources needed
        - Success metrics
        
        ## Long-term Strategy (3-12 Months)
        Strategic initiatives
        
        ## Success Metrics
        How to measure progress
        
        ## Risk Mitigation
        Potential risks and mitigation strategies
        
        Use checkboxes, tables, and clear structure for maximum usability.
        """
        
        messages = [
            {"role": "system", "content": self.get_system_prompt()},
            {"role": "user", "content": prompt}
        ]
        
        return await self.call_llm(messages, temperature=0.3)
    
    async def _generate_custom_markdown(
        self,
        analysis_results: Dict[str, Any],
        context: str,
        template_type: str,
        user_info: Dict[str, Any]
    ) -> str:
        """Generate custom markdown based on template type"""
        
        prompt = f"""
        Generate a {template_type} document in markdown format using:
        
        ANALYSIS RESULTS:
        {analysis_results}
        
        CONTEXT:
        {context}
        
        USER INFO:
        {user_info}
        
        Create a well-structured markdown document appropriate for a {template_type}.
        Use appropriate markdown formatting including headings, lists, tables, and emphasis.
        Ensure the content is relevant, professional, and actionable.
        """
        
        messages = [
            {"role": "system", "content": self.get_system_prompt()},
            {"role": "user", "content": prompt}
        ]
        
        return await self.call_llm(messages, temperature=0.3)
    
    def _extract_sections(self, markdown: str) -> list:
        """Extract section headings from markdown"""
        sections = []
        lines = markdown.split('\n')
        
        for line in lines:
            if line.startswith('#'):
                # Count the number of # to determine heading level
                level = len(line.split(' ')[0])
                heading = line.strip('#').strip()
                sections.append({
                    "level": level,
                    "heading": heading
                })
        
        return sections