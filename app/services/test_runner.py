from typing import Dict, Any
from app.core.database import get_db
from app.core.logger import logger
from app.models.schemas import TestScenario, TestStatus
from app.services.playwright_service import PlaywrightService
from app.services.notification_service import NotificationService
from datetime import datetime
import base64


class TestRunner:
    """Orchestrates test execution and result storage"""
    
    async def run_test(self, site_id: str) -> Dict[str, Any]:
        """
        Execute smoke test for a site
        
        Args:
            site_id: UUID of the site to test
            
        Returns:
            Dict with test results
        """
        db = get_db()
        
        try:
            # Get site details
            site_response = db.table('sites')\
                .select('*')\
                .eq('id', site_id)\
                .single()\
                .execute()
            
            if not site_response.data:
                raise ValueError(f"Site not found: {site_id}")
            
            site = site_response.data
            site_name = site['site_name']
            base_url = site['base_url']
            
            logger.info(f"🎬 Starting test for {site_name}")
            
            # Get active test scenarios
            scenarios_response = db.table('test_scenarios')\
                .select('*')\
                .eq('site_id', site_id)\
                .eq('is_active', True)\
                .execute()
            
            if not scenarios_response.data or len(scenarios_response.data) == 0:
                raise ValueError(f"No active test scenarios found for {site_name}")
            
            # Convert to Pydantic models
            scenarios = [TestScenario(**s) for s in scenarios_response.data]
            
            # Execute test with Playwright
            async with PlaywrightService() as playwright:
                test_result = await playwright.execute_test(base_url, scenarios)
            
            # Upload screenshot to Supabase Storage if available
            screenshot_url = None
            if test_result.get('screenshot_data'):
                screenshot_url = await self._upload_screenshot(
                    site_id,
                    test_result['screenshot_data']
                )
            
            # Save test run to database
            test_run_data = {
                'site_id': site_id,
                'status': test_result['status'].value,
                'total_steps': test_result['total_steps'],
                'completed_steps': test_result['completed_steps'],
                'failed_step': test_result.get('failed_at'),
                'error_message': test_result.get('error'),
                'duration_seconds': test_result['duration'],
                'screenshot_url': screenshot_url,
                'executed_at': datetime.now().isoformat()
            }
            
            run_response = db.table('test_runs')\
                .insert(test_run_data)\
                .execute()
            
            test_run_id = run_response.data[0]['id'] if run_response.data else None
            
            # Send notification if test failed
            if test_result['status'] == TestStatus.FAILED:
                await NotificationService.send_test_failure_alert(
                    site_name=site_name,
                    failed_step=test_result.get('failed_at', 'Unknown'),
                    error_message=test_result.get('error', 'Unknown error'),
                    screenshot_url=screenshot_url
                )
            
            # Prepare response
            response = {
                'status': test_result['status'].value,
                'site_name': site_name,
                'total_steps': test_result['total_steps'],
                'completed_steps': test_result['completed_steps'],
                'failed_at': test_result.get('failed_at'),
                'error': test_result.get('error'),
                'duration': test_result['duration'],
                'screenshot_url': screenshot_url,
                'test_run_id': test_run_id
            }
            
            logger.info(
                f"✅ Test completed for {site_name}: "
                f"{test_result['completed_steps']}/{test_result['total_steps']} steps"
            )
            
            return response
        
        except Exception as e:
            logger.error(f"Test execution failed: {e}")
            
            # Try to save failed run
            try:
                error_run_data = {
                    'site_id': site_id,
                    'status': 'failed',
                    'total_steps': 0,
                    'completed_steps': 0,
                    'error_message': str(e),
                    'executed_at': datetime.now().isoformat()
                }
                db.table('test_runs').insert(error_run_data).execute()
            except:
                pass
            
            raise
    
    async def _upload_screenshot(self, site_id: str, screenshot_base64: str) -> str:
        """Upload screenshot to Supabase Storage"""
        try:
            db = get_db()
            
            # Decode base64
            screenshot_bytes = base64.b64decode(screenshot_base64)
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshots/{site_id}/{timestamp}.png"
            
            # Upload to Supabase Storage
            response = db.storage.from_('test-screenshots').upload(
                filename,
                screenshot_bytes,
                {'content-type': 'image/png'}
            )
            
            # Get public URL
            public_url = db.storage.from_('test-screenshots').get_public_url(filename)
            
            logger.info(f"📸 Screenshot uploaded: {public_url}")
            return public_url
        
        except Exception as e:
            logger.error(f"Screenshot upload failed: {e}")
            return None
