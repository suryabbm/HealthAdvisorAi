from supabase import create_client, Client
from config import settings
import logging

logger = logging.getLogger(__name__)


class SupabaseClient:
    _instance = None
    _client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    @property
    def client(self) -> Client:
        if self._client is None:
            self._client = create_client(
                settings.supabase_url,
                settings.supabase_key
            )
            logger.info("Supabase client initialized")
        return self._client
    
    async def fetch_data(self, table: str, filters: dict = None):
        """Fetch data from Supabase table"""
        try:
            query = self.client.table(table).select("*")
            
            if filters:
                for key, value in filters.items():
                    query = query.eq(key, value)
            
            response = query.execute()
            return response.data
        except Exception as e:
            logger.error(f"Error fetching data from {table}: {str(e)}")
            raise
    
    async def insert_data(self, table: str, data: dict):
        """Insert data into Supabase table"""
        try:
            response = self.client.table(table).insert(data).execute()
            return response.data
        except Exception as e:
            logger.error(f"Error inserting data into {table}: {str(e)}")
            raise
    
    async def update_data(self, table: str, id: str, data: dict):
        """Update data in Supabase table"""
        try:
            response = self.client.table(table).update(data).eq("id", id).execute()
            return response.data
        except Exception as e:
            logger.error(f"Error updating data in {table}: {str(e)}")
            raise


# Global instance
supabase_client = SupabaseClient()