from supabase import create_client, Client
from app.core.config import get_settings
from loguru import logger

settings = get_settings()


class Database:
    """Database connection manager"""
    
    _client: Client = None
    
    @classmethod
    def get_client(cls) -> Client:
        """Get or create Supabase client"""
        if cls._client is None:
            try:
                cls._client = create_client(
                    settings.supabase_url,
                    settings.supabase_key
                )
                logger.info("✅ Supabase client initialized")
            except Exception as e:
                logger.error(f"❌ Failed to initialize Supabase: {e}")
                raise
        return cls._client
    
    @classmethod
    async def health_check(cls) -> bool:
        """Check database connection health"""
        try:
            client = cls.get_client()
            # Simple query to check connection
            result = client.table('sites').select("id").limit(1).execute()
            return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False


def get_db() -> Client:
    """Dependency for FastAPI routes"""
    return Database.get_client()
