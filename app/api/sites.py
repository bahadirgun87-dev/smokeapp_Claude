from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.models.schemas import Site, SiteCreate, SiteUpdate
from app.core.database import get_db
from app.core.logger import logger
from supabase import Client

router = APIRouter(prefix="/sites", tags=["Sites"])


@router.post("/", response_model=Site, status_code=201)
async def create_site(site: SiteCreate, db: Client = Depends(get_db)):
    """Create a new site"""
    try:
        data = site.model_dump()
        data['base_url'] = str(data['base_url'])  # Convert HttpUrl to string
        
        response = db.table('sites').insert(data).execute()
        
        if not response.data:
            raise HTTPException(status_code=500, detail="Failed to create site")
        
        logger.info(f"✅ Site created: {site.site_name}")
        return response.data[0]
    
    except Exception as e:
        logger.error(f"Error creating site: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[Site])
async def list_sites(
    is_active: bool = None,
    db: Client = Depends(get_db)
):
    """List all sites, optionally filtered by active status"""
    try:
        query = db.table('sites').select('*')
        
        if is_active is not None:
            query = query.eq('is_active', is_active)
        
        response = query.order('created_at', desc=True).execute()
        return response.data
    
    except Exception as e:
        logger.error(f"Error listing sites: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{site_id}", response_model=Site)
async def get_site(site_id: str, db: Client = Depends(get_db)):
    """Get a specific site by ID"""
    try:
        response = db.table('sites')\
            .select('*')\
            .eq('id', site_id)\
            .single()\
            .execute()
        
        if not response.data:
            raise HTTPException(status_code=404, detail="Site not found")
        
        return response.data
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting site: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{site_id}", response_model=Site)
async def update_site(
    site_id: str,
    site_update: SiteUpdate,
    db: Client = Depends(get_db)
):
    """Update a site"""
    try:
        # Get existing site
        existing = db.table('sites')\
            .select('*')\
            .eq('id', site_id)\
            .single()\
            .execute()
        
        if not existing.data:
            raise HTTPException(status_code=404, detail="Site not found")
        
        # Prepare update data
        update_data = site_update.model_dump(exclude_unset=True)
        if 'base_url' in update_data:
            update_data['base_url'] = str(update_data['base_url'])
        
        # Update
        response = db.table('sites')\
            .update(update_data)\
            .eq('id', site_id)\
            .execute()
        
        logger.info(f"✅ Site updated: {site_id}")
        return response.data[0]
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating site: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{site_id}", status_code=204)
async def delete_site(site_id: str, db: Client = Depends(get_db)):
    """Delete a site (and all associated scenarios)"""
    try:
        response = db.table('sites')\
            .delete()\
            .eq('id', site_id)\
            .execute()
        
        if not response.data:
            raise HTTPException(status_code=404, detail="Site not found")
        
        logger.info(f"🗑️ Site deleted: {site_id}")
        return None
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting site: {e}")
        raise HTTPException(status_code=500, detail=str(e))
