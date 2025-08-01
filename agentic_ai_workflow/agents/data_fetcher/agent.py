from typing import Dict, Any, List
from core import BaseAgent
from utils import supabase_client
import logging

logger = logging.getLogger(__name__)


class DataFetcherAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="Data Fetcher Agent")
        
    def get_system_prompt(self) -> str:
        with open("agents/data_fetcher/prompts/system_prompt.txt", "r") as f:
            return f.read()
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Fetch data from Supabase based on input requirements
        
        Args:
            input_data: Dict containing:
                - user_id: User identifier
                - tables: List of tables to fetch from
                - filters: Optional filters for data retrieval
                - query_context: Context about what data is needed
        
        Returns:
            Dict containing fetched data and metadata
        """
        try:
            user_id = input_data.get("user_id")
            tables = input_data.get("tables", ["user_data"])
            filters = input_data.get("filters", {})
            query_context = input_data.get("query_context", "")
            
            # Add user_id to filters if provided
            if user_id:
                filters["user_id"] = user_id
            
            fetched_data = {}
            
            # Fetch data from each requested table
            for table in tables:
                logger.info(f"Fetching data from table: {table}")
                data = await supabase_client.fetch_data(table, filters)
                fetched_data[table] = data
            
            # Use LLM to structure and organize the data
            messages = [
                {"role": "system", "content": self.get_system_prompt()},
                {"role": "user", "content": f"""
                Query Context: {query_context}
                
                I have fetched the following data:
                {fetched_data}
                
                Please organize and structure this data in a way that would be most useful for analysis.
                Identify key patterns, relationships, and relevant information.
                """}
            ]
            
            structured_response = await self.call_llm(messages)
            
            return {
                "raw_data": fetched_data,
                "structured_data": structured_response,
                "metadata": {
                    "tables_queried": tables,
                    "filters_applied": filters,
                    "record_count": {table: len(data) for table, data in fetched_data.items()}
                }
            }
            
        except Exception as e:
            logger.error(f"Error in DataFetcherAgent: {str(e)}")
            raise