from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from datetime import datetime
from enum import Enum


class ActionType(str, Enum):
    """Supported test action types"""
    NAVIGATE = "navigate"
    CLICK = "click"
    FILL = "fill"
    WAIT = "wait"
    CHECK_TEXT = "check_text"
    CHECK_ELEMENT = "check_element"
    SCREENSHOT = "screenshot"


class TestStatus(str, Enum):
    """Test execution status"""
    SUCCESS = "success"
    FAILED = "failed"
    PARTIAL = "partial"
    RUNNING = "running"


# Site Models
class SiteBase(BaseModel):
    site_name: str = Field(..., min_length=1, max_length=255)
    base_url: HttpUrl
    is_active: bool = True


class SiteCreate(SiteBase):
    pass


class SiteUpdate(BaseModel):
    site_name: Optional[str] = None
    base_url: Optional[HttpUrl] = None
    is_active: Optional[bool] = None


class Site(SiteBase):
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# Test Scenario Models
class TestScenarioBase(BaseModel):
    step_name: str = Field(..., min_length=1, max_length=255)
    action_type: ActionType
    selector: Optional[str] = Field(None, max_length=500)
    value: Optional[str] = None
    step_order: int = Field(..., ge=1)
    timeout: int = Field(30000, ge=1000, le=120000)  # 1-120 seconds in ms
    is_active: bool = True


class TestScenarioCreate(TestScenarioBase):
    site_id: str


class TestScenarioUpdate(BaseModel):
    step_name: Optional[str] = None
    action_type: Optional[ActionType] = None
    selector: Optional[str] = None
    value: Optional[str] = None
    step_order: Optional[int] = None
    timeout: Optional[int] = None
    is_active: Optional[bool] = None


class TestScenario(TestScenarioBase):
    id: str
    site_id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# Test Run Models
class TestRunBase(BaseModel):
    site_id: str
    status: TestStatus
    total_steps: int
    completed_steps: int = 0
    failed_step: Optional[str] = None
    error_message: Optional[str] = None
    duration_seconds: Optional[float] = None
    screenshot_url: Optional[str] = None


class TestRunCreate(TestRunBase):
    pass


class TestRun(TestRunBase):
    id: str
    executed_at: datetime
    
    class Config:
        from_attributes = True


# Response Models
class TestExecutionResponse(BaseModel):
    """Response for test execution"""
    status: TestStatus
    site_name: str
    total_steps: int
    completed_steps: int
    failed_at: Optional[str] = None
    error: Optional[str] = None
    duration: float
    screenshot_url: Optional[str] = None
    test_run_id: str


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    database: bool
    version: str = "1.0.0"
