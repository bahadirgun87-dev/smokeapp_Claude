from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.models.schemas import TestScenario, TestScenarioCreate, TestScenarioUpdate
from app.core.database import get_db
from app.core.logger import logger
from supabase import Client

router = APIRouter(prefix="/scenarios", tags=["Test Scenarios"])


@router.post("/", response_model=TestScenario, status_code=201)
async def create_scenario(
    scenario: TestScenarioCreate,
    db: Client = Depends(get_db)
):
    """Create a new test scenario"""
    try:
        # Verify site exists
        site_check = db.table('sites')\
            .select('id')\
            .eq('id', scenario.site_id)\
            .execute()
        
        if not site_check.data:
            raise HTTPException(status_code=404, detail="Site not found")
        
        # Create scenario
        data = scenario.model_dump()
        response = db.table('test_scenarios').insert(data).execute()
        
        if not response.data:
            raise HTTPException(status_code=500, detail="Failed to create scenario")
        
        logger.info(f"✅ Scenario created: {scenario.step_name}")
        return response.data[0]
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating scenario: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/site/{site_id}", response_model=List[TestScenario])
async def list_scenarios_by_site(
    site_id: str,
    is_active: bool = None,
    db: Client = Depends(get_db)
):
    """List all scenarios for a specific site"""
    try:
        query = db.table('test_scenarios')\
            .select('*')\
            .eq('site_id', site_id)
        
        if is_active is not None:
            query = query.eq('is_active', is_active)
        
        response = query.order('step_order').execute()
        return response.data
    
    except Exception as e:
        logger.error(f"Error listing scenarios: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{scenario_id}", response_model=TestScenario)
async def get_scenario(scenario_id: str, db: Client = Depends(get_db)):
    """Get a specific scenario by ID"""
    try:
        response = db.table('test_scenarios')\
            .select('*')\
            .eq('id', scenario_id)\
            .single()\
            .execute()
        
        if not response.data:
            raise HTTPException(status_code=404, detail="Scenario not found")
        
        return response.data
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting scenario: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{scenario_id}", response_model=TestScenario)
async def update_scenario(
    scenario_id: str,
    scenario_update: TestScenarioUpdate,
    db: Client = Depends(get_db)
):
    """Update a test scenario"""
    try:
        # Get existing scenario
        existing = db.table('test_scenarios')\
            .select('*')\
            .eq('id', scenario_id)\
            .single()\
            .execute()
        
        if not existing.data:
            raise HTTPException(status_code=404, detail="Scenario not found")
        
        # Update
        update_data = scenario_update.model_dump(exclude_unset=True)
        response = db.table('test_scenarios')\
            .update(update_data)\
            .eq('id', scenario_id)\
            .execute()
        
        logger.info(f"✅ Scenario updated: {scenario_id}")
        return response.data[0]
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating scenario: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{scenario_id}", status_code=204)
async def delete_scenario(scenario_id: str, db: Client = Depends(get_db)):
    """Delete a test scenario"""
    try:
        response = db.table('test_scenarios')\
            .delete()\
            .eq('id', scenario_id)\
            .execute()
        
        if not response.data:
            raise HTTPException(status_code=404, detail="Scenario not found")
        
        logger.info(f"🗑️ Scenario deleted: {scenario_id}")
        return None
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting scenario: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/bulk", response_model=List[TestScenario])
async def create_bulk_scenarios(
    scenarios: List[TestScenarioCreate],
    db: Client = Depends(get_db)
):
    """Create multiple scenarios at once"""
    try:
        if not scenarios:
            raise HTTPException(status_code=400, detail="No scenarios provided")
        
        # Verify site exists
        site_id = scenarios[0].site_id
        site_check = db.table('sites')\
            .select('id')\
            .eq('id', site_id)\
            .execute()
        
        if not site_check.data:
            raise HTTPException(status_code=404, detail="Site not found")
        
        # Insert all scenarios
        data = [s.model_dump() for s in scenarios]
        response = db.table('test_scenarios').insert(data).execute()
        
        logger.info(f"✅ Created {len(scenarios)} scenarios for site {site_id}")
        return response.data
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating bulk scenarios: {e}")
        raise HTTPException(status_code=500, detail=str(e))
