from typing import Dict, Any, List
from datetime import datetime
from core import BaseAgent
from utils import supabase_client
from models import MemoryRecord, MemoryType
import logging
import json

logger = logging.getLogger(__name__)


class MemoryAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="Memory Agent")
        self.memory_table = "memory_records"
        
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Store and retrieve memory records from Supabase
        
        Args:
            input_data: Dict containing:
                - action: "store" or "retrieve"
                - user_id: User identifier
                - session_id: Session identifier
                - memory_type: Type of memory (analysis, context, markdown, feedback, summary)
                - content: Content to store (for store action)
                - filters: Filters for retrieval (for retrieve action)
        
        Returns:
            Dict containing operation result
        """
        try:
            action = input_data.get("action", "store")
            
            if action == "store":
                return await self._store_memory(input_data)
            elif action == "retrieve":
                return await self._retrieve_memory(input_data)
            else:
                raise ValueError(f"Unknown action: {action}")
                
        except Exception as e:
            logger.error(f"Error in MemoryAgent: {str(e)}")
            raise
    
    async def _store_memory(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Store memory record in Supabase"""
        user_id = input_data.get("user_id")
        session_id = input_data.get("session_id")
        memory_type = input_data.get("memory_type")
        content = input_data.get("content")
        metadata = input_data.get("metadata", {})
        
        if not all([user_id, session_id, memory_type, content]):
            raise ValueError("Missing required fields for storing memory")
        
        # Create memory record
        memory_record = MemoryRecord(
            user_id=user_id,
            session_id=session_id,
            memory_type=memory_type,
            content=content if isinstance(content, dict) else {"data": content},
            metadata=metadata,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        # Store in Supabase
        record_data = memory_record.model_dump(exclude_none=True)
        stored_record = await supabase_client.insert_data(
            self.memory_table, 
            record_data
        )
        
        logger.info(f"Stored {memory_type} memory for user {user_id}, session {session_id}")
        
        return {
            "success": True,
            "memory_id": stored_record[0]["id"] if stored_record else None,
            "memory_type": memory_type,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async def _retrieve_memory(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Retrieve memory records from Supabase"""
        user_id = input_data.get("user_id")
        session_id = input_data.get("session_id")
        memory_types = input_data.get("memory_types", [])
        limit = input_data.get("limit", 10)
        
        filters = {"user_id": user_id}
        if session_id:
            filters["session_id"] = session_id
        
        # Retrieve records
        records = await supabase_client.fetch_data(self.memory_table, filters)
        
        # Filter by memory types if specified
        if memory_types:
            records = [r for r in records if r.get("memory_type") in memory_types]
        
        # Sort by created_at descending and limit
        records.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        records = records[:limit]
        
        # Organize by type
        organized_memories = {}
        for record in records:
            memory_type = record.get("memory_type")
            if memory_type not in organized_memories:
                organized_memories[memory_type] = []
            organized_memories[memory_type].append(record)
        
        return {
            "success": True,
            "total_records": len(records),
            "memories": organized_memories,
            "raw_records": records
        }
    
    async def store_workflow_state(self, user_id: str, session_id: str, 
                                  workflow_data: Dict[str, Any]) -> Dict[str, Any]:
        """Store complete workflow state including all agent outputs"""
        try:
            # Create comprehensive memory record
            workflow_memory = {
                "analysis_results": workflow_data.get("analysis_results"),
                "context": workflow_data.get("context"),
                "markdown_script": workflow_data.get("markdown_script"),
                "feedback": workflow_data.get("feedback"),
                "final_context": workflow_data.get("final_context"),
                "timestamp": datetime.utcnow().isoformat()
            }
            
            return await self._store_memory({
                "user_id": user_id,
                "session_id": session_id,
                "memory_type": MemoryType.SUMMARY,
                "content": workflow_memory,
                "metadata": {
                    "workflow_complete": True,
                    "has_feedback": workflow_data.get("feedback") is not None
                }
            })
            
        except Exception as e:
            logger.error(f"Error storing workflow state: {str(e)}")
            raise
    
    async def get_user_history(self, user_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Get user's recent workflow history"""
        try:
            result = await self._retrieve_memory({
                "user_id": user_id,
                "memory_types": [MemoryType.SUMMARY],
                "limit": limit
            })
            
            return result.get("memories", {}).get(MemoryType.SUMMARY, [])