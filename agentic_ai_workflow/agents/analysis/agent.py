from typing import Dict, Any, List
from core import BaseAgent
from config import settings
import logging
import json

logger = logging.getLogger(__name__)


class AnalysisAgent(BaseAgent):
    def __init__(self):
        # Use GPT-4 for better analysis capabilities
        super().__init__(name="Analysis Agent", model=settings.gpt4_model)
        
    def get_system_prompt(self) -> str:
        with open("agents/analysis/prompts/system_prompt.txt", "r") as f:
            return f.read()
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze data based on multiple criteria
        
        Args:
            input_data: Dict containing:
                - data: Structured data from data fetcher
                - analysis_criteria: List of criteria to analyze
                - context: Additional context for analysis
                - feedback_context: Optional previous feedback to consider
        
        Returns:
            Dict containing analysis results
        """
        try:
            data = input_data.get("data", {})
            criteria = input_data.get("analysis_criteria", [])
            context = input_data.get("context", "")
            feedback_context = input_data.get("feedback_context", None)
            
            # Build comprehensive analysis prompt
            analysis_prompt = self._build_analysis_prompt(data, criteria, context, feedback_context)
            
            messages = [
                {"role": "system", "content": self.get_system_prompt()},
                {"role": "user", "content": analysis_prompt}
            ]
            
            analysis_response = await self.call_llm(messages, temperature=0.3)
            
            # Parse and structure the analysis results
            structured_analysis = await self._structure_analysis(analysis_response)
            
            return {
                "analysis_results": structured_analysis,
                "criteria_analyzed": criteria,
                "confidence_scores": self._extract_confidence_scores(structured_analysis),
                "key_findings": self._extract_key_findings(structured_analysis),
                "recommendations": self._extract_recommendations(structured_analysis)
            }
            
        except Exception as e:
            logger.error(f"Error in AnalysisAgent: {str(e)}")
            raise
    
    def _build_analysis_prompt(self, data: Dict, criteria: List[str], 
                              context: str, feedback_context: str = None) -> str:
        prompt = f"""
        Please analyze the following data based on the specified criteria:
        
        DATA TO ANALYZE:
        {json.dumps(data, indent=2)}
        
        ANALYSIS CRITERIA:
        {chr(10).join(f"- {criterion}" for criterion in criteria)}
        
        CONTEXT:
        {context}
        """
        
        if feedback_context:
            prompt += f"""
        
        PREVIOUS FEEDBACK TO CONSIDER:
        {feedback_context}
        
        Please incorporate this feedback into your analysis and adjust your findings accordingly.
        """
        
        prompt += """
        
        Please provide a comprehensive analysis that includes:
        1. Key findings for each criterion
        2. Confidence level (High/Medium/Low) for each finding
        3. Supporting evidence from the data
        4. Identified patterns and trends
        5. Anomalies or outliers
        6. Actionable recommendations
        7. Limitations or caveats
        
        Structure your response in a clear, organized format.
        """
        
        return prompt
    
    async def _structure_analysis(self, raw_analysis: str) -> Dict[str, Any]:
        """Structure the raw analysis into a formatted dictionary"""
        structure_prompt = f"""
        Convert the following analysis into a structured JSON format:
        
        {raw_analysis}
        
        The JSON should have the following structure:
        {{
            "findings": [
                {{
                    "criterion": "criterion name",
                    "finding": "description",
                    "confidence": "High/Medium/Low",
                    "evidence": ["evidence1", "evidence2"]
                }}
            ],
            "patterns": ["pattern1", "pattern2"],
            "anomalies": ["anomaly1", "anomaly2"],
            "recommendations": ["recommendation1", "recommendation2"],
            "limitations": ["limitation1", "limitation2"]
        }}
        """
        
        messages = [
            {"role": "system", "content": "You are a JSON formatter. Convert the analysis into the requested JSON structure."},
            {"role": "user", "content": structure_prompt}
        ]
        
        structured_response = await self.call_llm(messages, temperature=0)
        
        try:
            return json.loads(structured_response)
        except json.JSONDecodeError:
            logger.warning("Failed to parse structured analysis, returning raw format")
            return {"raw_analysis": raw_analysis}
    
    def _extract_confidence_scores(self, analysis: Dict[str, Any]) -> Dict[str, str]:
        """Extract confidence scores from the analysis"""
        scores = {}
        if "findings" in analysis:
            for finding in analysis["findings"]:
                if "criterion" in finding and "confidence" in finding:
                    scores[finding["criterion"]] = finding["confidence"]
        return scores
    
    def _extract_key_findings(self, analysis: Dict[str, Any]) -> List[str]:
        """Extract key findings from the analysis"""
        findings = []
        if "findings" in analysis:
            for finding in analysis["findings"]:
                if "finding" in finding:
                    findings.append(finding["finding"])
        return findings
    
    def _extract_recommendations(self, analysis: Dict[str, Any]) -> List[str]:
        """Extract recommendations from the analysis"""
        return analysis.get("recommendations", [])