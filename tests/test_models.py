"""
Smoke Test Automation - Unit Tests
Run with: pytest tests/
"""

import pytest
from app.models.schemas import (
    SiteCreate, TestScenarioCreate, ActionType, TestStatus
)


class TestSchemas:
    """Test Pydantic models"""
    
    def test_site_create_valid(self):
        """Test valid site creation"""
        site = SiteCreate(
            site_name="Test Site",
            base_url="https://example.com",
            is_active=True
        )
        assert site.site_name == "Test Site"
        assert str(site.base_url) == "https://example.com/"
    
    def test_site_create_invalid_url(self):
        """Test invalid URL raises error"""
        with pytest.raises(Exception):
            SiteCreate(
                site_name="Test",
                base_url="not-a-url",
                is_active=True
            )
    
    def test_scenario_create_valid(self):
        """Test valid scenario creation"""
        scenario = TestScenarioCreate(
            site_id="123e4567-e89b-12d3-a456-426614174000",
            step_name="Test Step",
            action_type=ActionType.CLICK,
            selector="#button",
            value=None,
            step_order=1,
            timeout=30000
        )
        assert scenario.step_name == "Test Step"
        assert scenario.action_type == ActionType.CLICK
    
    def test_scenario_invalid_timeout(self):
        """Test invalid timeout raises error"""
        with pytest.raises(Exception):
            TestScenarioCreate(
                site_id="123e4567-e89b-12d3-a456-426614174000",
                step_name="Test",
                action_type=ActionType.CLICK,
                selector="#btn",
                value=None,
                step_order=1,
                timeout=999  # Too low
            )


class TestActionTypes:
    """Test action type enum"""
    
    def test_action_types(self):
        """Test all action types are defined"""
        expected = {
            "navigate", "click", "fill", "wait",
            "check_text", "check_element", "screenshot"
        }
        actual = {action.value for action in ActionType}
        assert actual == expected


class TestStatusEnum:
    """Test status enum"""
    
    def test_status_values(self):
        """Test all status values are defined"""
        expected = {"success", "failed", "partial", "running"}
        actual = {status.value for status in TestStatus}
        assert actual == expected


# Integration tests would go here
# Example:
# @pytest.mark.asyncio
# async def test_playwright_service():
#     """Test Playwright service execution"""
#     pass

# Add more tests as needed
