import asyncio
import httpx
import json
from datetime import datetime

# API base URL
BASE_URL = "http://localhost:8000/api/v1"


async def example_workflow():
    """Example of using the agentic AI workflow"""
    
    async with httpx.AsyncClient() as client:
        # Step 1: Execute workflow
        print("1. Executing workflow...")
        workflow_request = {
            "user_id": "user_123",
            "session_id": f"session_{datetime.now().timestamp()}",
            "query_context": "Analyze user's health metrics for the past month and identify trends",
            "analysis_criteria": [
                "Identify positive and negative trends",
                "Detect any anomalies or outliers",
                "Assess overall health status",
                "Provide actionable recommendations",
                "Risk assessment for future health issues"
            ],
            "tables": ["user_data", "health_metrics"],
            "include_feedback": True
        }
        
        response = await client.post(
            f"{BASE_URL}/workflow/execute",
            json=workflow_request
        )
        
        if response.status_code == 200:
            result = response.json()
            print("Workflow executed successfully!")
            print(f"Session ID: {workflow_request['session_id']}")
            
            # Extract feedback request if present
            feedback_request = result.get("results", {}).get("feedback_request")
            if feedback_request and feedback_request.get("status") == "pending":
                feedback_request_id = feedback_request.get("feedback_request_id")
                print(f"\n2. Feedback requested: {feedback_request_id}")
                print("Feedback context:")
                print(feedback_request.get("feedback_request", {}).get("context", "")[:500] + "...")
                
                # Step 2: Submit feedback (simulated)
                print("\n3. Submitting feedback...")
                feedback_submission = {
                    "feedback_request_id": feedback_request_id,
                    "feedback": "The analysis looks comprehensive. Please add more emphasis on sleep patterns and their correlation with other health metrics.",
                    "approved": True,
                    "modifications": "Include a section on sleep quality analysis"
                }
                
                feedback_response = await client.post(
                    f"{BASE_URL}/feedback/submit",
                    json=feedback_submission
                )
                
                if feedback_response.status_code == 200:
                    print("Feedback processed successfully!")
        
        # Step 3: Query memory
        print("\n4. Querying memory records...")
        memory_query = {
            "user_id": "user_123",
            "memory_types": ["analysis", "context", "markdown"],
            "limit": 5
        }
        
        memory_response = await client.post(
            f"{BASE_URL}/memory/query",
            json=memory_query
        )
        
        if memory_response.status_code == 200:
            memory_data = memory_response.json()
            print(f"Found {memory_data.get('total_records', 0)} memory records")
        
        # Step 4: Get user history
        print("\n5. Getting user history...")
        history_response = await client.get(
            f"{BASE_URL}/memory/history/user_123?limit=3"
        )
        
        if history_response.status_code == 200:
            history_data = history_response.json()
            print(f"Retrieved {history_data.get('count', 0)} historical records")


async def custom_analysis_example():
    """Example of custom analysis"""
    
    async with httpx.AsyncClient() as client:
        print("\nRunning custom analysis...")
        
        # Sample data
        custom_data = {
            "health_metrics": [
                {"date": "2024-01-01", "steps": 8000, "heart_rate": 72, "sleep_hours": 7.5},
                {"date": "2024-01-02", "steps": 10000, "heart_rate": 70, "sleep_hours": 8},
                {"date": "2024-01-03", "steps": 6000, "heart_rate": 75, "sleep_hours": 6},
            ]
        }
        
        response = await client.post(
            f"{BASE_URL}/analysis/custom",
            params={
                "user_id": "user_123",
                "context": "Analyze daily health metrics"
            },
            json={
                "data": custom_data,
                "criteria": ["Calculate averages", "Identify patterns", "Health recommendations"]
            }
        )
        
        if response.status_code == 200:
            print("Custom analysis completed!")
            result = response.json()
            print(f"Key findings: {result.get('analysis', {}).get('key_findings', [])[:2]}")


async def generate_markdown_example():
    """Example of markdown generation"""
    
    async with httpx.AsyncClient() as client:
        print("\nGenerating markdown report...")
        
        analysis_results = {
            "key_findings": [
                "Average daily steps: 8,000",
                "Sleep quality improving",
                "Heart rate within normal range"
            ],
            "recommendations": [
                "Increase daily activity by 15%",
                "Maintain consistent sleep schedule",
                "Continue monitoring heart rate"
            ]
        }
        
        response = await client.post(
            f"{BASE_URL}/markdown/generate",
            json={
                "analysis_results": analysis_results,
                "context": "Monthly health summary for user",
                "template_type": "executive_summary",
                "user_id": "user_123"
            }
        )
        
        if response.status_code == 200:
            print("Markdown generated successfully!")
            result = response.json()
            print(f"Word count: {result.get('metadata', {}).get('word_count', 0)}")


async def main():
    """Run all examples"""
    print("=== Agentic AI Workflow Examples ===\n")
    
    # Check API health
    async with httpx.AsyncClient() as client:
        try:
            health_response = await client.get(f"{BASE_URL}/health")
            if health_response.status_code == 200:
                print("API is healthy ✓\n")
            else:
                print("API health check failed!")
                return
        except Exception as e:
            print(f"Cannot connect to API: {e}")
            print("Make sure the API is running on http://localhost:8000")
            return
    
    # Run examples
    await example_workflow()
    await custom_analysis_example()
    await generate_markdown_example()
    
    print("\n=== Examples completed! ===")


if __name__ == "__main__":
    asyncio.run(main())