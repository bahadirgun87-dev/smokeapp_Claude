from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from app.core.config import get_settings
from app.core.database import get_db
from app.core.logger import logger
from app.services.test_runner import TestRunner
import asyncio

settings = get_settings()


class SchedulerService:
    """Automated test scheduler"""
    
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.is_running = False
    
    async def start(self):
        """Start the scheduler"""
        if not settings.enable_scheduled_tests:
            logger.info("⏸️ Scheduled tests disabled in configuration")
            return
        
        if self.is_running:
            logger.warning("Scheduler already running")
            return
        
        # Add job to run tests periodically
        self.scheduler.add_job(
            self._run_all_tests,
            trigger=IntervalTrigger(minutes=settings.schedule_interval_minutes),
            id='smoke_tests',
            name='Run smoke tests for all active sites',
            replace_existing=True
        )
        
        self.scheduler.start()
        self.is_running = True
        
        logger.info(
            f"⏰ Scheduler started - Running tests every {settings.schedule_interval_minutes} minutes"
        )
    
    async def stop(self):
        """Stop the scheduler"""
        if self.scheduler.running:
            self.scheduler.shutdown(wait=True)
            self.is_running = False
            logger.info("⏸️ Scheduler stopped")
    
    async def _run_all_tests(self):
        """Run tests for all active sites"""
        logger.info("🔄 Scheduled test run started")
        
        try:
            db = get_db()
            
            # Get all active sites
            response = db.table('sites')\
                .select('*')\
                .eq('is_active', True)\
                .execute()
            
            if not response.data:
                logger.info("No active sites found")
                return
            
            # Run tests for each site
            test_runner = TestRunner()
            
            for site in response.data:
                try:
                    logger.info(f"🧪 Testing {site['site_name']}")
                    result = await test_runner.run_test(site['id'])
                    
                    if result['status'] == 'failed':
                        logger.warning(
                            f"⚠️ {site['site_name']} test failed: {result.get('error', 'Unknown error')}"
                        )
                    else:
                        logger.info(f"✅ {site['site_name']} test passed")
                    
                    # Small delay between tests
                    await asyncio.sleep(5)
                
                except Exception as e:
                    logger.error(f"Error testing {site['site_name']}: {e}")
            
            logger.info("✅ Scheduled test run completed")
        
        except Exception as e:
            logger.error(f"Scheduled test run error: {e}")


# Global scheduler instance
scheduler_service = SchedulerService()
