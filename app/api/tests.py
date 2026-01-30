from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from typing import List
from app.models.schemas import TestRun, TestExecutionResponse
from app.core.database import get_db
from app.core.logger import logger
from app.services.test_runner import TestRunner
from supabase import Client

router = APIRouter(prefix="/tests", tags=["Test Execution"])


@router.post("/run/{site_id}", response_model=TestExecutionResponse)
async def run_test(
    site_id: str,
    background_tasks: BackgroundTasks,
    db: Client = Depends(get_db)
):
    """
    Execute smoke test for a specific site
    
    The test runs synchronously and returns results immediately.
    Notifications are sent in the background if configured.
    """
    try:
        test_runner = TestRunner()
        result = await test_runner.run_test(site_id)
        return result
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Test execution error: {e}")
        raise HTTPException(status_code=500, detail=f"Test execution failed: {str(e)}")


@router.post("/run-all")
async def run_all_tests(db: Client = Depends(get_db)):
    """
    Execute tests for all active sites
    
    Returns summary of test executions
    """
    try:
        # Get all active sites
        sites_response = db.table('sites')\
            .select('*')\
            .eq('is_active', True)\
            .execute()
        
        if not sites_response.data:
            return {"message": "No active sites found", "results": []}
        
        test_runner = TestRunner()
        results = []
        
        for site in sites_response.data:
            try:
                result = await test_runner.run_test(site['id'])
                results.append({
                    "site_id": site['id'],
                    "site_name": site['site_name'],
                    "status": result['status'],
                    "completed_steps": result['completed_steps'],
                    "total_steps": result['total_steps']
                })
            except Exception as e:
                logger.error(f"Error testing {site['site_name']}: {e}")
                results.append({
                    "site_id": site['id'],
                    "site_name": site['site_name'],
                    "status": "error",
                    "error": str(e)
                })
        
        return {
            "message": f"Tested {len(results)} sites",
            "results": results
        }
    
    except Exception as e:
        logger.error(f"Run all tests error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/runs/{site_id}", response_model=List[TestRun])
async def get_test_runs(
    site_id: str,
    limit: int = 50,
    db: Client = Depends(get_db)
):
    """Get test run history for a specific site"""
    try:
        response = db.table('test_runs')\
            .select('*')\
            .eq('site_id', site_id)\
            .order('executed_at', desc=True)\
            .limit(limit)\
            .execute()
        
        return response.data
    
    except Exception as e:
        logger.error(f"Error getting test runs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/runs", response_model=List[TestRun])
async def get_all_test_runs(
    limit: int = 100,
    status: str = None,
    db: Client = Depends(get_db)
):
    """Get test run history for all sites"""
    try:
        query = db.table('test_runs').select('*')
        
        if status:
            query = query.eq('status', status)
        
        response = query\
            .order('executed_at', desc=True)\
            .limit(limit)\
            .execute()
        
        return response.data
    
    except Exception as e:
        logger.error(f"Error getting all test runs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/latest-status")
async def get_latest_status(db: Client = Depends(get_db)):
    """
    Get latest test status for all sites
    
    Returns a summary view perfect for dashboards
    """
    try:
        # Get all sites
        sites = db.table('sites')\
            .select('*')\
            .eq('is_active', True)\
            .execute()
        
        if not sites.data:
            return []
        
        result = []
        
        for site in sites.data:
            # Get latest test run
            latest = db.table('test_runs')\
                .select('*')\
                .eq('site_id', site['id'])\
                .order('executed_at', desc=True)\
                .limit(1)\
                .execute()
            
            site_status = {
                "site_id": site['id'],
                "site_name": site['site_name'],
                "base_url": site['base_url'],
                "last_test": None
            }
            
            if latest.data:
                test = latest.data[0]
                site_status["last_test"] = {
                    "status": test['status'],
                    "executed_at": test['executed_at'],
                    "duration_seconds": test.get('duration_seconds'),
                    "completed_steps": test.get('completed_steps', 0),
                    "total_steps": test.get('total_steps', 0),
                    "error_message": test.get('error_message')
                }
            
            result.append(site_status)
        
        return result
    
    except Exception as e:
        logger.error(f"Error getting latest status: {e}")
        raise HTTPException(status_code=500, detail=str(e))
