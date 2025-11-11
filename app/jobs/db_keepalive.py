import asyncio
import logging
from app.utils.helpers import get_mysql_pool

logger = logging.getLogger(__name__)

class DatabaseKeepalive:
    def __init__(self, interval: int = 60):
        """
        Initialize database keepalive job
        
        Args:
            interval: Interval in seconds between keepalive queries (default: 60)
        """
        self.interval = interval
        self.task = None
        self.running = False
    
    async def keepalive_query(self):
        """Execute SELECT 1 to keep connection alive"""
        try:
            pool = await get_mysql_pool()
            async with pool.acquire() as conn:
                async with conn.cursor() as cursor:
                    await cursor.execute("SELECT 1")
                    await cursor.fetchone()
            logger.debug("Database keepalive: Connection is alive")
        except Exception as e:
            logger.error(f"Database keepalive error: {str(e)}")
    
    async def run(self):
        """Run the keepalive job continuously"""
        self.running = True
        logger.info(f"Database keepalive started (interval: {self.interval}s)")
        
        while self.running:
            try:
                await self.keepalive_query()
                await asyncio.sleep(self.interval)
            except asyncio.CancelledError:
                logger.info("Database keepalive task cancelled")
                break
            except Exception as e:
                logger.error(f"Error in keepalive loop: {str(e)}")
                await asyncio.sleep(self.interval)
    
    def start(self):
        """Start the keepalive background task"""
        if not self.task or self.task.done():
            self.task = asyncio.create_task(self.run())
            logger.info("Database keepalive task started")
    
    async def stop(self):
        """Stop the keepalive background task"""
        self.running = False
        if self.task and not self.task.done():
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        logger.info("Database keepalive task stopped")

db_keepalive = DatabaseKeepalive(interval=60)
