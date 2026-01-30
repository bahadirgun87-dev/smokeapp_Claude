from playwright.async_api import async_playwright, Browser, Page, TimeoutError as PlaywrightTimeout
from typing import List, Dict, Any, Optional
from app.models.schemas import TestScenario, ActionType, TestStatus
from app.core.logger import logger
from datetime import datetime
import asyncio
import base64


class PlaywrightService:
    """Playwright-based smoke test executor"""
    
    def __init__(self):
        self.browser: Optional[Browser] = None
        self.playwright = None
    
    async def __aenter__(self):
        """Context manager entry"""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=True,
            args=[
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage',
                '--disable-gpu'
            ]
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
    
    async def execute_test(
        self,
        base_url: str,
        scenarios: List[TestScenario],
        max_retries: int = 3
    ) -> Dict[str, Any]:
        """
        Execute smoke test scenarios
        
        Args:
            base_url: Base URL of the site
            scenarios: List of test scenarios to execute
            max_retries: Maximum retry attempts per action
            
        Returns:
            Dict with test results
        """
        start_time = datetime.now()
        result = {
            "status": TestStatus.SUCCESS,
            "total_steps": len(scenarios),
            "completed_steps": 0,
            "failed_at": None,
            "error": None,
            "screenshot_data": None,
            "duration": 0.0
        }
        
        # Sort scenarios by step_order
        sorted_scenarios = sorted(scenarios, key=lambda x: x.step_order)
        
        try:
            # Create browser context
            context = await self.browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            page = await context.new_page()
            
            logger.info(f"🚀 Starting test execution for {base_url}")
            
            for scenario in sorted_scenarios:
                try:
                    await self._execute_action(page, base_url, scenario, max_retries)
                    result["completed_steps"] += 1
                    logger.info(f"✅ Step {scenario.step_order}/{len(scenarios)}: {scenario.step_name}")
                    
                except Exception as e:
                    result["status"] = TestStatus.FAILED
                    result["failed_at"] = scenario.step_name
                    result["error"] = str(e)
                    
                    # Take screenshot on failure
                    try:
                        screenshot = await page.screenshot(full_page=True)
                        result["screenshot_data"] = base64.b64encode(screenshot).decode()
                    except:
                        pass
                    
                    logger.error(f"❌ Step failed: {scenario.step_name} - {e}")
                    break
            
            await context.close()
            
            # Calculate duration
            end_time = datetime.now()
            result["duration"] = (end_time - start_time).total_seconds()
            
            if result["completed_steps"] == result["total_steps"]:
                result["status"] = TestStatus.SUCCESS
                logger.info(f"🎉 Test completed successfully in {result['duration']:.2f}s")
            
        except Exception as e:
            result["status"] = TestStatus.FAILED
            result["error"] = f"Test execution error: {str(e)}"
            logger.error(f"💥 Test execution failed: {e}")
        
        return result
    
    async def _execute_action(
        self,
        page: Page,
        base_url: str,
        scenario: TestScenario,
        max_retries: int
    ):
        """Execute a single test action with retry logic"""
        
        timeout = scenario.timeout
        retry_count = 0
        last_error = None
        
        while retry_count < max_retries:
            try:
                if scenario.action_type == ActionType.NAVIGATE:
                    url = scenario.value if scenario.value else str(base_url)
                    await page.goto(url, wait_until='domcontentloaded', timeout=timeout)
                    await page.wait_for_load_state('networkidle', timeout=timeout)
                    return
                
                elif scenario.action_type == ActionType.CLICK:
                    element = page.locator(scenario.selector).first
                    await element.wait_for(state='visible', timeout=timeout)
                    await element.click(timeout=timeout)
                    await asyncio.sleep(1)  # Wait for any navigation/animation
                    return
                
                elif scenario.action_type == ActionType.FILL:
                    element = page.locator(scenario.selector).first
                    await element.wait_for(state='visible', timeout=timeout)
                    await element.fill(scenario.value or "", timeout=timeout)
                    return
                
                elif scenario.action_type == ActionType.WAIT:
                    wait_time = int(scenario.value) if scenario.value else 1000
                    await asyncio.sleep(wait_time / 1000)
                    return
                
                elif scenario.action_type == ActionType.CHECK_TEXT:
                    await page.wait_for_selector(
                        f"text={scenario.value}",
                        state='visible',
                        timeout=timeout
                    )
                    return
                
                elif scenario.action_type == ActionType.CHECK_ELEMENT:
                    element = page.locator(scenario.selector).first
                    await element.wait_for(state='visible', timeout=timeout)
                    return
                
                elif scenario.action_type == ActionType.SCREENSHOT:
                    await page.screenshot(
                        path=f"screenshots/{scenario.value or 'screenshot'}.png",
                        full_page=True
                    )
                    return
                
                else:
                    raise ValueError(f"Unknown action type: {scenario.action_type}")
            
            except PlaywrightTimeout as e:
                last_error = f"Timeout: {str(e)}"
                retry_count += 1
                if retry_count < max_retries:
                    logger.warning(f"⚠️ Retry {retry_count}/{max_retries} for {scenario.step_name}")
                    await asyncio.sleep(2)  # Wait before retry
            
            except Exception as e:
                last_error = str(e)
                retry_count += 1
                if retry_count < max_retries:
                    logger.warning(f"⚠️ Retry {retry_count}/{max_retries} for {scenario.step_name}")
                    await asyncio.sleep(2)
        
        # All retries exhausted
        raise Exception(f"Failed after {max_retries} attempts: {last_error}")
