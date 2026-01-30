import httpx
import asyncio
from typing import Optional
from app.core.config import get_settings
from app.core.logger import logger
from datetime import datetime

settings = get_settings()


class NotificationService:
    """Handle external notifications (Slack, Discord, etc.)"""
    
    @staticmethod
    async def send_slack_notification(
        site_name: str,
        status: str,
        error_message: Optional[str] = None,
        screenshot_url: Optional[str] = None,
        duration: Optional[float] = None
    ) -> bool:
        """
        Send test result notification to Slack
        
        Args:
            site_name: Name of the tested site
            status: Test status (success/failed)
            error_message: Error details if failed
            screenshot_url: URL to screenshot if available
            duration: Test duration in seconds
            
        Returns:
            bool: True if notification sent successfully
        """
        if not settings.slack_webhook_url:
            logger.debug("Slack webhook not configured, skipping notification")
            return False
        
        # Determine emoji and color
        if status == "success":
            emoji = "✅"
            color = "#36a64f"
            title = f"{emoji} Smoke Test Passed: {site_name}"
        else:
            emoji = "❌"
            color = "#ff0000"
            title = f"{emoji} Smoke Test Failed: {site_name}"
        
        # Build Slack message
        fields = [
            {
                "title": "Status",
                "value": status.upper(),
                "short": True
            },
            {
                "title": "Site",
                "value": site_name,
                "short": True
            }
        ]
        
        if duration:
            fields.append({
                "title": "Duration",
                "value": f"{duration:.2f}s",
                "short": True
            })
        
        if error_message:
            fields.append({
                "title": "Error",
                "value": error_message[:300],  # Limit length
                "short": False
            })
        
        attachment = {
            "fallback": title,
            "color": color,
            "title": title,
            "fields": fields,
            "footer": "Smoke Test Automation",
            "ts": int(datetime.now().timestamp())
        }
        
        if screenshot_url:
            attachment["image_url"] = screenshot_url
        
        payload = {
            "attachments": [attachment]
        }
        
        # Send notification with retry
        max_retries = 2
        for attempt in range(max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    response = await client.post(
                        settings.slack_webhook_url,
                        json=payload
                    )
                    
                    if response.status_code == 200:
                        logger.info(f"📱 Slack notification sent for {site_name}")
                        return True
                    else:
                        logger.warning(f"Slack notification failed: {response.status_code}")
            
            except Exception as e:
                logger.error(f"Slack notification error (attempt {attempt + 1}): {e}")
                
                if attempt < max_retries:
                    await asyncio.sleep(2)  # Wait before retry
        
        return False
    
    @staticmethod
    async def send_test_failure_alert(
        site_name: str,
        failed_step: str,
        error_message: str,
        screenshot_url: Optional[str] = None
    ):
        """Send immediate alert for test failure"""
        await NotificationService.send_slack_notification(
            site_name=site_name,
            status="failed",
            error_message=f"Failed at: {failed_step}\n{error_message}",
            screenshot_url=screenshot_url
        )
